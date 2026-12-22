"""Lectura y validación acotada de planes JSON externos (orquestación y horarios)."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

MAX_ARCHIVO = 65536
MAX_PARAMETROS_BYTES = 4096
CLAVE_PARAMETRO = re.compile(r"[A-Za-z0-9_.-]{1,64}")


def leer_json(ruta: Path, *, maximo: int = MAX_ARCHIVO) -> Any:
    """Lee un JSON local con tamaño limitado y errores aptos para CLI."""
    archivo = Path(ruta)
    if not archivo.is_file():
        raise ValueError("Archivo JSON inexistente.")
    try:
        if archivo.stat().st_size > maximo:
            raise ValueError("Archivo JSON demasiado grande.")
        return json.loads(archivo.read_text("utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        raise ValueError("JSON inválido.") from None


def texto(valor: Any, campo: str, maximo: int = 512) -> str:
    """Valida una cadena no vacía y acotada."""
    if not isinstance(valor, str) or not valor.strip() or len(valor) > maximo:
        raise ValueError(f"Texto inválido en {campo}.")
    return valor.strip()


def parametros(valor: Any, campo: str = "parametros") -> dict[str, Any]:
    """Valida parámetros JSON acotados: claves simples y tamaño serializado máximo."""
    if valor is None:
        return {}
    if not isinstance(valor, dict):
        raise ValueError(f"{campo} debe ser un objeto JSON.")
    if len(valor) > 64:
        raise ValueError(f"{campo} supera el número de claves permitido.")
    for clave in valor:
        if not isinstance(clave, str) or not CLAVE_PARAMETRO.fullmatch(clave):
            raise ValueError(f"Clave inválida en {campo}.")
    try:
        serializado = json.dumps(
            valor, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False,
        )
    except (TypeError, ValueError):
        raise ValueError(f"{campo} no es JSON válido.") from None
    if len(serializado.encode("utf-8")) > MAX_PARAMETROS_BYTES:
        raise ValueError(f"{campo} supera el tamaño permitido.")
    return dict(valor)
