"""Tres fachadas de demostración en una sola interfaz de loopback con vida acotada."""
from collections import Counter
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
import time

from cyber.base import exigir, serial
from .honeycomb import responder

RUTAS = {"/portal": "HC-01", "/saas": "HC-02", "/api": "HC-03"}


class Fachada(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def address_string(self):
        return "local"

    def setup(self):
        self.request.settimeout(self.server.espera)
        super().setup()

    def do_GET(self):
        sensor = RUTAS.get(self.path)
        if self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}" or not sensor:
            self.send_response_only(404)
            self.end_headers()
            return
        datos = responder(sensor)
        self.server.visitas[sensor] += 1
        cuerpo = serial(datos).encode()
        self.send_response_only(datos["codigo"])
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'none'")
        self.end_headers()
        self.wfile.write(cuerpo)

    def send_error(self, code, *args):
        self.send_response_only(code)
        self.end_headers()


class Sensor(HTTPServer):
    allow_reuse_address = False

    def __init__(self, puerto, espera):
        super().__init__(("127.0.0.1", puerto), Fachada)
        self.visitas = Counter()
        self.espera = espera
        self.timeout = espera

    def handle_error(self, request, client_address):
        pass

    def lote(self, hora):
        return [dict(sensor=s, hora=hora, cantidad=self.visitas[s], region="desconocida", salud="ok",
                     familia=("sin_actividad" if not self.visitas[s] else
                              "acceso_denegado" if s == "HC-02" else "visita"))
                for s in RUTAS.values()]


def observar(cfg, puerto, segundos, maximo):
    exigir(cfg.modo == "loopback" and 1024 <= puerto <= 65535 and 1 <= segundos <= 300
           and 1 <= maximo <= min(1000, cfg.presupuesto), "Ventana de práctica inválida.")
    ahora = datetime.now(timezone.utc)
    hora = ahora.strftime("%Y-%m-%dT%H:00:00Z")
    fin = time.monotonic() + min(segundos, 3600 - ahora.minute*60 - ahora.second)
    with Sensor(puerto, min(2, cfg.timeout_segundos)) as sensor:
        print(f"Práctica en http://127.0.0.1:{puerto} · /portal /saas /api", flush=True)
        for _ in range(maximo):
            restante = fin - time.monotonic()
            if restante <= 0:
                break
            sensor.timeout = restante
            sensor.handle_request()
        return sensor.lote(hora)
