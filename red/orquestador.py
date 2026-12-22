"""Orquestador determinista por reglas para el equipo Red (Fase 4).

No usa LLM ni contenido del objetivo como instrucción: valida un grafo de
tareas externo, aplica una matriz fija de permisos por rol, comprueba
aprobaciones antes del primer despacho y ejecuta cada tarea a través del
`Motor`. El tablero resultante solo contiene resúmenes redactados y
referencias de evidencia.
"""
from __future__ import annotations

import fnmatch
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Sequence

from cyber.base import serial

from .alcance import Config, instante
from .entrada_json import leer_json, parametros as validar_parametros, texto
from .evidencia import CORRELACION, redactar
from .modelo import Capacidad
from .modulos import capacidades as catalogo_capacidades
from .nucleo import Aprobacion, Motor, ResultadoTurno, Solicitud

ACTIVO = re.compile(r"[a-z0-9][a-z0-9_-]{0,31}")
TAREA_ID = re.compile(r"[a-z0-9][a-z0-9_-]{0,31}")
CAPACIDAD_ID = re.compile(r"[a-z][a-z0-9_-]*(?:\.[a-z0-9_-]+)+")
AGENTE_ID = re.compile(r"[a-z][a-z0-9_-]{0,31}")
MAX_TAREAS = 32

# Matriz fija de permisos por rol. Se aplica fuera del prompt y antes de ejecutar.
ROLES: dict[str, tuple[str, ...]] = {
    "coordinador": ("agentes.orquestar", "pentest.acta", "pentest.plan", "vuln.seguimiento"),
    "estratega": ("pentest.plan", "vuln.correlacion", "agentes.evaluar"),
    "especialista-recon": ("recon.*",),
    "especialista-web": ("web.*",),
    "especialista-api": ("api.*",),
    "especialista-infra": ("infra.*",),
    "especialista-nube": ("nube.*",),
    "especialista-identidad": ("identidad.*",),
    "especialista-codigo": ("codigo.*",),
    "especialista-datos": ("datos.*",),
    "especialista-ia": ("ia.*",),
    "especialista-agentes": ("agentes.especialista",),
    "validador-explotacion": ("ataque.*", "pentest.ejecutar"),
    "escribano-evidencia": ("vuln.ingesta",),
    "revisor-independiente": ("agentes.revisar", "vuln.severidad"),
    "guardian": ("agentes.guardian", "pentest.parada"),
    "redactor": ("pentest.informe", "vuln.metricas", "lab.deteccion", "informes.*"),
}

_AGENTE_POR_MODULO = {
    "recon": "especialista-recon",
    "web": "especialista-web",
    "api": "especialista-api",
    "infra": "especialista-infra",
    "nube": "especialista-nube",
    "identidad": "especialista-identidad",
    "codigo": "especialista-codigo",
    "datos": "especialista-datos",
    "ia": "especialista-ia",
    "ataque": "validador-explotacion",
}
_AGENTE_POR_CAPACIDAD = {
    "agentes.orquestar": "coordinador",
    "agentes.especialista": "especialista-agentes",
    "agentes.revisar": "revisor-independiente",
    "agentes.guardian": "guardian",
    "agentes.evaluar": "estratega",
    "pentest.acta": "coordinador",
    "pentest.plan": "estratega",
    "pentest.ejecutar": "validador-explotacion",
    "pentest.parada": "guardian",
    "pentest.informe": "redactor",
    "vuln.ingesta": "escribano-evidencia",
    "vuln.correlacion": "estratega",
    "vuln.severidad": "revisor-independiente",
    "vuln.seguimiento": "coordinador",
    "vuln.metricas": "redactor",
    "lab.deteccion": "redactor",
}
RESULTADOS_CONTINUABLES = frozenset({"ok", "sin_hallazgo", "hallazgo"})
RESULTADOS_DETIENEN = frozenset({"error", "bloqueado"})


class ErrorPlanOrquestacion(ValueError):
    """El plan de orquestación no cumple el contrato estructural."""


@dataclass(frozen=True)
class TareaOrquestada:
    id: str
    activo: str
    capacidad: str
    parametros: dict[str, Any]
    depende_de: tuple[str, ...] = ()
    agente: str = ""
    motivo: str = ""
    recurso: str = ""


@dataclass(frozen=True)
class PlanOrquestacion:
    correlacion: str
    activo: str
    tareas: tuple[TareaOrquestada, ...]


@dataclass(frozen=True)
class ResultadoOrquestacion:
    estado: str
    motivo: str
    correlacion: str
    tablero: dict[str, Any]
    turnos: tuple[ResultadoTurno, ...] = ()
    ruta_tablero: Path | None = None

    def a_dict(self) -> dict[str, Any]:
        salida: dict[str, Any] = {
            "version": 1,
            "estado": self.estado,
            "motivo": self.motivo,
            "correlacion": self.correlacion,
            "tablero": self.tablero,
            "turnos": [turno.a_dict() for turno in self.turnos],
        }
        if self.ruta_tablero is not None:
            salida["tablero_archivo"] = str(self.ruta_tablero)
        return salida


def agente_por_capacidad(capacidad_id: str) -> str:
    """Asigna por regla el rol especialista del módulo o la excepción declarada."""
    if capacidad_id in _AGENTE_POR_CAPACIDAD:
        return _AGENTE_POR_CAPACIDAD[capacidad_id]
    modulo = capacidad_id.split(".", 1)[0]
    return _AGENTE_POR_MODULO.get(modulo, "coordinador")


def capacidad_permitida(agente: str, capacidad_id: str) -> bool:
    """Comprueba la matriz de permisos del rol contra la capacidad solicitada."""
    patrones = ROLES.get(agente)
    if patrones is None:
        return False
    return any(fnmatch.fnmatchcase(capacidad_id, patron) for patron in patrones)


def _orden_topologico(ids: Sequence[str], dependencias: dict[str, tuple[str, ...]]) -> tuple[str, ...]:
    """Orden determinista que respeta dependencias; falla si hay ciclos."""
    pendientes = list(ids)
    resueltos: list[str] = []
    while pendientes:
        listo = None
        for tarea_id in pendientes:
            if all(dep in resueltos for dep in dependencias[tarea_id]):
                listo = tarea_id
                break
        if listo is None:
            raise ErrorPlanOrquestacion("El grafo de tareas contiene un ciclo.")
        resueltos.append(listo)
        pendientes.remove(listo)
    return tuple(resueltos)


def cargar_plan_orquestacion(ruta: Path) -> PlanOrquestacion:
    """Carga y valida un plan JSON externo acotado (máximo 32 tareas)."""
    try:
        datos = leer_json(ruta)
    except ValueError as exc:
        raise ErrorPlanOrquestacion(str(exc)) from None
    if not isinstance(datos, dict):
        raise ErrorPlanOrquestacion("El plan debe ser un objeto JSON.")
    claves = set(datos)
    if claves - {"version", "correlacion", "activo", "tareas"}:
        raise ErrorPlanOrquestacion("El plan contiene claves desconocidas.")
    if not {"version", "correlacion", "activo", "tareas"} <= claves:
        raise ErrorPlanOrquestacion("Faltan claves obligatorias en el plan.")
    if datos["version"] != 1 or type(datos["version"]) is not int:
        raise ErrorPlanOrquestacion("Versión de plan no soportada.")
    correlacion = datos["correlacion"]
    if not isinstance(correlacion, str) or not CORRELACION.fullmatch(correlacion):
        raise ErrorPlanOrquestacion("Correlación de plan inválida.")
    activo = datos["activo"]
    if not isinstance(activo, str) or not ACTIVO.fullmatch(activo):
        raise ErrorPlanOrquestacion("Activo de plan inválido.")
    bruto = datos["tareas"]
    if not isinstance(bruto, list) or not 1 <= len(bruto) <= MAX_TAREAS:
        raise ErrorPlanOrquestacion("El plan requiere entre 1 y 32 tareas.")
    tareas: list[TareaOrquestada] = []
    vistos: set[str] = set()
    deps_por_id: dict[str, tuple[str, ...]] = {}
    for indice, item in enumerate(bruto, 1):
        if not isinstance(item, dict):
            raise ErrorPlanOrquestacion(f"La tarea {indice} debe ser un objeto JSON.")
        if set(item) - {"id", "capacidad", "parametros", "depende_de", "agente", "activo", "motivo", "recurso"}:
            raise ErrorPlanOrquestacion(f"La tarea {indice} contiene claves desconocidas.")
        if not {"id", "capacidad"} <= set(item):
            raise ErrorPlanOrquestacion(f"La tarea {indice} requiere id y capacidad.")
        tarea_id = item["id"]
        if not isinstance(tarea_id, str) or not TAREA_ID.fullmatch(tarea_id):
            raise ErrorPlanOrquestacion(f"Identificador inválido en la tarea {indice}.")
        if tarea_id in vistos:
            raise ErrorPlanOrquestacion(f"Identificador de tarea duplicado: {tarea_id}.")
        vistos.add(tarea_id)
        capacidad_id = item["capacidad"]
        if not isinstance(capacidad_id, str) or len(capacidad_id) > 64 \
                or not CAPACIDAD_ID.fullmatch(capacidad_id):
            raise ErrorPlanOrquestacion(f"Capacidad inválida en la tarea {tarea_id}.")
        depende_de = item.get("depende_de", [])
        if (not isinstance(depende_de, list) or len(depende_de) > MAX_TAREAS
                or not all(isinstance(d, str) and TAREA_ID.fullmatch(d) for d in depende_de)):
            raise ErrorPlanOrquestacion(f"Dependencias inválidas en la tarea {tarea_id}.")
        if len(set(depende_de)) != len(depende_de) or tarea_id in depende_de:
            raise ErrorPlanOrquestacion(f"Dependencias duplicadas o circulares en la tarea {tarea_id}.")
        agente = item.get("agente", "")
        if agente and (not isinstance(agente, str) or not AGENTE_ID.fullmatch(agente)):
            raise ErrorPlanOrquestacion(f"Agente inválido en la tarea {tarea_id}.")
        tarea_activo = item.get("activo", activo)
        if not isinstance(tarea_activo, str) or not ACTIVO.fullmatch(tarea_activo):
            raise ErrorPlanOrquestacion(f"Activo inválido en la tarea {tarea_id}.")
        motivo_bruto = item.get("motivo", "")
        recurso_bruto = item.get("recurso", "")
        try:
            motivo = "" if motivo_bruto in (None, "") else texto(
                motivo_bruto, f"tarea {tarea_id}.motivo", 512,
            )
            recurso = "" if recurso_bruto in (None, "") else texto(
                recurso_bruto, f"tarea {tarea_id}.recurso", 512,
            )
            parametros = validar_parametros(
                item.get("parametros"), f"tarea {tarea_id}.parametros",
            )
        except ValueError as exc:
            raise ErrorPlanOrquestacion(str(exc)) from None
        tareas.append(TareaOrquestada(
            id=tarea_id, activo=tarea_activo, capacidad=capacidad_id,
            parametros=parametros,
            depende_de=tuple(depende_de), agente=agente, motivo=motivo, recurso=recurso,
        ))
        deps_por_id[tarea_id] = tuple(depende_de)
    for tarea in tareas:
        for dep in tarea.depende_de:
            if dep not in vistos:
                raise ErrorPlanOrquestacion(f"Dependencia inexistente en {tarea.id}: {dep}.")
    _orden_topologico([t.id for t in tareas], deps_por_id)
    return PlanOrquestacion(correlacion=correlacion, activo=activo, tareas=tuple(tareas))


def _valor_enum(valor: Any) -> str:
    return str(valor.value) if hasattr(valor, "value") else str(valor)


def _marca_utc(momento: datetime) -> str:
    return instante(momento).strftime("%Y-%m-%dT%H:%M:%SZ")


def _aprobar_para_agente(
    aprobaciones: Iterable[Aprobacion], *, cfg: Config, agente: str, momento: datetime,
) -> tuple[frozenset[str], frozenset[str]]:
    """Devuelve ids aprobados válidos y los que coinciden con autoaprobación."""
    validas: set[str] = set()
    propias: set[str] = set()
    for aprobacion in aprobaciones:
        if not isinstance(aprobacion, Aprobacion):
            continue
        if aprobacion.acta != cfg.acta:
            continue
        if aprobacion.aprobador.strip().casefold() == agente.strip().casefold():
            propias.add(aprobacion.capacidad)
            continue
        if aprobacion.vence is not None:
            try:
                if instante(aprobacion.vence) < momento:
                    continue
            except (TypeError, ValueError):
                continue
        validas.add(aprobacion.capacidad)
    return frozenset(validas), frozenset(propias)


def guardar_tablero(cfg: Config, tablero: dict[str, Any]) -> Path:
    """Guarda el tablero local redactado del turno en `<datos>/tableros`."""
    correlacion = tablero.get("correlacion")
    if not isinstance(correlacion, str) or not CORRELACION.fullmatch(correlacion):
        raise ValueError("Correlación de tablero inválida.")
    destino = cfg.datos / "tableros" / f"{correlacion}.json"
    destino.parent.mkdir(parents=True, exist_ok=True)
    with destino.open("w", encoding="utf-8", newline="\n") as archivo:
        archivo.write(serial(redactar(tablero)) + "\n")
    return destino


class Orquestador:
    """Despacha un DAG externo por reglas a través del Motor."""

    def __init__(self, cfg: Config, *, motor: Motor | None = None):
        self.cfg = cfg
        self.motor = motor or Motor(cfg)
        self._capacidades: dict[str, Capacidad] = {c.id: c for c in catalogo_capacidades()}

    def _entrada_tarea(self, tarea: TareaOrquestada, agente: str, *, estado: str,
                       motivo: str = "") -> dict[str, Any]:
        return {
            "id": tarea.id,
            "activo": tarea.activo,
            "capacidad": tarea.capacidad,
            "agente": agente,
            "depende_de": list(tarea.depende_de),
            "estado": estado,
            "permitido": False,
            "motivo": motivo,
            "resultado": "",
            "hallazgos": 0,
            "unidades": [],
            "evidencia": [],
            "parametros": redactar(tarea.parametros),
        }

    def _resumen(self, tablero: dict[str, Any]) -> dict[str, Any]:
        tareas = tablero.get("tareas", [])
        return {
            "tareas": len(tareas),
            "ejecutadas": sum(1 for t in tareas if t.get("resultado")),
            "omitidas": sum(1 for t in tareas if t.get("estado") == "no_ejecutada"),
            "hallazgos": len(tablero.get("hallazgos", [])),
            "unidades": list(tablero.get("unidades", [])),
        }

    def _tablero(self, plan: PlanOrquestacion, momento: datetime, *, estado: str,
                 motivo: str, tareas: list[dict[str, Any]], hallazgos: list[dict[str, Any]],
                 unidades: list[str]) -> dict[str, Any]:
        tablero = {
            "version": 1,
            "tipo": "tablero_orquestacion",
            "correlacion": plan.correlacion,
            "sede": self.cfg.sede,
            "modo": self.cfg.modo.value,
            "acta": self.cfg.acta,
            "utc": _marca_utc(momento),
            "estado": estado,
            "motivo": motivo,
            "tareas": tareas,
            "hallazgos": hallazgos,
            "unidades": unidades,
            "resumen": {},
        }
        tablero["resumen"] = self._resumen(tablero)
        return redactar(tablero)

    def _rechazar(self, plan: PlanOrquestacion, momento: datetime, *, motivo: str,
                  tareas: list[dict[str, Any]]) -> ResultadoOrquestacion:
        for entrada in tareas:
            entrada["estado"] = "no_ejecutada"
            entrada["permitido"] = False
            entrada["motivo"] = motivo
        tablero = self._tablero(
            plan, momento, estado="rechazado", motivo=motivo,
            tareas=tareas, hallazgos=[], unidades=[],
        )
        ruta = guardar_tablero(self.cfg, tablero)
        self.motor.registrar(
            actor="orquestador", accion="orquestar", activo=plan.activo,
            estado="rechazado", detalle={
                "correlacion": plan.correlacion, "motivo": motivo, "tareas": len(tareas),
            }, utc=momento,
        )
        return ResultadoOrquestacion(
            estado="rechazado", motivo=motivo, correlacion=plan.correlacion,
            tablero=tablero, turnos=(), ruta_tablero=ruta,
        )

    def ejecutar(
        self,
        plan: PlanOrquestacion,
        *,
        aprobaciones: Sequence[Aprobacion] = (),
        ahora: str | datetime | None = None,
    ) -> ResultadoOrquestacion:
        if not isinstance(plan, PlanOrquestacion):
            raise ValueError("Se requiere un PlanOrquestacion Red.")
        if aprobaciones is None:
            aprobaciones = ()
        aprobaciones = tuple(aprobaciones)
        momento = instante(ahora) if ahora is not None else datetime.now(timezone.utc)

        agentes: dict[str, str] = {}
        entrada_tareas: dict[str, dict[str, Any]] = {}
        for tarea in plan.tareas:
            agente = tarea.agente or agente_por_capacidad(tarea.capacidad)
            agentes[tarea.id] = agente
            entrada_tareas[tarea.id] = self._entrada_tarea(tarea, agente, estado="pendiente")

        # Prevalidación completa antes del primer despacho.
        for tarea in plan.tareas:
            agente = agentes[tarea.id]
            capacidad = self._capacidades.get(tarea.capacidad)
            if capacidad is None:
                raise ErrorPlanOrquestacion("Capacidad desconocida en el catálogo.")
            if agente not in ROLES:
                return self._rechazar(
                    plan, momento,
                    motivo=f"agente_desconocido:{tarea.id}:{agente}",
                    tareas=[entrada_tareas[x.id] for x in plan.tareas],
                )
            if not capacidad_permitida(agente, capacidad.id):
                return self._rechazar(
                    plan, momento,
                    motivo=f"permiso_denegado:{tarea.id}:{agente}:{capacidad.id}",
                    tareas=[entrada_tareas[x.id] for x in plan.tareas],
                )
            if capacidad.requiere_aprobacion:
                validas, propias = _aprobar_para_agente(
                    aprobaciones, cfg=self.cfg, agente=agente, momento=momento,
                )
                if capacidad.id not in validas:
                    razon = "aprobacion_propia" if capacidad.id in propias else "aprobacion_requerida"
                    return self._rechazar(
                        plan, momento,
                        motivo=f"{razon}:{tarea.id}:{capacidad.id}",
                        tareas=[entrada_tareas[x.id] for x in plan.tareas],
                    )

        orden = _orden_topologico(
            [t.id for t in plan.tareas],
            {t.id: t.depende_de for t in plan.tareas},
        )
        por_id = {t.id: t for t in plan.tareas}
        turnos: list[ResultadoTurno] = []
        hallazgos: list[dict[str, Any]] = []
        unidades: list[str] = []
        autores_con_hallazgos: set[str] = set()
        estado_final = "completado"
        motivo_final = "Todas las tareas completadas."
        motivo_detencion = "orquestacion_detenida"
        detenida = False

        for tarea_id in orden:
            tarea = por_id[tarea_id]
            agente = agentes[tarea.id]
            entrada = entrada_tareas[tarea.id]
            if detenida:
                entrada["estado"] = "no_ejecutada"
                entrada["motivo"] = motivo_detencion
                continue
            if self.motor.parada.activa():
                detenida = True
                motivo_detencion = "parada_activa"
                estado_final = "detenido"
                motivo_final = "parada_activa"
                entrada["estado"] = "no_ejecutada"
                entrada["motivo"] = motivo_detencion
                continue
            dependencias_ok = all(
                entrada_tareas[dep]["resultado"] in RESULTADOS_CONTINUABLES
                for dep in tarea.depende_de
            )
            if not dependencias_ok:
                entrada["estado"] = "no_ejecutada"
                entrada["motivo"] = "dependencia_no_completada"
                continue
            if tarea.capacidad == "agentes.revisar" and agente in autores_con_hallazgos:
                detenida = True
                estado_final = "detenido"
                motivo_final = f"revisor_no_independiente:{tarea.id}"
                entrada["estado"] = "bloqueada"
                entrada["motivo"] = motivo_final
                continue

            turno = self.motor.ejecutar(
                Solicitud(
                    activo=tarea.activo, capacidad=tarea.capacidad,
                    parametros=dict(tarea.parametros), agente=agente,
                    motivo=tarea.motivo, correlacion=plan.correlacion,
                    recurso=tarea.recurso,
                ),
                aprobaciones=aprobaciones, ahora=momento,
            )
            turnos.append(turno)
            entrada.update({
                "estado": turno.resultado.estado,
                "permitido": turno.permitido,
                "motivo": redactar(turno.motivo),
                "resultado": turno.resultado.estado,
                "hallazgos": len(turno.resultado.hallazgos),
                "unidades": [h.unidad for h in turno.resultado.hallazgos],
                "evidencia": [dict(ref) for ref in turno.evidencia],
            })
            for hallazgo in turno.resultado.hallazgos:
                hallazgos.append({
                    "id": hallazgo.id,
                    "activo": hallazgo.activo,
                    "unidad": hallazgo.unidad,
                    "severidad": _valor_enum(hallazgo.severidad),
                    "estado": _valor_enum(hallazgo.estado),
                    "titulo": hallazgo.titulo,
                    "tarea": tarea.id,
                    "agente": agente,
                    "evidencia": list(hallazgo.evidencia),
                })
                if hallazgo.unidad not in unidades:
                    unidades.append(hallazgo.unidad)
            if turno.resultado.hallazgos:
                autores_con_hallazgos.add(agente)

            if not turno.permitido:
                detenida = True
                estado_final = "detenido"
                motivo_final = f"tarea_bloqueada:{tarea.id}:{turno.motivo}"
            elif turno.resultado.estado in RESULTADOS_DETIENEN:
                detenida = True
                estado_final = "detenido"
                motivo_final = f"tarea_error:{tarea.id}:{turno.resultado.estado}"

        tareas_tablero = [entrada_tareas[t.id] for t in plan.tareas]
        if estado_final == "completado" and any(
            entrada["resultado"] == "" for entrada in tareas_tablero
        ):
            estado_final = "parcial"
            motivo_final = "Algunas tareas no se ejecutaron por dependencias no completadas."
        tablero = self._tablero(
            plan, momento, estado=estado_final, motivo=motivo_final,
            tareas=tareas_tablero, hallazgos=hallazgos, unidades=unidades,
        )
        ruta = guardar_tablero(self.cfg, tablero)
        self.motor.registrar(
            actor="orquestador", accion="orquestar", activo=plan.activo,
            estado=estado_final, detalle={
                "correlacion": plan.correlacion, "motivo": motivo_final,
                "tareas": len(plan.tareas), "ejecutadas": len(turnos),
                "hallazgos": len(hallazgos),
            }, utc=momento,
        )
        return ResultadoOrquestacion(
            estado=estado_final, motivo=motivo_final, correlacion=plan.correlacion,
            tablero=tablero, turnos=tuple(turnos), ruta_tablero=ruta,
        )


__all__ = [
    "ErrorPlanOrquestacion", "PlanOrquestacion", "ResultadoOrquestacion",
    "ROLES", "TareaOrquestada", "agente_por_capacidad", "capacidad_permitida",
    "cargar_plan_orquestacion", "guardar_tablero",
]
