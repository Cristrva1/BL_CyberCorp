"""Frontera de configuración. Los datos del aula no se mezclan con agregados importados."""
from dataclasses import dataclass
import json
from pathlib import Path
import re
import tomllib

from cyber.base import ROOT, exigir, hash_obj, sha

DEFAULT = ROOT / "config/centro.toml"
MODOS = ("normal", "incidente", "sin_datos")
ALIAS = re.compile("[a-z0-9][a-z0-9_-]{0,31}")


@dataclass(frozen=True)
class Config:
    sede: str
    datos: Path
    modo: str
    limite_tareas: int
    presupuesto: int
    max_bytes: int
    timeout_segundos: int
    puerto_local: int
    modelo: str
    max_consultas: int

    @property
    def destino(self):
        return self.datos / self.sede / self.modo

    @property
    def base(self):
        return self.destino / "centro.sqlite3"


def cargar(path=DEFAULT):
    raw = tomllib.loads(path.read_text("utf-8-sig"))
    exigir(raw.keys() == Config.__annotations__.keys(), "Configuración incompleta o desconocida.")
    exigir(raw["modo"] in ("simulacion", "agregados", "loopback"), "Origen no reconocido.")
    exigir(isinstance(raw["sede"], str) and ALIAS.fullmatch(raw["sede"]), "Sede inválida.")
    exigir(isinstance(raw["modelo"], str) and re.fullmatch("[a-zA-Z0-9_.:-]{1,100}", raw["modelo"])
           and "cloud" not in raw["modelo"].lower(), "Modelo local inválido.")
    for key, lo, hi in (("limite_tareas", 1, 49), ("presupuesto", 1, 10**9),
                        ("max_bytes", 1024, 2**20), ("timeout_segundos", 1, 120),
                        ("puerto_local", 1024, 65535), ("max_consultas", 2, 98)):
        exigir(type(raw[key]) is int and lo <= raw[key] <= hi, f"Valor inválido en {key}.")
    ruta = raw["datos"]
    exigir(isinstance(ruta, str) and ruta.strip() and not ruta.startswith(("//", "\\\\")),
           "Se requiere una ruta local.")
    raw["datos"] = (path.resolve().parent / ruta).resolve()
    return Config(**raw)


def revision():
    root = Path(__file__).parent
    return hash_obj({p.name: sha(p) for p in sorted(root.iterdir())
                     if p.suffix in (".py", ".html", ".js", ".css")})


def unicos(pares):
    obj = dict(pares)
    exigir(len(obj) == len(pares), "Claves JSON repetidas.")
    return obj


def leer_json(stream, limite):
    datos = stream.read(limite + 1)
    exigir(len(datos) <= limite, "Entrada demasiado grande.")
    return json.loads(datos.decode("utf-8"), object_pairs_hook=unicos,
                      parse_constant=lambda _: exigir(False, "Número inválido."))
