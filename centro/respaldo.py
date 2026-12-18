"""Instantáneas locales del diario. La huella de recuperación se custodia aparte."""

from contextlib import closing
from dataclasses import replace
import hashlib
import os
from pathlib import Path
import re
import shutil
import sqlite3
import stat
from tempfile import TemporaryDirectory
import time

from cyber.base import exigir
from .config import Config
from .motor import diario, historial


def _local(ruta: Path) -> Path:
    exigir(not str(ruta).startswith(("//", "\\\\")), "Se requiere una ruta local.")
    ruta = ruta.absolute()
    if os.name == "nt":
        import ctypes
        # Unidades extraíbles, fijas o en memoria. Excluye también unidades mapeadas.
        exigir(ctypes.windll.kernel32.GetDriveTypeW(ruta.anchor) in (2, 3, 6)
               and ":" not in str(ruta)[len(ruta.anchor):], "Se requiere una unidad local.")
    for parte in (*reversed(ruta.parents), ruta):
        try:
            info = parte.lstat()
        except FileNotFoundError:
            break
        exigir(not stat.S_ISLNK(info.st_mode) and
               not getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT,
               "La ruta no debe contener enlaces ni redirecciones.")
    return ruta


def _validar(cfg: Config, copia: Path) -> None:
    # Usar el propio inicializador en un directorio desechable para cotejar
    # versión, tablas, índices y restricciones sin inicializar jamás la copia.
    esquema = "SELECT type,name,tbl_name,sql FROM sqlite_master ORDER BY type,name"
    with diario(replace(cfg, datos=copia.parent / "referencia")) as referencia:
        version = referencia.execute("PRAGMA user_version").fetchone()
        objetos = referencia.execute(esquema).fetchall()
    with closing(sqlite3.connect(copia.as_uri() + "?mode=ro&immutable=1", uri=True)) as db:
        db.execute("PRAGMA trusted_schema=OFF")
        exigir(db.execute("PRAGMA user_version").fetchone() == version and
               db.execute(esquema).fetchall() == objetos, "Versión o esquema incompatible.")
        exigir(db.execute("PRAGMA integrity_check").fetchone() == ("ok",), "Copia dañada.")
        exigir(db.execute("SELECT * FROM sede LIMIT 2").fetchall() == [(cfg.sede, cfg.modo)],
               "Sede u origen incompatible.")
        try:
            for _ in historial(db, cfg):
                pass
        except (KeyError, TypeError, ValueError, RecursionError):
            raise ValueError("Bitácora alterada.") from None


def _huella(copia: Path) -> str:
    with copia.open("rb+") as archivo:
        os.fsync(archivo.fileno())
        return hashlib.file_digest(archivo, "sha256").hexdigest()


def respaldar(cfg: Config, destino: Path) -> str:
    """Publica una instantánea SQLite coherente en un archivo nuevo."""
    origen = _local(cfg.base)
    destino = _local(destino)
    exigir(origen.is_file(), "Falta el diario de origen.")
    exigir(destino not in (Path(str(origen) + s) for s in ("-wal", "-shm", "-journal")),
           "Ruta reservada por SQLite.")
    if destino.exists():
        raise FileExistsError("El archivo de destino ya existe.")
    destino.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destino.parent) as tmp:
        copia = Path(tmp) / "copia.sqlite3"
        fin = time.monotonic() + cfg.timeout_segundos

        def avance(estado, pendientes, total):
            if time.monotonic() >= fin:
                raise TimeoutError("Se agotó el plazo de copia del diario.")

        with closing(sqlite3.connect(origen.as_uri() + "?mode=ro", uri=True,
                                     timeout=cfg.timeout_segundos)) as fuente, \
                closing(sqlite3.connect(copia)) as salida:
            fuente.backup(salida, pages=256, progress=avance)
        _validar(cfg, copia)
        huella = _huella(copia)
        os.link(copia, destino)
        return huella


def restaurar(cfg: Config, origen: Path, sha256: str) -> str:
    """Verifica los bytes a publicar y recupera el diario en una sede vacía."""
    exigir(isinstance(sha256, str) and re.fullmatch("[0-9a-fA-F]{64}", sha256),
           "Se requiere la huella SHA-256 del respaldo.")
    origen = _local(origen)
    destino = _local(cfg.base)
    exigir(origen.is_file(), "Falta la copia de origen.")
    if destino.parent.exists() and any(destino.parent.iterdir()):
        raise FileExistsError("La carpeta de recuperación debe estar vacía.")
    destino.parent.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destino.parent.parent) as tmp:
        copia = Path(tmp) / "copia.sqlite3"
        shutil.copyfile(origen, copia)
        huella = _huella(copia)
        exigir(huella == sha256.lower(), "La huella del respaldo no coincide.")
        _validar(cfg, copia)
        destino.parent.mkdir(exist_ok=True)
        if any(destino.parent.iterdir()):
            raise FileExistsError("El destino dejó de estar vacío.")
        # El enlace crea el nombre de una vez o falla si otro proceso lo ocupó.
        os.link(copia, destino)
        return huella
