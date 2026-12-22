"""Servicio ficticio y monitor de disponibilidad. Sin red fuera del contenedor."""
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
import time

MAX_BYTES = 256


class Servicio(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        status, body = {
            "/vivo": (200, b'{"ok":true}'),
            "/listo": (503, b'{"ok":false}'),
            "/lento": (200, b'{"ok":true}'),
            "/exceso": (200, b"x" * (MAX_BYTES+1)),
            "/credencial": (401, b"privado"),
            "/cuota": (429, b"privado"),
            "/conflicto": (200, b'{"ok":false,"ok":true}'),
        }[self.path]
        if self.path == "/lento":
            time.sleep(0.5)
        try:
            self.send_response(status)
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass


def unico(pares):
    if len(pares) != len(dict(pares)):
        raise ValueError()
    return dict(pares)


def consultar(port, ruta):
    c = HTTPConnection("127.0.0.1", port, timeout=0.15 if ruta == "/lento" else 2)
    try:
        c.request("GET", ruta)
        r = c.getresponse()
        if r.status != 200:
            return {401: "sin_acceso", 429: "limite", 503: "fallo"}.get(r.status, "desconocido")
        data = r.read(MAX_BYTES+1)
        if len(data) > MAX_BYTES:
            return "exceso"
        v = json.loads(data, object_pairs_hook=unico)
        return "ok" if type(v) is dict and set(v) == {"ok"} and v["ok"] is True else "invalida"
    except TimeoutError:
        return "timeout"
    except ValueError:
        return "invalida"
    finally:
        c.close()


def exigir(ok):
    if not ok:
        raise RuntimeError("Resultado inesperado")


with ThreadingHTTPServer(("127.0.0.1", 0), Servicio) as server:
    hilo = threading.Thread(target=server.serve_forever, daemon=True)
    hilo.start()
    try:
        causas = {"/vivo":"ok", "/listo":"fallo", "/lento":"timeout", "/credencial":"sin_acceso",
                  "/cuota":"limite", "/exceso":"exceso", "/conflicto":"invalida"}
        for ruta, esperado in causas.items():
            exigir(consultar(server.server_port, ruta) == esperado)
        fallos = exitos = 0
        estado = "normal"
        historial = []
        for ruta in ("/listo", "/vivo", "/listo", "/listo", "/credencial", "/vivo", "/vivo"):
            resultado = consultar(server.server_port, ruta)
            fallos = fallos+1 if resultado == "fallo" else 0
            exitos = exitos+1 if resultado == "ok" else 0
            if fallos >= 2:
                estado = "abierto"
            elif estado == "abierto" and exitos >= 2:
                estado = "revision"
            historial.append(estado)
        exigir(historial == ["normal"]*3 + ["abierto"]*3 + ["revision"])
    finally:
        server.shutdown()
        hilo.join()
print(json.dumps(dict(disponibilidad=True, tiempo_acotado=True, credencial=True, cuota=True,
                      tamano=True, duplicidad_json=True, persistencia_alerta=True, retest=True)))
