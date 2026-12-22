"""Adaptador `recon.inventario`: normaliza el activo autorizado desde la configuración."""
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
    datos = {
        "activo": activo.id,
        "tipo": activo.tipo.value,
        "entorno": activo.entorno.value,
        "propietario": activo.propietario,
        "autorizado": activo.autorizado,
        "red_externa": activo.red_externa,
        "hosts": _textos(ubicacion.get("hosts")),
        "puertos": _puertos(ubicacion.get("puertos")),
        "esquemas": _textos(ubicacion.get("esquemas"), 16),
        "rutas": _textos(ubicacion.get("rutas")),
        "acciones": list(activo.acciones),
        "exclusiones": len(activo.exclusiones),
    }
    return Salida(
        Resultado(
            estado="ok",
            resumen="Inventario normalizado del activo autorizado.",
            metricas={"rutas": len(datos["rutas"]), "acciones": len(datos["acciones"])},
        ),
        datos,
    )
