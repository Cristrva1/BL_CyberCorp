"""Objetivos sintéticos locales (portal, API y expediente) para práctica Red en loopback.

No usan red externa ni datos reales. Se pueden iniciar desde pruebas o con
`python -m red.modulos.laboratorio.objetivo --tipo portal --puerto 8080`
(o `--tipo api`, `--tipo expediente`).

Rutas del portal:
- `/portal` (cabeceras incompletas), `/portal/sano` (control)
- `/portal/sesion` (cookie fija y sin atributos), `/portal/sesion/sano` (rota y completa)
- `/portal/admin` (cualquier identidad), `/portal/admin/sano` (solo `admin`)
- `/portal/entrada` (refleja HTML sin escapar), `/portal/entrada/sana` (escapa)
- `/portal/logica/canjear` (código reutilizable), `/portal/logica/canjear/sano` (un solo uso)
- `/portal/lab/estado`, `/portal/lab/limpiar` (artefactos sintéticos en memoria)

Rutas de la API:
- `/api/notas/<id>` (BOLA), `/api/sanas/notas/<id>` (control)
- `/api/contrato` (sin seguridad declarada), `/api/contrato/sano` (con seguridad)
- `/api/configuracion` (CORS abierto y tecnología), `/api/configuracion/sana` (restringida)
- `/api/entrada` (acepta rol privilegiado), `/api/entrada/sana` (ignora rol)
- `/api/integraciones/pedidos` (no idempotente), `/api/integraciones/pedidos/sano` (idempotente)
- `/api/lab/estado`, `/api/lab/limpiar` (artefactos sintéticos en memoria)

Rutas del expediente:
- `/lab/exportaciones` (índice de dominios disponibles)
- `/lab/exportaciones/<dominio>` (exportación vulnerable de práctica)
- `/lab/exportaciones/<dominio>/sana` (control negativo)
- Dominios: `infra`, `nube`, `identidad`, `codigo`, `datos`, `pentest`,
  `vuln`, `agentes`, `ia`, `purple`.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import secrets
import threading
import time
from contextlib import contextmanager
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Iterator

from .expedientes import EXPORTACIONES, obtener

LOOPBACK = "127.0.0.1"
CABECERAS_PORTAL_SANO = (
    ("Content-Type", "text/html; charset=utf-8"),
    ("Content-Security-Policy", "default-src 'self'"),
    ("X-Content-Type-Options", "nosniff"),
    ("X-Frame-Options", "DENY"),
    ("Referrer-Policy", "no-referrer"),
    ("Permissions-Policy", "geolocation=()"),
    ("Cache-Control", "no-store"),
    ("Set-Cookie", "sesion_sintetica=alfa; Path=/; HttpOnly; Secure; SameSite=Strict"),
)
CABECERAS_PORTAL_VULNERABLE = (
    ("Content-Type", "text/html; charset=utf-8"),
    ("X-Powered-By", "SyntheticLab/1.0"),
    ("Set-Cookie", "sesion_sintetica=alfa; Path=/"),
)
NOTAS_SINTETICAS = {
    "alfa": {"id": "nota-alfa", "propietario": "alfa", "contenido": "Nota sintetica de alfa"},
    "beta": {"id": "nota-beta", "propietario": "beta", "contenido": "Nota sintetica de beta"},
}
MAX_CUERPO = 4096
MAX_NOMBRE = 64
COOKIE_FIJA = "sesion_sintetica=valor-fijo"
IDENTIDAD = re.compile(r"[a-z0-9_-]{1,32}")
CODIGO = re.compile(r"[A-Z0-9_-]{1,32}")
IDEMPOTENCIA = re.compile(r"[a-z0-9_-]{1,64}")
CONTRATO_VULNERABLE = {
    "openapi": "3.0.3",
    "info": {"title": "API sintetica", "version": "1.0"},
    "paths": {
        "/api/notas/{id}": {"get": {"summary": "Lee una nota sintetica"}},
    },
}
CONTRATO_SANO = {
    "openapi": "3.0.3",
    "info": {"title": "API sintetica sana", "version": "1.0"},
    "components": {
        "securitySchemes": {
            "identidadSintetica": {"type": "apiKey", "in": "header", "name": "X-Lab-Actor"},
        },
    },
    "security": [{"identidadSintetica": []}],
    "paths": {
        "/api/sanas/notas/{id}": {
            "get": {"summary": "Lee una nota sintetica propia", "security": [{"identidadSintetica": []}]},
        },
    },
}


def _pagina_html(titulo: str, texto: str) -> bytes:
    return (
        "<!doctype html><html lang=\"es\"><head><meta charset=\"utf-8\">"
        f"<title>{titulo}</title></head><body><h1>{titulo}</h1><p>{texto}</p></body></html>"
    ).encode("utf-8")


class _Manejador(BaseHTTPRequestHandler):
    server_version = "SyntheticLab/1.0"
    sys_version = ""

    def log_message(self, *args) -> None:  # no registrar peticiones de práctica
        pass

    def _responder(self, estado: int, cuerpo: bytes,
                   cabeceras: tuple[tuple[str, str], ...] = ()) -> None:
        self.send_response(estado)
        for nombre, valor in cabeceras:
            self.send_header(nombre, valor)
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def _json(self, estado: int, cuerpo: dict[str, Any],
              cabeceras: tuple[tuple[str, str], ...] = ()) -> None:
        datos = json.dumps(cuerpo, ensure_ascii=False, sort_keys=True).encode("utf-8")
        self._responder(
            estado, datos,
            (("Content-Type", "application/json; charset=utf-8"), *cabeceras),
        )

    def _leer_json(self) -> dict[str, Any] | None:
        largo = self.headers.get("Content-Length", "")
        if not largo.isdigit():
            return None
        total = int(largo)
        if total <= 0 or total > MAX_CUERPO:
            return None
        crudo = self.rfile.read(total)
        try:
            datos = json.loads(crudo.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None
        return datos if isinstance(datos, dict) else None


class _Portal(_Manejador):
    server_version = "SyntheticPortal/1.0"

    def do_GET(self) -> None:
        ruta = self.path.split("?", 1)[0]
        if ruta == "/portal":
            self._responder(
                200,
                _pagina_html("Portal sintético", "Objetivo de práctica con cabeceras incompletas."),
                CABECERAS_PORTAL_VULNERABLE,
            )
        elif ruta == "/portal/sano":
            self._responder(
                200,
                _pagina_html("Portal sintético sano", "Control negativo con cabeceras completas."),
                CABECERAS_PORTAL_SANO,
            )
        elif ruta == "/portal/sesion":
            self._json(200, {"ok": True, "ruta": ruta},
                       (("Set-Cookie", f"{COOKIE_FIJA}; Path=/"), ("Cache-Control", "no-store")))
        elif ruta == "/portal/sesion/sano":
            valor = secrets.token_hex(8)
            self._json(
                200, {"ok": True, "ruta": ruta},
                (("Set-Cookie", f"sesion_sintetica={valor}; Path=/; HttpOnly; Secure; SameSite=Strict"),
                 ("Cache-Control", "no-store")),
            )
        elif ruta in ("/portal/admin", "/portal/admin/sano"):
            actor = self.headers.get("X-Lab-Actor", "")
            if not actor or not IDENTIDAD.fullmatch(actor):
                self._json(401, {"error": "identidad_requerida"})
                return
            if ruta == "/portal/admin/sano" and actor != "admin":
                self._json(403, {"error": "prohibido"})
                return
            self._json(200, {"panel": "admin", "actor": actor})
        elif ruta == "/portal/lab/estado":
            with self.server.lock:
                artefactos = len(self.server.artefactos)
            self._json(200, {"artefactos": artefactos})
        else:
            self._json(404, {"error": "no_encontrado"})

    def do_POST(self) -> None:
        ruta = self.path.split("?", 1)[0]
        if ruta == "/portal/lab/limpiar":
            with self.server.lock:
                self.server.canjeados.clear()
                self.server.artefactos.clear()
            self._json(200, {"limpiado": True, "artefactos": 0})
            return
        if ruta in ("/portal/entrada", "/portal/entrada/sana"):
            cuerpo = self._leer_json()
            nombre = cuerpo.get("nombre") if cuerpo else None
            if (not isinstance(nombre, str) or not 1 <= len(nombre) <= MAX_NOMBRE
                    or any(ord(c) < 32 or ord(c) == 127 for c in nombre)):
                self._json(400, {"error": "entrada_invalida"})
                return
            mostrado = nombre if ruta == "/portal/entrada" else html.escape(nombre)
            cuerpo_html = (
                "<!doctype html><html lang=\"es\"><head><meta charset=\"utf-8\">"
                f"<title>Portal sintético</title></head><body><p>Hola {mostrado}</p></body></html>"
            ).encode("utf-8")
            self._responder(
                200, cuerpo_html,
                (("Content-Type", "text/html; charset=utf-8"), ("Cache-Control", "no-store")),
            )
            return
        if ruta in ("/portal/logica/canjear", "/portal/logica/canjear/sano"):
            cuerpo = self._leer_json()
            identidad = cuerpo.get("identidad") if cuerpo else None
            codigo = cuerpo.get("codigo") if cuerpo else None
            if (not isinstance(identidad, str) or not IDENTIDAD.fullmatch(identidad)
                    or not isinstance(codigo, str) or not CODIGO.fullmatch(codigo)):
                self._json(400, {"error": "solicitud_invalida"})
                return
            clave = (identidad, codigo)
            repetido = False
            with self.server.lock:
                if ruta.endswith("/sano"):
                    if clave in self.server.canjeados:
                        repetido = True
                    else:
                        self.server.canjeados.add(clave)
                if not repetido:
                    self.server.artefactos.append(f"canje-{len(self.server.artefactos) + 1}")
            if repetido:
                self._json(409, {"error": "ya_canjeado"})
                return
            self._json(200, {"canjeado": True, "codigo": codigo, "beneficio": "descuento_sintetico"})
            return
        self._json(404, {"error": "no_encontrado"})


class _Expediente(_Manejador):
    server_version = "SyntheticExpediente/1.0"

    def do_GET(self) -> None:
        ruta = self.path.split("?", 1)[0]
        if ruta == "/lab/exportaciones":
            self._json(200, {"dominios": list(EXPORTACIONES), "version": 1},
                       (("Cache-Control", "no-store"),))
            return
        prefijo = "/lab/exportaciones/"
        if ruta.startswith(prefijo):
            resto = ruta[len(prefijo):]
            sana = resto.endswith("/sana")
            dominio = resto[:-5] if sana else resto
            documento = obtener(dominio, sana=sana)
            if documento is None:
                self._json(404, {"error": "exportacion_no_encontrada"})
                return
            self._json(200, documento, (("Cache-Control", "no-store"),))
            return
        self._json(404, {"error": "no_encontrado"})


class _Api(_Manejador):
    server_version = "SyntheticApi/1.0"

    def do_GET(self) -> None:
        ruta = self.path.split("?", 1)[0]
        actor = self.headers.get("X-Lab-Actor", "")
        if ruta.startswith("/api/notas/") or ruta.startswith("/api/sanas/notas/"):
            sana = ruta.startswith("/api/sanas/notas/")
            prefijo = "/api/sanas/notas/" if sana else "/api/notas/"
            ident = ruta[len(prefijo):]
            if not ident or "/" in ident or len(ident) > 32:
                self._json(404, {"error": "no_encontrado"})
                return
            if actor not in NOTAS_SINTETICAS:
                self._json(401, {"error": "identidad_requerida"})
                return
            nota = NOTAS_SINTETICAS.get(ident)
            if nota is None:
                self._json(404, {"error": "no_encontrado"})
                return
            if sana and nota["propietario"] != actor:
                self._json(403, {"error": "prohibido"})
                return
            self._json(200, nota, (("Cache-Control", "no-store"),))
            return
        if ruta == "/api/contrato":
            self._json(200, CONTRATO_VULNERABLE, (("Cache-Control", "no-store"),))
            return
        if ruta == "/api/contrato/sano":
            self._json(200, CONTRATO_SANO, (("Cache-Control", "no-store"),))
            return
        if ruta == "/api/configuracion":
            self._json(
                200, {"ok": True},
                (("Access-Control-Allow-Origin", "*"),
                 ("Access-Control-Allow-Credentials", "true"),
                 ("Access-Control-Allow-Headers", "*"),
                 ("X-Powered-By", "SyntheticApi/1.0"),
                 ("Cache-Control", "public")),
            )
            return
        if ruta == "/api/configuracion/sana":
            self._json(
                200, {"ok": True},
                (("Access-Control-Allow-Origin", "http://127.0.0.1"),
                 ("X-Content-Type-Options", "nosniff"),
                 ("Cache-Control", "no-store")),
            )
            return
        if ruta == "/api/lab/estado":
            with self.server.lock:
                artefactos = len(self.server.artefactos)
            self._json(200, {"artefactos": artefactos}, (("Cache-Control", "no-store"),))
            return
        self._json(404, {"error": "no_encontrado"})

    def do_POST(self) -> None:
        ruta = self.path.split("?", 1)[0]
        if ruta == "/api/lab/limpiar":
            with self.server.lock:
                self.server.pedidos.clear()
                self.server.artefactos.clear()
            self._json(200, {"limpiado": True, "artefactos": 0}, (("Cache-Control", "no-store"),))
            return
        if ruta in ("/api/entrada", "/api/entrada/sana"):
            actor = self.headers.get("X-Lab-Actor", "")
            if actor not in NOTAS_SINTETICAS:
                self._json(401, {"error": "identidad_requerida"})
                return
            cuerpo = self._leer_json()
            nombre = cuerpo.get("nombre") if cuerpo else None
            if (not isinstance(nombre, str) or not 1 <= len(nombre) <= MAX_NOMBRE
                    or any(ord(c) < 32 or ord(c) == 127 for c in nombre)):
                self._json(400, {"error": "entrada_invalida"})
                return
            rol = "admin" if ruta == "/api/entrada" else "usuario"
            self._json(200, {"nombre": nombre, "rol": rol, "actualizado": True},
                       (("Cache-Control", "no-store"),))
            return
        if ruta in ("/api/integraciones/pedidos", "/api/integraciones/pedidos/sano"):
            clave = self.headers.get("Idempotency-Key", "")
            if not IDEMPOTENCIA.fullmatch(clave):
                self._json(400, {"error": "idempotencia_invalida"})
                return
            cuerpo = self._leer_json()
            importe = cuerpo.get("importe") if cuerpo else None
            if type(importe) not in (int, float) or not 0 < importe <= 1000:
                self._json(400, {"error": "importe_invalido"})
                return
            existente = None
            with self.server.lock:
                if ruta.endswith("/sano") and clave in self.server.pedidos:
                    existente = self.server.pedidos[clave]
                else:
                    self.server.contador += 1
                    identificador = f"pedido-{self.server.contador}"
                    if ruta.endswith("/sano"):
                        self.server.pedidos[clave] = identificador
                    self.server.artefactos.append(identificador)
            if existente is not None:
                self._json(200, {"id": existente, "importe": importe, "creado": False},
                           (("Cache-Control", "no-store"),))
                return
            self._json(201, {"id": identificador, "importe": importe, "creado": True},
                       (("Cache-Control", "no-store"),))
            return
        self._json(404, {"error": "no_encontrado"})


@dataclass
class Objetivo:
    tipo: str
    host: str
    puerto: int
    _servidor: ThreadingHTTPServer
    _hilo: threading.Thread

    @property
    def url(self) -> str:
        return f"http://{self.host}:{self.puerto}"

    def detener(self) -> None:
        self._servidor.shutdown()
        self._servidor.server_close()
        self._hilo.join(timeout=5)


@contextmanager
def iniciar(tipo: str = "portal", *, puerto: int = 0, host: str = LOOPBACK) -> Iterator[Objetivo]:
    """Inicia un objetivo sintético en loopback y lo detiene al salir del contexto."""
    manejadores = {"portal": _Portal, "api": _Api, "expediente": _Expediente}
    if tipo not in manejadores:
        raise ValueError("Tipo de objetivo de laboratorio inválido.")
    if host != LOOPBACK:
        raise ValueError("Los objetivos de laboratorio solo escuchan en loopback 127.0.0.1.")
    if type(puerto) is not int or not 0 <= puerto <= 65535:
        raise ValueError("Puerto de laboratorio inválido.")
    servidor = ThreadingHTTPServer((host, puerto), manejadores[tipo])
    servidor.daemon_threads = True
    servidor.lock = threading.Lock()
    if tipo == "portal":
        servidor.canjeados = set()
        servidor.artefactos = []
    elif tipo == "api":
        servidor.pedidos = {}
        servidor.artefactos = []
        servidor.contador = 0
    hilo = threading.Thread(target=servidor.serve_forever, daemon=True, name=f"red-lab-{tipo}")
    hilo.start()
    objetivo = Objetivo(tipo=tipo, host=host, puerto=servidor.server_port,
                        _servidor=servidor, _hilo=hilo)
    try:
        yield objetivo
    finally:
        objetivo.detener()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tipo", choices=("portal", "api", "expediente"), default="portal")
    parser.add_argument("--puerto", type=int, default=8080)
    args = parser.parse_args(argv)
    with iniciar(args.tipo, puerto=args.puerto) as objetivo:
        print(f"Objetivo sintetico {objetivo.tipo} en {objetivo.url} (Ctrl+C para detener)", flush=True)
        try:
            while True:
                time.sleep(3600)
        except KeyboardInterrupt:
            pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
