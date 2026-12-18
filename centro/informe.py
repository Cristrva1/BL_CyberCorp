"""Panel autocontenido. Los datos nunca se insertan como código ejecutable."""
import json
import os
from pathlib import Path
import tempfile

from cyber.base import exigir, hash_obj, serial
from .motor import recuperar

RAIZ = Path(__file__).parent


def guardar(destino, contenido):
    archivo = tempfile.NamedTemporaryFile(dir=destino.parent, delete=False)
    try:
        with archivo:
            archivo.write(contenido.encode("utf-8"))
        os.replace(archivo.name, destino)
    finally:
        Path(archivo.name).unlink(missing_ok=True)


def exportar(cfg):
    datos = recuperar(cfg)
    payload = dict(datos, sha256=hash_obj(datos))
    texto = serial(payload)
    html = (RAIZ / "panel.html").read_text("utf-8")
    html = html.replace("/*ESTILOS*/", (RAIZ / "panel.css").read_text("utf-8"))
    html = html.replace("/*CODIGO*/", (RAIZ / "panel.js").read_text("utf-8"))
    html = html.replace("/*DATOS*/", texto.replace("<", "\\u003c").replace(">", "\\u003e"))
    guardar(cfg.destino / "informe.json", texto)
    guardar(cfg.destino / "panel.html", html)
    return cfg.destino / "panel.html"


def verificar(path):
    obj = json.loads(path.read_bytes())
    huella = obj.pop("sha256")
    exigir(hash_obj(obj) == huella, "Cambió el informe.")
    for fila in obj["cortes"] + [obj["ultimo"]]:
        exigir(fila["sha256"] == hash_obj({k:v for k,v in fila.items() if k != "sha256"}),
               "Cambió el corte.")
    return huella
