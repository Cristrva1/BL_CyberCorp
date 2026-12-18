"""Arranque y conservación del aula local."""
import argparse
import json
import sqlite3
from pathlib import Path

from .base import DEFAULT, artefacto, cargar, comprobar_eventos, copiar, exigir, hash_obj, preparar, sha
from .practica import estado
from .servidor import LOOPBACK, servidor


def verificar(paquete):
    cuerpo = {k: v for k, v in paquete.items() if k != "sha256"}
    exigir(cuerpo["formato"] == 1 and hash_obj(cuerpo) == paquete["sha256"], "Paquete alterado.")
    eventos = cuerpo["eventos"]
    if eventos:
        primero = eventos[0]
        exigir(primero["accion"] == "iniciar" and all(
            e["expediente"] == primero["expediente"] for e in eventos), "Expediente incoherente.")
        comprobar_eventos(eventos, cuerpo["sede"], cuerpo["espacio"], primero["version"], primero["anterior"])
        exigir(primero["resultado"]["artefacto"] == artefacto(),
               "Cadena íntegra de otra edición. Verifica el informe con la revisión de su acta.")
    exigir(estado(cuerpo["eventos"]) == cuerpo["informe"], "El informe no concuerda con la bitácora.")
    return paquete["sha256"]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config", type=Path, default=DEFAULT)
    sub = p.add_subparsers(required=True, dest="orden")
    sub.add_parser("servir")
    sub.add_parser("huella")
    for k in ("respaldar", "restaurar", "verificar"):
        sub.add_parser(k).add_argument("archivo", type=Path)
    a = p.parse_args()
    cfg = cargar(a.config)
    if a.orden == "huella":
        print(artefacto())
    elif a.orden == "verificar":
        print("Paquete coherente", verificar(json.loads(a.archivo.read_text("utf-8-sig"))))
    elif a.orden in ("respaldar", "restaurar"):
        origen, destino = cfg.db, a.archivo.resolve()
        if a.orden == "restaurar":
            origen, destino = destino, origen
        n = copiar(cfg, origen, destino)
        print(f"Copia validada con {n} eventos. SHA-256 {sha(destino)}")
    else:
        preparar(cfg)
        with servidor(cfg) as http:
            print(f"CyberCorp · http://{LOOPBACK}:{cfg.puerto}/ · Ctrl+C para salir", flush=True)
            http.serve_forever()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except (OSError, ValueError, sqlite3.Error, KeyError, TypeError) as exc:
        raise SystemExit(f"No se completó la operación ({type(exc).__name__}): {exc}") from None
