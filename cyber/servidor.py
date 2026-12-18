"""HTTP de un solo operador. No sirve archivos fuera de los tres recursos de la consola."""
import csv
import json
import secrets
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .base import ROOT, exigir, hash_obj, serial
from .practica import Aula, estado

LOOPBACK = "127.0.0.1"
WEB = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
       "/app.css": ("app.css", "text/css")}


def biblioteca():
    campos = ("grupo", "nombre", "uso", "primera_verificacion", "origen")
    with (ROOT / "Directorio-de-recursos.csv").open(encoding="utf-8-sig", newline="") as f:
        recursos = [{k: r[k] for k in campos} for r in csv.DictReader(f)]
    lineas = (ROOT / "operacion/Prompts.md").read_text("utf-8").splitlines()
    return dict(recursos=recursos, instruccion=lineas[6].lstrip("> "),
                prompts=[[c.strip() for c in x.strip("|").split("|")] for x in lineas if x.startswith("| P0") or x.startswith("| P1")])


def paquete(eventos, grupo, sede):
    if eventos:
        ultimo = eventos[-1]["expediente"]
        eventos = [e for e in eventos if e["expediente"] == ultimo]
    body = dict(formato=1, sede=sede, espacio=grupo, eventos=eventos, informe=estado(eventos))
    return body | {"sha256": hash_obj(body)}


def servidor(cfg):
    aula, token = Aula(cfg), secrets.token_urlsafe(32)

    assets = {p: ((ROOT / "web" / name).read_bytes(), mime) for p, (name, mime) in WEB.items()}

    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            super().setup()
            self.connection.settimeout(cfg.timeout_segundos)

        def log_message(self, *_):
            pass

        def enviar(self, code, obj, mime="application/json", archivo=None):
            payload = obj if isinstance(obj, bytes) else serial(obj).encode()
            self.send_response(code)
            self.send_header("Content-Type", mime + "; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Security-Policy", "default-src 'self'; object-src 'none'; "
                             "base-uri 'none'; frame-ancestors 'none'; form-action 'self'")
            if archivo:
                self.send_header("Content-Disposition", f'attachment; filename="{archivo}.json"')
            self.end_headers()
            self.wfile.write(payload)

        def origen(self):
            return self.headers.get_all("Host") == [host] and self.headers.get(
                "Sec-Fetch-Site", "none") in ("same-origin", "none")

        def do_GET(self):
            if not self.origen():
                return self.enviar(403, {"error": "Origen inválido."})
            if self.path.startswith("/?vista="):
                return self.enviar(200, *assets["/"])
            if self.path in assets:
                return self.enviar(200, *assets[self.path])
            if self.path == "/api/sesion":
                return self.enviar(200, dict(sede=cfg.sede, espacios=cfg.espacios, token=token,
                                           horas=cfg.ventana_horas, digest=aula.digest))
            if self.path == "/api/biblioteca":
                return self.enviar(200, biblioteca())
            prefijo, _, grupo = self.path.rpartition("/")
            if grupo not in cfg.espacios or prefijo not in ("/api/estado", "/api/exportar"):
                return self.enviar(404, {"error": "Recurso desconocido."})
            try:
                eventos = aula.eventos(grupo)
                if prefijo == "/api/estado":
                    return self.enviar(200, estado(eventos))
                return self.enviar(200, paquete(eventos, grupo, cfg.sede), archivo=f"{grupo}-v{len(eventos)}")
            except (ValueError, KeyError, sqlite3.Error):
                return self.enviar(409, {"error": "Comprueba la integridad de la bitácora."})

        def do_POST(self):
            if not (self.origen() and self.headers.get_all("Origin") == ["http://" + host]
                    and self.headers.get_all("X-Practica") == [token] and self.path == "/api/accion"):
                return self.enviar(403, {"error": "Origen o sesión inválidos. Recarga la página."})
            try:
                exigir(self.headers.get_content_type() == "application/json" and
                       not self.headers.get_all("Transfer-Encoding") and
                       len(self.headers.get_all("Content-Length", [])) == 1, "Solicitud inválida.")
                n = int(self.headers["Content-Length"])
                exigir(0 < n <= cfg.max_bytes, "Tamaño de solicitud inválido.")
                data = json.loads(self.rfile.read(n).decode("utf-8"))
                exigir(isinstance(data, dict) and set(data) == {"espacio", "version", "accion", "datos"},
                       "Solicitud incompleta.")
                result = aula.ejecutar(data["espacio"], data["version"], data["accion"], data["datos"])
                return self.enviar(200, result)
            except (UnicodeError, json.JSONDecodeError, RecursionError):
                return self.enviar(400, {"error": "JSON incorrecto."})
            except ValueError as exc:
                return self.enviar(409, {"error": str(exc)})
            except (OSError, sqlite3.Error, KeyError, TypeError):
                return self.enviar(500, {"error": "No se pudo confirmar la operación. Recarga para conciliar."})

    http = ThreadingHTTPServer((LOOPBACK, cfg.puerto), Handler)
    host = f"{LOOPBACK}:{http.server_port}"
    return http
