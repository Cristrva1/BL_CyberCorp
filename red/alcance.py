"""Alcance autorizado: configuración externa validada, deny-by-default y ventana UTC."""
from __future__ import annotations

import fnmatch
import re
import tomllib
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from cyber.base import ROOT, exigir

from .modelo import (
    Activo,
    Capacidad,
    Decision,
    Entorno,
    Modo,
    Naturaleza,
    TipoActivo,
)

DEFAULT = ROOT / "config/red.toml.example"
SEDE = re.compile(r"[a-z0-9][a-z0-9_-]{0,31}")
ACCION = re.compile(r"[a-z][a-z0-9_-]*(\.[a-z0-9_*-]+)*")
CLAVES = {
    "version", "sede", "modo", "datos", "acta", "responsable",
    "vigencia_inicio", "vigencia_fin", "max_concurrencia",
    "max_peticiones_por_minuto", "timeout_segundos", "presupuesto_acciones",
    "permitir_red_externa", "permitir_produccion", "activos",
}
CLAVES_ACTIVO = {
    "tipo", "entorno", "propietario", "autorizado", "red_externa",
    "ubicacion", "acciones",
}
CLAVES_ACTIVO_OPCIONALES = {"exclusiones"}
RANGOS = {
    "max_concurrencia": (1, 16),
    "max_peticiones_por_minuto": (1, 600),
    "timeout_segundos": (1, 60),
    "presupuesto_acciones": (1, 100000),
}


def instante(valor: str | datetime | None = None) -> datetime:
    """Convierte texto ISO-8601 con zona o datetime a UTC; None usa el reloj actual."""
    if valor is None:
        return datetime.now(timezone.utc)
    if isinstance(valor, datetime):
        exigir(valor.tzinfo is not None, "La fecha debe incluir zona horaria.")
        return valor.astimezone(timezone.utc)
    exigir(isinstance(valor, str) and valor.strip(), "Fecha UTC inválida.")
    try:
        fecha = datetime.fromisoformat(valor.replace("Z", "+00:00"))
    except ValueError:
        raise ValueError("Fecha UTC inválida.") from None
    exigir(fecha.tzinfo is not None, "La fecha debe incluir zona horaria.")
    return fecha.astimezone(timezone.utc)


@dataclass(frozen=True)
class Config:
    ruta: Path
    version: int
    sede: str
    modo: Modo
    datos: Path
    acta: str
    responsable: str
    vigencia_inicio: datetime
    vigencia_fin: datetime
    max_concurrencia: int
    max_peticiones_por_minuto: int
    timeout_segundos: int
    presupuesto_acciones: int
    permitir_red_externa: bool
    permitir_produccion: bool
    activos: dict[str, Activo]

    def vigente(self, ahora: str | datetime | None = None) -> tuple[bool, str]:
        momento = instante(ahora)
        if momento < self.vigencia_inicio:
            return False, "La ventana aún no inicia."
        if momento > self.vigencia_fin:
            return False, "La ventana está vencida."
        return True, "Vigente."

    def activo(self, activo_id: str) -> Activo | None:
        return self.activos.get(activo_id)


def _texto(valor: Any, campo: str, maximo: int = 512) -> str:
    exigir(isinstance(valor, str) and valor.strip() and len(valor) <= maximo,
           f"Texto inválido en {campo}.")
    return valor


def _entero(valor: Any, campo: str, bajo: int, alto: int) -> int:
    exigir(type(valor) is int and bajo <= valor <= alto, f"Valor fuera de rango en {campo}.")
    return valor


def _activo(nombre: str, raw: Any) -> Activo:
    exigir(isinstance(nombre, str) and SEDE.fullmatch(nombre), "Identificador de activo inválido.")
    exigir(isinstance(raw, dict), "Cada activo debe ser una tabla TOML.")
    claves = set(raw)
    exigir(claves - (CLAVES_ACTIVO | CLAVES_ACTIVO_OPCIONALES) == set(),
           f"Clave desconocida en el activo {nombre}.")
    exigir(CLAVES_ACTIVO <= claves, f"Faltan claves obligatorias en el activo {nombre}.")
    try:
        tipo = TipoActivo(raw["tipo"])
        entorno = Entorno(raw["entorno"])
    except ValueError:
        raise ValueError(f"Tipo o entorno inválido en el activo {nombre}.") from None
    exigir(type(raw["autorizado"]) is bool and type(raw["red_externa"]) is bool,
           f"Indicadores inválidos en el activo {nombre}.")
    propietario = _texto(raw["propietario"], f"activos.{nombre}.propietario", 64)
    ubicacion = raw["ubicacion"]
    exigir(isinstance(ubicacion, dict) and ubicacion and all(isinstance(k, str) for k in ubicacion),
           f"Ubicación inválida en el activo {nombre}.")
    acciones = raw["acciones"]
    exigir(isinstance(acciones, list) and 1 <= len(acciones) <= 64,
           f"Lista de acciones inválida en el activo {nombre}.")
    for patron in acciones:
        exigir(isinstance(patron, str) and ACCION.fullmatch(patron) and len(patron) <= 64,
               f"Patrón de acción inválido en el activo {nombre}.")
    exclusiones = raw.get("exclusiones", [])
    exigir(isinstance(exclusiones, list) and len(exclusiones) <= 64 and all(
        isinstance(x, str) and x.strip() and len(x) <= 128 for x in exclusiones),
        f"Exclusiones inválidas en el activo {nombre}.")
    return Activo(
        id=nombre,
        tipo=tipo,
        entorno=entorno,
        propietario=propietario,
        autorizado=raw["autorizado"],
        ubicacion=dict(ubicacion),
        acciones=tuple(acciones),
        exclusiones=tuple(exclusiones),
        red_externa=raw["red_externa"],
    )


def cargar(path: Path = DEFAULT) -> Config:
    """Carga y valida la configuración externa. No realiza conexiones ni crea directorios."""
    ruta = Path(path)
    try:
        raw = tomllib.loads(ruta.read_text("utf-8-sig"))
    except tomllib.TOMLDecodeError:
        raise ValueError("TOML inválido.") from None
    exigir(set(raw) == CLAVES, "La configuración Red debe contener exactamente las claves del contrato.")
    exigir(raw["version"] == 1 and type(raw["version"]) is int, "Versión de configuración no soportada.")
    sede = _texto(raw["sede"], "sede", 32)
    exigir(bool(SEDE.fullmatch(sede)), "Identificador de sede inválido.")
    try:
        modo = Modo(raw["modo"])
    except (ValueError, TypeError):
        raise ValueError("Modo Red inválido.") from None
    datos = _texto(raw["datos"], "datos", 260)
    exigir(not datos.startswith(("//", "\\\\")), "Se requiere un directorio local para datos.")
    destino = (ruta.resolve().parent / datos).resolve()
    acta = _texto(raw["acta"], "acta", 128)
    responsable = _texto(raw["responsable"], "responsable", 64)
    try:
        inicio = instante(raw["vigencia_inicio"])
        fin = instante(raw["vigencia_fin"])
    except (TypeError, ValueError):
        raise ValueError("Vigencia UTC inválida.") from None
    exigir(inicio < fin, "La vigencia debe iniciar antes de finalizar.")
    limites = {k: _entero(raw[k], k, *RANGOS[k]) for k in RANGOS}
    for clave in ("permitir_red_externa", "permitir_produccion"):
        exigir(type(raw[clave]) is bool, f"Indicador inválido en {clave}.")
    externa = raw["permitir_red_externa"]
    produccion = raw["permitir_produccion"]
    tabla = raw["activos"]
    exigir(isinstance(tabla, dict) and 1 <= len(tabla) <= 200,
           "Se requiere al menos un activo y no más de 200.")
    activos: dict[str, Activo] = {}
    for nombre, item in tabla.items():
        activo = _activo(nombre, item)
        if activo.red_externa:
            exigir(externa, f"El activo {nombre} exige permitir_red_externa = true.")
        if activo.entorno is Entorno.PRODUCCION:
            exigir(produccion, f"El activo {nombre} en producción exige permitir_produccion = true.")
        activos[nombre] = activo
    if modo is Modo.SIMULACION:
        exigir(externa is False and produccion is False,
               "El modo simulación no admite red externa ni producción.")
        exigir(all(a.entorno is Entorno.LABORATORIO for a in activos.values()),
               "El modo simulación solo admite activos de laboratorio.")
    return Config(
        ruta=ruta.resolve(),
        version=raw["version"],
        sede=sede,
        modo=modo,
        datos=destino,
        acta=acta,
        responsable=responsable,
        vigencia_inicio=inicio,
        vigencia_fin=fin,
        activos=activos,
        permitir_red_externa=externa,
        permitir_produccion=produccion,
        **limites,
    )


class Alcance:
    """Guardián de alcance: deniega por defecto toda acción no autorizada explícitamente."""

    def __init__(self, cfg: Config):
        self.cfg = cfg

    def autorizar(
        self,
        activo_id: str,
        accion: str,
        *,
        capacidad: Capacidad | None = None,
        ahora: str | datetime | None = None,
        recurso: str = "",
        aprobaciones: frozenset[str] | set[str] = frozenset(),
    ) -> Decision:
        cfg = self.cfg
        vigente, motivo = cfg.vigente(ahora)
        if not vigente:
            return Decision(False, motivo, activo_id, accion)
        activo = cfg.activo(activo_id)
        if activo is None:
            return Decision(False, "Activo fuera de alcance.", activo_id, accion)
        if not activo.autorizado:
            return Decision(False, "Activo no autorizado.", activo_id, accion)
        hosts = activo.ubicacion.get("hosts", [])
        candidatos = [activo_id, recurso, *[str(h) for h in hosts]] if isinstance(hosts, list) else [activo_id, recurso]
        for patron in activo.exclusiones:
            if any(c and fnmatch.fnmatchcase(c, patron) for c in candidatos):
                return Decision(False, "Recurso excluido del alcance.", activo_id, accion)
        if activo.red_externa and not cfg.permitir_red_externa:
            return Decision(False, "Red externa no permitida por la configuración.", activo_id, accion)
        if activo.entorno is Entorno.PRODUCCION and not cfg.permitir_produccion:
            return Decision(False, "Producción no permitida por la configuración.", activo_id, accion)
        if not any(fnmatch.fnmatchcase(accion, patron) for patron in activo.acciones):
            return Decision(False, "Acción no autorizada para el activo.", activo_id, accion)
        if capacidad is not None:
            if capacidad.id != accion:
                raise ValueError("La capacidad no coincide con la acción solicitada.")
            if cfg.modo not in capacidad.modos:
                return Decision(False, f"El modo {cfg.modo.value} no permite {capacidad.id}.", activo_id, accion)
            if capacidad.naturaleza is Naturaleza.EXPLOTACION and cfg.modo is not Modo.ATAQUE_CONTROLADO:
                return Decision(False, "La explotación exige modo ataque_controlado.", activo_id, accion)
            if capacidad.requiere_aprobacion and capacidad.id not in aprobaciones:
                return Decision(False, "Requiere aprobación humana explícita.", activo_id, accion,
                                requiere_aprobacion=True)
        return Decision(True, "Autorizado.", activo_id, accion)
