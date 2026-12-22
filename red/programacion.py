"""Operación programada de turnos Red con deduplicación y bloqueo por pausa/vencimiento (Fase 6).

No usa demonio ni red externa: cada invocación procesa el horario externo a la
hora indicada, ejecuta cada trabajo únicamente con alcance vigente a través del
`Motor`, reclama cada ranura de forma atómica antes de ejecutar (deduplicación)
y conserva un historial redactado para métricas.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

from cyber.base import serial

from .alcance import Config, instante
from .entrada_json import leer_json, parametros as validar_parametros, texto
from .evidencia import redactar
from .modelo import Capacidad
from .modulos import capacidades as catalogo_capacidades
from .nucleo import Aprobacion, Motor, ResultadoTurno, Solicitud

MAX_TRABAJOS = 32
MAX_CADA_MINUTOS = 10080  # una semana
ID_TRABAJO = re.compile(r"[a-z0-9][a-z0-9_-]{0,31}")
ACTIVO = re.compile(r"[a-z0-9][a-z0-9_-]{0,31}")
CAPACIDAD_ID = re.compile(r"[a-z][a-z0-9_-]*(?:\.[a-z0-9_-]+)+")
AGENTE_ID = re.compile(r"[a-z][a-z0-9_-]{0,31}")
RESULTADOS_DETIENEN = frozenset({"error", "bloqueado"})


class ErrorHorario(ValueError):
    """El horario externo no cumple el contrato estructural."""


@dataclass(frozen=True)
class TrabajoProgramado:
    id: str
    activo: str
    capacidad: str
    cada_minutos: int
    parametros: dict[str, Any]
    agente: str = ""
    motivo: str = ""
    recurso: str = ""


@dataclass(frozen=True)
class Horario:
    version: int
    trabajos: tuple[TrabajoProgramado, ...]


@dataclass(frozen=True)
class ResultadoTrabajo:
    id: str
    ranura: int
    clave: str
    estado: str
    motivo: str
    permitido: bool
    resultado: str = ""
    hallazgos: int = 0
    unidades: tuple[str, ...] = ()
    evidencia: tuple[dict[str, Any], ...] = ()
    turno: ResultadoTurno | None = None

    def a_dict(self) -> dict[str, Any]:
        salida: dict[str, Any] = {
            "id": self.id,
            "ranura": self.ranura,
            "clave": self.clave,
            "estado": self.estado,
            "motivo": self.motivo,
            "permitido": self.permitido,
            "resultado": self.resultado,
            "hallazgos": self.hallazgos,
            "unidades": list(self.unidades),
            "evidencia": [dict(ref) for ref in self.evidencia],
        }
        if self.turno is not None:
            salida["turno"] = self.turno.a_dict()
        return salida


@dataclass(frozen=True)
class ResultadoProgramacion:
    estado: str
    motivo: str
    utc: str
    trabajos: tuple[ResultadoTrabajo, ...] = ()
    turnos: tuple[ResultadoTurno, ...] = ()
    ejecutados: int = 0
    duplicados: int = 0
    bloqueados: int = 0
    errores: int = 0
    omitidos: int = 0
    metricas: dict[str, Any] | None = None

    def a_dict(self) -> dict[str, Any]:
        return {
            "version": 1,
            "estado": self.estado,
            "motivo": self.motivo,
            "utc": self.utc,
            "trabajos": [trabajo.a_dict() for trabajo in self.trabajos],
            "turnos": [turno.a_dict() for turno in self.turnos],
            "resumen": {
                "ejecutados": self.ejecutados,
                "duplicados": self.duplicados,
                "bloqueados": self.bloqueados,
                "errores": self.errores,
                "omitidos": self.omitidos,
            },
            "metricas": self.metricas or {},
        }


def cargar_horario(ruta: Path) -> Horario:
    """Carga y valida un horario JSON externo acotado (máximo 32 trabajos)."""
    try:
        datos = leer_json(ruta)
    except ValueError as exc:
        raise ErrorHorario(str(exc)) from None
    if not isinstance(datos, dict):
        raise ErrorHorario("El horario debe ser un objeto JSON.")
    claves = set(datos)
    if claves - {"version", "trabajos"}:
        raise ErrorHorario("El horario contiene claves desconocidas.")
    if not {"version", "trabajos"} <= claves:
        raise ErrorHorario("Faltan claves obligatorias en el horario.")
    if type(datos["version"]) is not int or datos["version"] != 1:
        raise ErrorHorario("Versión de horario no soportada.")
    bruto = datos["trabajos"]
    if not isinstance(bruto, list) or not 1 <= len(bruto) <= MAX_TRABAJOS:
        raise ErrorHorario("El horario requiere entre 1 y 32 trabajos.")
    trabajos: list[TrabajoProgramado] = []
    vistos: set[str] = set()
    permitidas = {
        "id", "activo", "capacidad", "cada_minutos", "parametros",
        "agente", "motivo", "recurso",
    }
    for indice, item in enumerate(bruto, 1):
        if not isinstance(item, dict):
            raise ErrorHorario(f"El trabajo {indice} debe ser un objeto JSON.")
        if set(item) - permitidas:
            raise ErrorHorario(f"El trabajo {indice} contiene claves desconocidas.")
        if not {"id", "activo", "capacidad", "cada_minutos"} <= set(item):
            raise ErrorHorario(f"El trabajo {indice} requiere id, activo, capacidad y cada_minutos.")
        trabajo_id = item["id"]
        if not isinstance(trabajo_id, str) or not ID_TRABAJO.fullmatch(trabajo_id):
            raise ErrorHorario(f"Identificador inválido en el trabajo {indice}.")
        if trabajo_id in vistos:
            raise ErrorHorario(f"Identificador de trabajo duplicado: {trabajo_id}.")
        vistos.add(trabajo_id)
        activo = item["activo"]
        if not isinstance(activo, str) or not ACTIVO.fullmatch(activo):
            raise ErrorHorario(f"Activo inválido en el trabajo {trabajo_id}.")
        capacidad = item["capacidad"]
        if (not isinstance(capacidad, str) or len(capacidad) > 64
                or not CAPACIDAD_ID.fullmatch(capacidad)):
            raise ErrorHorario(f"Capacidad inválida en el trabajo {trabajo_id}.")
        cada = item["cada_minutos"]
        if type(cada) is not int or not 1 <= cada <= MAX_CADA_MINUTOS:
            raise ErrorHorario(f"cada_minutos fuera de rango en el trabajo {trabajo_id}.")
        agente = item.get("agente", "")
        if agente and (not isinstance(agente, str) or not AGENTE_ID.fullmatch(agente)):
            raise ErrorHorario(f"Agente inválido en el trabajo {trabajo_id}.")
        motivo_bruto = item.get("motivo", "")
        recurso_bruto = item.get("recurso", "")
        try:
            motivo = "" if motivo_bruto in (None, "") else texto(
                motivo_bruto, f"trabajo {trabajo_id}.motivo", 512,
            )
            recurso = "" if recurso_bruto in (None, "") else texto(
                recurso_bruto, f"trabajo {trabajo_id}.recurso", 512,
            )
            parametros = validar_parametros(
                item.get("parametros"), f"trabajo {trabajo_id}.parametros",
            )
        except ValueError as exc:
            raise ErrorHorario(str(exc)) from None
        trabajos.append(TrabajoProgramado(
            id=trabajo_id, activo=activo, capacidad=capacidad, cada_minutos=cada,
            parametros=parametros,
            agente=agente, motivo=motivo, recurso=recurso,
        ))
    return Horario(version=1, trabajos=tuple(trabajos))


def ranura(momento: str | datetime, cada_minutos: int) -> int:
    """Calcula la ranura entera determinista (minutos UTC divididos por el periodo)."""
    if type(cada_minutos) is not int or not 1 <= cada_minutos <= MAX_CADA_MINUTOS:
        raise ValueError("Periodo de ranura inválido.")
    minutos = int(instante(momento).timestamp() // 60)
    return minutos // cada_minutos


def _marca_utc(momento: datetime) -> str:
    return instante(momento).strftime("%Y-%m-%dT%H:%M:%SZ")


def _directorio_turnos(cfg: Config) -> Path:
    return cfg.datos / "programacion" / "turnos"


def _ruta_historial(cfg: Config) -> Path:
    return cfg.datos / "programacion" / "historial.jsonl"


def _reclamar(cfg: Config, trabajo: TrabajoProgramado, numero_ranura: int,
              momento: datetime) -> tuple[Path | None, dict[str, Any]]:
    """Reclama la ranura con creación exclusiva; None si ya estaba reclamada."""
    ruta = _directorio_turnos(cfg) / f"{trabajo.id}-{numero_ranura}.json"
    reclamo = {
        "version": 1,
        "trabajo": trabajo.id,
        "ranura": numero_ranura,
        "reclamado_utc": _marca_utc(momento),
        "estado": "reclamado",
    }
    ruta.parent.mkdir(parents=True, exist_ok=True)
    try:
        with ruta.open("x", encoding="utf-8", newline="\n") as archivo:
            archivo.write(serial(reclamo) + "\n")
    except FileExistsError:
        try:
            existente = json.loads(ruta.read_text("utf-8"))
        except (OSError, ValueError):
            existente = {}
        return None, redactar(existente) if isinstance(existente, dict) else {}
    return ruta, reclamo


def _cerrar_reclamo(ruta: Path, datos: dict[str, Any]) -> None:
    with ruta.open("w", encoding="utf-8", newline="\n") as archivo:
        archivo.write(serial(redactar(datos)) + "\n")


def _registrar_historial(cfg: Config, registro: dict[str, Any]) -> None:
    ruta = _ruta_historial(cfg)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("a", encoding="utf-8", newline="\n") as archivo:
        archivo.write(serial(redactar(registro)) + "\n")


def metricas_historicas(cfg: Config) -> dict[str, Any]:
    """Agrega el historial local de turnos programados, ignorando líneas corruptas."""
    ruta = _ruta_historial(cfg)
    registros: list[dict[str, Any]] = []
    if ruta.is_file():
        try:
            lineas = ruta.read_text("utf-8").splitlines()
        except (OSError, UnicodeDecodeError):
            lineas = []
        for linea in lineas:
            if not linea.strip():
                continue
            try:
                registro = json.loads(linea)
            except (ValueError, TypeError):
                continue
            if isinstance(registro, dict):
                registros.append(registro)
    total = len(registros)
    por_estado: dict[str, int] = {}
    por_activo: dict[str, dict[str, int]] = {}
    hallazgos = 0
    for registro in registros:
        estado = registro.get("estado")
        estado = estado if isinstance(estado, str) and estado else "desconocido"
        por_estado[estado] = por_estado.get(estado, 0) + 1
        activo = registro.get("activo")
        activo = activo if isinstance(activo, str) and activo else "desconocido"
        cubo = por_activo.setdefault(activo, {"registros": 0, "ejecutados": 0, "hallazgos": 0})
        cubo["registros"] += 1
        if estado == "ejecutado":
            cubo["ejecutados"] += 1
        cantidad = registro.get("hallazgos")
        if type(cantidad) is int and cantidad > 0:
            hallazgos += cantidad
            cubo["hallazgos"] += cantidad
    ejecutados = por_estado.get("ejecutado", 0)
    return {
        "registros": total,
        "ejecutados": ejecutados,
        "duplicados": por_estado.get("duplicado", 0),
        "bloqueados": por_estado.get("bloqueado", 0),
        "errores": por_estado.get("error", 0),
        "hallazgos": hallazgos,
        "tasa_ejecucion": round(ejecutados / total, 3) if total else 0.0,
        "por_estado": dict(sorted(por_estado.items())),
        "por_activo": dict(sorted(por_activo.items())),
    }


class Programador:
    """Procesa un horario externo a una hora dada, mediando cada trabajo por el Motor."""

    def __init__(self, cfg: Config, *, motor: Motor | None = None):
        self.cfg = cfg
        self.motor = motor or Motor(cfg)
        self._capacidades: dict[str, Capacidad] = {c.id: c for c in catalogo_capacidades()}

    def _no_ejecutado(self, trabajo: TrabajoProgramado, momento: datetime,
                      motivo: str) -> ResultadoTrabajo:
        numero = ranura(momento, trabajo.cada_minutos)
        return ResultadoTrabajo(
            id=trabajo.id, ranura=numero, clave=f"{trabajo.id}-{numero}",
            estado="no_ejecutado", motivo=motivo, permitido=False,
        )

    def _auditar(self, *, momento: datetime, estado: str, motivo: str,
                 ejecutados: int, duplicados: int, bloqueados: int,
                 errores: int, omitidos: int) -> None:
        self.motor.registrar(
            actor="programador", accion="programar", estado=estado,
            detalle={
                "motivo": motivo, "ejecutados": ejecutados, "duplicados": duplicados,
                "bloqueados": bloqueados, "errores": errores, "omitidos": omitidos,
                "modo": self.cfg.modo.value, "acta": self.cfg.acta,
            },
            utc=momento,
        )

    def ejecutar(
        self,
        horario: Horario,
        *,
        aprobaciones: Sequence[Aprobacion] = (),
        ahora: str | datetime | None = None,
    ) -> ResultadoProgramacion:
        if not isinstance(horario, Horario):
            raise ValueError("Se requiere un Horario Red.")
        if aprobaciones is None:
            aprobaciones = ()
        aprobaciones = tuple(aprobaciones)
        momento = instante(ahora) if ahora is not None else datetime.now(timezone.utc)
        marca = _marca_utc(momento)
        for trabajo in horario.trabajos:
            if trabajo.capacidad not in self._capacidades:
                raise ErrorHorario(f"Capacidad desconocida en el horario: {trabajo.id}.")

        if self.motor.parada.activa():
            trabajos = tuple(
                self._no_ejecutado(t, momento, "parada_activa") for t in horario.trabajos
            )
            self._auditar(momento=momento, estado="detenido", motivo="parada_activa",
                          ejecutados=0, duplicados=0, bloqueados=0, errores=0,
                          omitidos=len(trabajos))
            return ResultadoProgramacion(
                estado="detenido", motivo="parada_activa", utc=marca,
                trabajos=trabajos, omitidos=len(trabajos),
                metricas=metricas_historicas(self.cfg),
            )

        vigente, motivo_ventana = self.cfg.vigente(momento)
        if not vigente:
            trabajos = tuple(
                self._no_ejecutado(t, momento, "fuera_de_vigencia") for t in horario.trabajos
            )
            self._auditar(momento=momento, estado="bloqueado", motivo=motivo_ventana,
                          ejecutados=0, duplicados=0, bloqueados=0, errores=0,
                          omitidos=len(trabajos))
            return ResultadoProgramacion(
                estado="bloqueado", motivo=motivo_ventana, utc=marca,
                trabajos=trabajos, omitidos=len(trabajos),
                metricas=metricas_historicas(self.cfg),
            )

        resultados: list[ResultadoTrabajo] = []
        turnos: list[ResultadoTurno] = []
        ejecutados = duplicados = bloqueados = errores = omitidos = 0
        estado_final = "completado"
        motivo_final = "Turno programado procesado."
        detenido = False
        motivo_detencion = ""

        for trabajo in horario.trabajos:
            if detenido:
                resultados.append(self._no_ejecutado(trabajo, momento, motivo_detencion))
                omitidos += 1
                continue
            if self.motor.parada.activa():
                detenido = True
                motivo_detencion = "parada_activa"
                estado_final = "detenido"
                motivo_final = "parada_activa"
                resultados.append(self._no_ejecutado(trabajo, momento, motivo_detencion))
                omitidos += 1
                continue

            numero = ranura(momento, trabajo.cada_minutos)
            clave = f"{trabajo.id}-{numero}"
            ruta_reclamo, reclamo = _reclamar(self.cfg, trabajo, numero, momento)
            if ruta_reclamo is None:
                duplicados += 1
                _registrar_historial(self.cfg, {
                    "utc": marca, "trabajo": trabajo.id, "ranura": numero,
                    "estado": "duplicado", "motivo": "ranura_ya_reclamada",
                    "permitido": False, "resultado": "", "hallazgos": 0,
                    "unidades": [], "evidencia": [],
                    "activo": trabajo.activo, "capacidad": trabajo.capacidad,
                    "agente": trabajo.agente or "coordinador",
                    "modo": self.cfg.modo.value, "acta": self.cfg.acta,
                    "sede": self.cfg.sede,
                })
                resultados.append(ResultadoTrabajo(
                    id=trabajo.id, ranura=numero, clave=clave, estado="duplicado",
                    motivo="ranura_ya_reclamada", permitido=False,
                ))
                continue

            solicitud = Solicitud(
                activo=trabajo.activo, capacidad=trabajo.capacidad,
                parametros=dict(trabajo.parametros), agente=trabajo.agente or "coordinador",
                motivo=trabajo.motivo, correlacion=f"prog-{trabajo.id}-{numero}"[:64],
                recurso=trabajo.recurso,
            )
            turno = self.motor.ejecutar(solicitud, aprobaciones=aprobaciones, ahora=momento)
            turnos.append(turno)
            evidencia = tuple(dict(ref) for ref in turno.evidencia)
            unidades = tuple(h.unidad for h in turno.resultado.hallazgos)

            if not turno.permitido:
                estado_trabajo = "bloqueado"
                motivo_trabajo = turno.motivo
                bloqueados += 1
                detenido = True
                motivo_detencion = "turno_detenido"
                estado_final = "bloqueado"
                motivo_final = f"trabajo_bloqueado:{trabajo.id}:{turno.motivo}"
            elif turno.resultado.estado in RESULTADOS_DETIENEN:
                estado_trabajo = "error"
                motivo_trabajo = turno.resultado.resumen
                errores += 1
                detenido = True
                motivo_detencion = "turno_detenido"
                estado_final = "error"
                motivo_final = f"trabajo_error:{trabajo.id}:{turno.resultado.estado}"
            else:
                estado_trabajo = "ejecutado"
                motivo_trabajo = turno.resultado.estado
                ejecutados += 1

            _cerrar_reclamo(ruta_reclamo, reclamo | {
                "cerrado_utc": marca,
                "estado": estado_trabajo,
                "motivo": redactar(motivo_trabajo),
                "resultado": turno.resultado.estado,
                "permitido": turno.permitido,
                "hallazgos": len(turno.resultado.hallazgos),
                "evidencia": [ref.get("id", "") for ref in evidencia],
            })
            _registrar_historial(self.cfg, {
                "utc": marca, "trabajo": trabajo.id, "ranura": numero,
                "estado": estado_trabajo, "motivo": motivo_trabajo,
                "permitido": turno.permitido, "resultado": turno.resultado.estado,
                "hallazgos": len(turno.resultado.hallazgos),
                "unidades": list(unidades),
                "evidencia": [ref.get("id", "") for ref in evidencia],
                "activo": trabajo.activo, "capacidad": trabajo.capacidad,
                "agente": solicitud.agente, "modo": self.cfg.modo.value,
                "acta": self.cfg.acta, "sede": self.cfg.sede,
            })
            resultados.append(ResultadoTrabajo(
                id=trabajo.id, ranura=numero, clave=clave, estado=estado_trabajo,
                motivo=redactar(motivo_trabajo), permitido=turno.permitido,
                resultado=turno.resultado.estado, hallazgos=len(turno.resultado.hallazgos),
                unidades=unidades, evidencia=evidencia, turno=turno,
            ))

        if (estado_final == "completado" and ejecutados == 0 and duplicados > 0
                and omitidos == 0):
            estado_final = "duplicado"
            motivo_final = "Todos los trabajos ya se ejecutaron en su ranura."
        self._auditar(
            momento=momento, estado=estado_final, motivo=motivo_final,
            ejecutados=ejecutados, duplicados=duplicados, bloqueados=bloqueados,
            errores=errores, omitidos=omitidos,
        )
        return ResultadoProgramacion(
            estado=estado_final, motivo=motivo_final, utc=marca,
            trabajos=tuple(resultados), turnos=tuple(turnos),
            ejecutados=ejecutados, duplicados=duplicados, bloqueados=bloqueados,
            errores=errores, omitidos=omitidos,
            metricas=metricas_historicas(self.cfg),
        )


__all__ = [
    "ErrorHorario", "Horario", "MAX_CADA_MINUTOS", "MAX_TRABAJOS", "Programador",
    "ResultadoProgramacion", "ResultadoTrabajo", "TrabajoProgramado",
    "cargar_horario", "metricas_historicas", "ranura",
]
