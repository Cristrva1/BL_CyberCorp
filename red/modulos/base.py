"""Contrato base de los módulos Red: catálogo declarativo; la ejecución la media el Motor."""
from __future__ import annotations

from dataclasses import dataclass

from ..modelo import Capacidad, Modo

# Modos permitidos según la naturaleza de la capacidad.
LECTURA = (Modo.SIMULACION, Modo.LECTURA, Modo.VALIDACION, Modo.ATAQUE_CONTROLADO)
VALIDACION = (Modo.SIMULACION, Modo.VALIDACION, Modo.ATAQUE_CONTROLADO)
EXPLOTACION = (Modo.ATAQUE_CONTROLADO,)


@dataclass(frozen=True)
class ModuloInfo:
    nombre: str
    titulo: str
    fase: int
    estado: str
    capacidades: tuple[Capacidad, ...]
