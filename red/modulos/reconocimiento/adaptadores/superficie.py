"""Adaptador `recon.superficie`: declara la superficie autorizada sin salir a la red."""
from __future__ import annotations

from typing import Any

from ....modelo import Resultado
from ....nucleo.contratos import ContextoEjecucion, Salida


def _textos(valor: Any, maximo: int = 128) -> list[str]:
    if not isinstance(valor, list):
        return []
    return [str(item)[:maximo] for item in valor]


def _puertos(valor: Any) -> list[int]:
    if not isinstance(valor, list):
        return []
    return [item for item in valor if type(item) is int and 1 <= item <= 65535][:256]


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    activo = ctx.activo
    ubicacion = activo.ubicacion
    hosts = _textos(ubicacion.get("hosts"))
    puertos = _puertos(ubicacion.get("puertos"))
    esquemas = _textos(ubicacion.get("esquemas"), 16)
    rutas = _textos(ubicacion.get("rutas"))
    completa = bool(hosts and puertos and esquemas and rutas)
    datos = {
        "activo": activo.id,
        "hosts": hosts,
        "puertos": puertos,
        "esquemas": esquemas,
        "rutas": rutas,
        "superficie_declarada": completa,
    }
    metricas = {"hosts": len(hosts), "puertos": len(puertos), "rutas": len(rutas)}
    if not completa:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="El activo no declara superficie completa (hosts, puertos, esquemas y rutas).",
                metricas=metricas,
            ),
            datos,
        )
    return Salida(
        Resultado(
            estado="ok",
            resumen="Superficie declarada por el propietario dentro del alcance.",
            metricas=metricas,
        ),
        datos,
    )
