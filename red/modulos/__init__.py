"""Catálogo declarativo de módulos Red; los adaptadores de práctica viven en subcarpetas."""
from __future__ import annotations

from . import (
    agentes,
    api,
    ataque,
    codigo,
    datos,
    ia,
    identidad,
    informes,
    infraestructura,
    laboratorio,
    nube,
    pentest,
    reconocimiento,
    vulnerabilidades,
    web,
)
from .base import ModuloInfo

_PAQUETES = (
    reconocimiento, web, api, infraestructura, nube, identidad, codigo, datos, ia,
    ataque, pentest, vulnerabilidades, agentes, laboratorio, informes,
)

MODULOS: dict[str, ModuloInfo] = {
    paquete.__name__.rsplit(".", 1)[-1]: ModuloInfo(
        nombre=paquete.__name__.rsplit(".", 1)[-1],
        titulo=paquete.TITULO,
        fase=paquete.FASE,
        estado=paquete.ESTADO,
        capacidades=tuple(paquete.CAPACIDADES),
    )
    for paquete in _PAQUETES
}


def capacidades() -> tuple:
    """Devuelve todas las capacidades declaradas en orden de módulo."""
    return tuple(c for info in MODULOS.values() for c in info.capacidades)
