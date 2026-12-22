"""Carga de la verdad de referencia de los objetivos sintéticos Red."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

VERDAD = Path(__file__).with_name("verdad.json")


def cargar() -> dict[str, Any]:
    """Devuelve la verdad de referencia versionada del laboratorio."""
    datos = json.loads(VERDAD.read_text("utf-8"))
    if not isinstance(datos, dict) or datos.get("version") != 1 or not isinstance(datos.get("objetivos"), dict):
        raise ValueError("Manifiesto de verdad de laboratorio inválido.")
    return datos
