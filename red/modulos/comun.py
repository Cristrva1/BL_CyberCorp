"""Utilidades compartidas por los adaptadores de práctica (solo laboratorio en loopback)."""
from __future__ import annotations

import http.client
import ipaddress
import json
import re
from dataclasses import dataclass
from typing import Any

from ..modelo import Activo, Entorno
from ..nucleo.contratos import AccionBloqueada, ContextoEjecucion

MAX_CUERPO = 65536
AGENTE_USUARIO = "CyberCorp-Red-Lab/2.0"
IDENTIDAD = re.compile(r"[a-z0-9_-]{1,32}")


@dataclass(frozen=True)
class Respuesta:
    estado: int
    cabeceras: dict[str, str]
    cuerpo: bytes


def es_loopback(host: str) -> bool:
    if host.lower() == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def resolver_objetivo(activo: Activo, cfg: Any) -> tuple[str, int, str]:
    """Obtiene host/puerto/esquema del activo y exige laboratorio en loopback."""
    if activo.entorno is not Entorno.LABORATORIO:
        raise AccionBloqueada("Los adaptadores de práctica solo operan activos de laboratorio.")
    ubicacion = activo.ubicacion
    hosts = ubicacion.get("hosts")
    puertos = ubicacion.get("puertos")
    esquemas = ubicacion.get("esquemas")
    if not isinstance(hosts, list) or not hosts or not all(isinstance(h, str) and h.strip() for h in hosts):
        raise AccionBloqueada("El activo no declara hosts válidos.")
    if not isinstance(puertos, list) or not puertos or not all(
        type(p) is int and 1 <= p <= 65535 for p in puertos
    ):
        raise AccionBloqueada("El activo no declara puertos válidos.")
    if not isinstance(esquemas, list) or not esquemas or not all(isinstance(e, str) for e in esquemas):
        raise AccionBloqueada("El activo no declara esquemas válidos.")
    host = hosts[0]
    puerto = puertos[0]
    esquema = esquemas[0].lower()
    if not es_loopback(host):
        raise AccionBloqueada("El destino de práctica debe estar en loopback.")
    if esquema != "http":
        raise AccionBloqueada("El adaptador de práctica solo admite HTTP de laboratorio.")
    return host, puerto, esquema


def validar_ruta(activo: Activo, ruta: Any) -> str:
    """Exige que la ruta solicitada esté en la allowlist declarada del activo."""
    if (not isinstance(ruta, str) or not ruta.startswith("/") or len(ruta) > 256
            or ".." in ruta or any(ord(c) < 32 for c in ruta)
            or "?" in ruta or "#" in ruta):
        raise AccionBloqueada("Ruta de laboratorio inválida.")
    rutas = activo.ubicacion.get("rutas")
    if (not isinstance(rutas, list) or not rutas
            or not all(isinstance(r, str) and r.startswith("/") for r in rutas)
            or ruta not in rutas):
        raise AccionBloqueada("Ruta fuera de la allowlist del activo.")
    return ruta


def cabecera_identidad(activo: Activo) -> str:
    """Nombre de cabecera sintética de identidad de prueba; sin credenciales reales."""
    valor = activo.ubicacion.get("cabecera_identidad", "X-Lab-Actor")
    if not isinstance(valor, str) or not valor.replace("-", "").isalnum() or len(valor) > 64:
        raise AccionBloqueada("Cabecera de identidad de prueba inválida.")
    return valor


def identidad_sintetica(parametros: dict[str, Any], clave: str = "identidad",
                        defecto: str = "alfa") -> str:
    """Valida una identidad sintética de laboratorio."""
    valor = parametros.get(clave, defecto)
    if not isinstance(valor, str) or not IDENTIDAD.fullmatch(valor):
        raise AccionBloqueada("Identidad sintética inválida.")
    return valor


def solicitar(ctx: ContextoEjecucion, host: str, puerto: int, metodo: str, ruta: str,
              *, cuerpo: Any = None, cabeceras: dict[str, str] | None = None,
              max_cuerpo: int = MAX_CUERPO) -> Respuesta:
    """Realiza una petición HTTP de práctica comprobando la parada y los límites."""
    if metodo not in ("GET", "POST"):
        raise ValueError("Método no permitido en adaptadores de práctica.")
    ctx.comprobar_parada()
    finales = {"User-Agent": AGENTE_USUARIO, "Connection": "close"}
    if cabeceras is not None:
        if not isinstance(cabeceras, dict):
            raise ValueError("Cabeceras de práctica inválidas.")
        for nombre, valor in cabeceras.items():
            if (not isinstance(nombre, str) or not isinstance(valor, str) or not nombre.strip()
                    or any(ord(c) < 32 or ord(c) == 127 for c in nombre + valor)):
                raise ValueError("Cabecera de práctica inválida.")
            finales[nombre] = valor
    datos = None
    if cuerpo is not None:
        datos = json.dumps(cuerpo, ensure_ascii=False, sort_keys=True).encode("utf-8")
        finales.setdefault("Content-Type", "application/json")
    conexion = http.client.HTTPConnection(host, puerto, timeout=ctx.timeout_segundos)
    try:
        conexion.request(metodo, ruta, body=datos, headers=finales)
        respuesta = conexion.getresponse()
        leido = respuesta.read(max_cuerpo + 1)
        if len(leido) > max_cuerpo:
            raise ValueError("Respuesta demasiado grande.")
        cabeceras_mapa: dict[str, str] = {}
        for nombre, valor in respuesta.getheaders():
            cabeceras_mapa.setdefault(nombre.lower(), valor)
        return Respuesta(respuesta.status, cabeceras_mapa, leido)
    finally:
        conexion.close()


def como_json(respuesta: Respuesta) -> dict[str, Any] | None:
    """Intenta interpretar el cuerpo como un objeto JSON; devuelve None si no lo es."""
    if not respuesta.cuerpo:
        return None
    try:
        datos = json.loads(respuesta.cuerpo.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None
    return datos if isinstance(datos, dict) else None
