"""Evidencia redactada y bitácora de auditoría encadenada (base de la capa Red)."""
from __future__ import annotations

import hashlib
import json
import re
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from cyber.base import serial

SENSIBLE = re.compile(
    r"(pass(word|wd)?|secret|token|authorization|cookie|api[_-]?key|clave|credencial)",
    re.IGNORECASE,
)
SENSIBLE_TEXTO = re.compile(
    r"\bBearer\s+[A-Za-z0-9._~+/=-]+"
    r"|\b(?:password|passwd|secret|token|authorization|cookie|api[_-]?key|clave|credencial)"
    r"\s*[:=]\s*[^\s,;]+",
    re.IGNORECASE,
)
ID_EVIDENCIA = re.compile(r"ev-[0-9a-f]{16}")
CORRELACION = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")


def _marca_utc(valor: str | datetime | None = None) -> str:
    """Normaliza una marca UTC; exige zona horaria cuando es fecha."""
    marca = valor if valor is not None else datetime.now(timezone.utc)
    if isinstance(marca, str):
        try:
            marca = datetime.fromisoformat(marca.replace("Z", "+00:00"))
        except ValueError:
            raise ValueError("La fecha de evidencia debe ser ISO-8601 válida.") from None
    if not isinstance(marca, datetime) or marca.tzinfo is None:
        raise ValueError("La fecha de evidencia debe incluir zona horaria.")
    return marca.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def redactar(valor: Any, profundidad: int = 0) -> Any:
    """Elimina campos sensibles por nombre y trunca cadenas largas antes de registrar."""
    if profundidad > 8:
        return "[TRUNCADO]"
    if isinstance(valor, dict):
        salida = {}
        for clave, item in valor.items():
            nombre = str(clave)
            salida[nombre] = "[REDACTADO]" if SENSIBLE.search(nombre) else redactar(item, profundidad + 1)
        return salida
    if isinstance(valor, (list, tuple)):
        return [redactar(item, profundidad + 1) for item in valor]
    if isinstance(valor, str):
        return SENSIBLE_TEXTO.sub("[REDACTADO]", valor)[:512]
    if isinstance(valor, (bool, int, float)) or valor is None:
        return valor
    return str(valor)[:512]


class Bitacora:
    """Registro JSONL local encadenado por SHA-256. No sustituye custodia externa."""

    def __init__(self, ruta: Path):
        self.ruta = Path(ruta)

    def eventos(self) -> list[dict[str, Any]]:
        if not self.ruta.exists():
            return []
        return [json.loads(linea) for linea in self.ruta.read_text("utf-8").splitlines() if linea.strip()]

    def registrar(
        self,
        *,
        actor: str,
        accion: str,
        activo: str = "",
        capacidad: str = "",
        estado: str = "ok",
        detalle: dict[str, Any] | None = None,
        utc: str | datetime | None = None,
    ) -> dict[str, Any]:
        previos = self.eventos()
        cuerpo = {
            "secuencia": len(previos) + 1,
            "utc": _marca_utc(utc),
            "actor": str(actor),
            "accion": str(accion),
            "activo": str(activo),
            "capacidad": str(capacidad),
            "estado": str(estado),
            "detalle": redactar(detalle or {}),
            "previo": previos[-1]["huella"] if previos else "",
        }
        huella = hashlib.sha256(serial(cuerpo).encode("utf-8")).hexdigest()
        evento = cuerpo | {"huella": huella}
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        with self.ruta.open("a", encoding="utf-8", newline="\n") as archivo:
            archivo.write(serial(evento) + "\n")
        return evento

    def verificar(self) -> bool:
        previo = ""
        try:
            eventos = self.eventos()
        except (OSError, ValueError):
            return False
        for numero, evento in enumerate(eventos, 1):
            if not isinstance(evento, dict):
                return False
            cuerpo = {k: v for k, v in evento.items() if k != "huella"}
            if (evento.get("secuencia") != numero or evento.get("previo") != previo
                    or hashlib.sha256(serial(cuerpo).encode("utf-8")).hexdigest() != evento.get("huella")):
                return False
            previo = evento["huella"]
        return True


class AlmacenEvidencia:
    """Artefactos redactados con huella y manifiestos verificables por correlación."""

    def __init__(self, raiz: Path):
        self.raiz = Path(raiz)
        self._lock = threading.Lock()

    def _ruta(self, id_evidencia: Any) -> Path:
        if isinstance(id_evidencia, dict):
            id_evidencia = id_evidencia.get("id")
        if not isinstance(id_evidencia, str) or not ID_EVIDENCIA.fullmatch(id_evidencia):
            raise ValueError("Identificador de evidencia inválido.")
        return self.raiz / f"{id_evidencia}.json"

    def guardar(self, *, correlacion: str, activo: str, capacidad: str,
                datos: dict[str, Any], utc: str | datetime | None = None) -> dict[str, str]:
        """Guarda un artefacto redactado y devuelve su referencia {id, sha256}."""
        if not isinstance(datos, dict):
            raise ValueError("Los datos de evidencia deben ser un objeto.")
        contenido = {
            "version": 1,
            "correlacion": str(correlacion),
            "utc": _marca_utc(utc),
            "activo": str(activo),
            "capacidad": str(capacidad),
            "datos": redactar(datos),
        }
        huella = hashlib.sha256(serial(contenido).encode("utf-8")).hexdigest()
        ident = f"ev-{huella[:16]}"
        ruta = self.raiz / f"{ident}.json"
        texto = serial(contenido) + "\n"
        with self._lock:
            self.raiz.mkdir(parents=True, exist_ok=True)
            if ruta.exists():
                if ruta.read_text("utf-8") != texto:
                    raise ValueError("Colisión de evidencia; no se sobrescribe.")
            else:
                with ruta.open("x", encoding="utf-8", newline="\n") as archivo:
                    archivo.write(texto)
        return {"id": ident, "sha256": huella}

    def leer(self, referencia: str | dict[str, Any]) -> dict[str, Any]:
        ruta = self._ruta(referencia)
        ident = referencia.get("id") if isinstance(referencia, dict) else referencia
        if not ruta.is_file():
            raise ValueError("Evidencia inexistente.")
        contenido = json.loads(ruta.read_text("utf-8"))
        huella = hashlib.sha256(serial(contenido).encode("utf-8")).hexdigest()
        if (ident != f"ev-{huella[:16]}"
                or (isinstance(referencia, dict) and referencia.get("sha256") not in (None, huella))):
            raise ValueError("La evidencia no coincide con su huella.")
        return contenido

    def verificar(self, referencia: str | dict[str, Any]) -> bool:
        try:
            self.leer(referencia)
            return True
        except (OSError, ValueError, json.JSONDecodeError):
            return False

    def guardar_manifiesto(self, *, correlacion: str, evidencias: list[dict[str, str]] | tuple[dict[str, str], ...],
                           utc: str | datetime | None = None,
                           metadatos: dict[str, Any] | None = None) -> dict[str, Any]:
        """Crea un manifiesto encadenado a las referencias de evidencia dadas."""
        if not isinstance(correlacion, str) or not CORRELACION.fullmatch(correlacion):
            raise ValueError("Correlación inválida para el manifiesto.")
        referencias = []
        for ref in evidencias:
            if not isinstance(ref, dict) or set(ref) != {"id", "sha256"} or not self.verificar(ref):
                raise ValueError("El manifiesto solo admite evidencia verificable.")
            referencias.append({"id": ref["id"], "sha256": ref["sha256"]})
        cuerpo = {
            "version": 1,
            "correlacion": correlacion,
            "utc": _marca_utc(utc),
            "evidencias": referencias,
            "metadatos": redactar(metadatos or {}),
        }
        huella = hashlib.sha256(serial(cuerpo).encode("utf-8")).hexdigest()
        manifiesto = cuerpo | {"huella": huella}
        destino = self.raiz / "manifiestos" / f"{correlacion}.json"
        texto = serial(manifiesto) + "\n"
        with self._lock:
            destino.parent.mkdir(parents=True, exist_ok=True)
            if destino.exists():
                if destino.read_text("utf-8") != texto:
                    raise ValueError("Ya existe un manifiesto distinto para esa correlación.")
            else:
                with destino.open("x", encoding="utf-8", newline="\n") as archivo:
                    archivo.write(texto)
        return manifiesto

    def verificar_manifiesto(self, manifiesto: dict[str, Any]) -> bool:
        try:
            if not isinstance(manifiesto, dict):
                return False
            cuerpo = {k: v for k, v in manifiesto.items() if k != "huella"}
            if hashlib.sha256(serial(cuerpo).encode("utf-8")).hexdigest() != manifiesto.get("huella"):
                return False
            evidencias = manifiesto.get("evidencias")
            if not isinstance(evidencias, list):
                return False
            return all(isinstance(ref, dict) and self.verificar(ref) for ref in evidencias)
        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            return False

    def manifiestos(self) -> list[dict[str, Any]]:
        """Carga los manifiestos guardados bajo la raíz de evidencia."""
        carpeta = self.raiz / "manifiestos"
        if not carpeta.is_dir():
            return []
        salida = []
        for ruta in sorted(carpeta.glob("*.json")):
            try:
                salida.append(json.loads(ruta.read_text("utf-8")))
            except (OSError, ValueError):
                salida.append({"correlacion": ruta.stem, "huella": "", "evidencias": [], "ilegible": True})
        return salida
