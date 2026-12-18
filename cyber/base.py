"""Configuración e integridad de evidencias locales."""
import hashlib
import json
import re
import sqlite3
import os
import tempfile
import tomllib
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / "config" / "aula.toml"
SCHEMA = 1


def exigir(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


def serial(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def hash_obj(obj):
    return hashlib.sha256(serial(obj).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def artefacto():
    manifest = ROOT / "docs/inventario-original.json"
    original = json.loads(manifest.read_text("utf-8-sig"))["files"]
    for f in original:
        p = ROOT / f["path"]
        exigir(p.resolve().is_relative_to(ROOT) and p.is_file() and sha(p) == f["sha256"],
               "Cambió una fuente del kit. Revisa el inventario antes de iniciar.")
    paths = [manifest, *sorted((ROOT / "cyber").glob("*.py")), *sorted((ROOT / "web").glob("*.*"))]
    return hash_obj({p.relative_to(ROOT).as_posix(): sha(p) for p in paths})


@dataclass(frozen=True)
class Config:
    sede: str
    puerto: int
    datos: Path
    espacios: tuple[str, ...]
    ventana_horas: int
    max_bytes: int
    timeout_segundos: int

    @property
    def db(self):
        return self.datos / (self.sede + ".sqlite3")


def cargar(path=DEFAULT):
    raw = tomllib.loads(path.read_text("utf-8-sig"))
    exigir(raw.pop("modo", None) == "practica" and raw.keys() == Config.__annotations__.keys(),
           "Solo se acepta la configuración completa de práctica.")
    for k, low, high in (("puerto", 1024, 65535), ("ventana_horas", 1, 168),
                         ("max_bytes", 4096, 65536), ("timeout_segundos", 1, 30)):
        exigir(type(raw[k]) is int and low <= raw[k] <= high, f"Valor fuera de rango en {k}.")
    grupos = raw["espacios"]
    exigir(isinstance(grupos, list) and 1 <= len(grupos) <= 50, "Lista de espacios inválida.")
    for nombre in [raw["sede"], *grupos]:
        exigir(isinstance(nombre, str) and re.fullmatch("[a-z0-9][a-z0-9_-]{0,31}", nombre),
               "Identificador de sede o grupo inválido.")
    exigir(len(set(grupos)) == len(grupos), "Espacios repetidos.")
    raw["espacios"] = tuple(grupos)
    destino = raw["datos"]
    exigir(isinstance(destino, str) and destino.strip() and not destino.startswith(("//", "\\\\")),
           "Se requiere un directorio local.")
    raw["datos"] = (path.resolve().parent / destino).resolve()
    return Config(**raw)


def comprobar_eventos(eventos, sede, grupo, inicio=1, previo=None):
    for n, e in enumerate(eventos, inicio):
        cuerpo = {k: v for k, v in e.items() if k != "sha256"}
        exigir(e["sede"] == sede and e["espacio"] == grupo and e["version"] == n
               and e["anterior"] == previo and hash_obj(cuerpo) == e["sha256"],
               "La bitácora no conserva su integridad.")
        previo = e["sha256"]
    return previo


def leer(db, cfg, grupo):
    exigir(grupo in cfg.espacios, "Espacio desconocido.")
    rows = db.execute("SELECT version,cuerpo FROM eventos WHERE espacio=? ORDER BY version", (grupo,))
    eventos = []
    for v, cuerpo in rows:
        e = json.loads(cuerpo)
        exigir(v == e["version"], "La versión de la fila no coincide.")
        eventos.append(e)
    comprobar_eventos(eventos, cfg.sede, grupo)
    return eventos


def validar_db(db, cfg):
    exigir(db.execute("PRAGMA user_version").fetchone()[0] == SCHEMA and
           db.execute("PRAGMA integrity_check").fetchone()[0] == "ok", "Base incompatible o dañada.")
    exigir(db.execute("SELECT sede FROM entorno").fetchall() == [(cfg.sede,)], "Sede incorrecta.")
    for (grupo,) in db.execute("SELECT DISTINCT espacio FROM eventos"):
        leer(db, cfg, grupo)


def preparar(cfg):
    cfg.datos.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(cfg.db)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        if not db.execute("SELECT 1 FROM sqlite_master LIMIT 1").fetchone():
            db.execute("CREATE TABLE entorno(sede TEXT PRIMARY KEY)")
            db.execute("INSERT INTO entorno VALUES(?)", (cfg.sede,))
            db.execute("""CREATE TABLE eventos(espacio TEXT,version INTEGER,cuerpo TEXT NOT NULL,
                       PRIMARY KEY(espacio,version))""")
            db.execute(f"PRAGMA user_version={SCHEMA}")
        validar_db(db, cfg)


def copiar(cfg, origen, destino):
    exigir(origen.is_file(), "No existe la base de origen.")
    with closing(sqlite3.connect(origen.as_uri() + "?mode=ro", uri=True)) as src:
        validar_db(src, cfg)
        destino.parent.mkdir(parents=True, exist_ok=True)
        if destino.exists():
            raise FileExistsError("El destino ya existe.")
        with tempfile.TemporaryDirectory(dir=destino.parent) as tmp:
            copia = Path(tmp) / "copia.sqlite3"
            with closing(sqlite3.connect(copia)) as dst:
                src.backup(dst)
                validar_db(dst, cfg)
                cantidad = dst.execute("SELECT COUNT(*) FROM eventos").fetchone()[0]
            # Crear el nombre definitivo solo si sigue libre. No sustituir otra copia.
            os.link(copia, destino)
            return cantidad
