"""Prueba opcional de la interfaz. Usa una base temporal y un puerto efímero."""
import argparse
import json
import subprocess
import tempfile
import threading
from dataclasses import replace
from pathlib import Path

from cyber.__main__ import verificar
from cyber.base import ROOT, cargar, preparar
from cyber.servidor import servidor

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("salida", type=Path)
    args = parser.parse_args()
    args.salida.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory() as tmp:
        cfg = replace(cargar(), datos=Path(tmp), puerto=0)
        preparar(cfg)
        with servidor(cfg) as server:
            worker = threading.Thread(target=server.serve_forever)
            worker.start()
            try:
                subprocess.run(["node", str(ROOT / "tests/navegador.cjs"),
                                str(server.server_port), str(args.salida.resolve())], check=True, timeout=100)
            finally:
                server.shutdown()
                worker.join()
    pack = json.loads((args.salida / "evidencia.json").read_text("utf-8"))
    print("SHA-256 de contenido", verificar(pack))
    print("Eventos", len(pack["eventos"]), "Resumen", pack["informe"]["resumen"])
