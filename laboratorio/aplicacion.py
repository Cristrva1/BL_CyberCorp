"""Ejecutable sintético. El proceso y su cliente solo usan loopback del contenedor."""
import hashlib
import hmac
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import secrets
import sqlite3
import threading

sesiones = {secrets.token_hex(32): "norte", secrets.token_hex(32): "sur"}
clave = secrets.token_bytes(32)
cola = []


def exigir(ok):
    if not ok:
        raise RuntimeError("Contrato incumplido")


class Portal(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        sede = sesiones.get(self.headers.get("Authorization", ""))
        estado = 401 if not sede else 200 if self.path == "/"+sede else 403
        cuerpo = json.dumps([len(cola)+1, estado], separators=(",", ":")).encode()
        cola.append((cuerpo, hmac.digest(clave, cuerpo, "sha256")))
        self.send_response(estado)
        self.send_header("Cache-Control", "no-store")
        if estado == 200:
            self.send_header("Set-Cookie", "sesion="+secrets.token_hex(16)+"; HttpOnly; Secure; SameSite=Strict")
        self.end_headers()
        if estado == 200:
            self.wfile.write(sede.encode())


def cliente(puerto, sede, token, esperado):
    c = HTTPConnection("127.0.0.1", puerto, timeout=3)
    try:
        c.request("GET", "/"+sede, headers={"Authorization": token} if token else {})
        r = c.getresponse()
        exigir(r.status == esperado and r.getheader("Cache-Control") == "no-store")
        exigir(r.read() == (sede.encode() if esperado == 200 else b""))
        cookie = r.getheader("Set-Cookie")
        if esperado == 200:
            exigir({"HttpOnly", "Secure", "SameSite=Strict"} <= set(cookie.split("; ")))
        else:
            exigir(cookie is None)
    finally:
        c.close()


def recibir(db, paquete):
    cuerpo, firma = paquete
    if not hmac.compare_digest(hmac.digest(clave, cuerpo, "sha256"), firma):
        return "rechazado"
    indice, estado = json.loads(cuerpo)
    if db.execute("INSERT OR IGNORE INTO eventos VALUES (?,?)", (indice, estado)).rowcount:
        return "nuevo"
    previo = db.execute("SELECT estado FROM eventos WHERE id=?", (indice,)).fetchone()
    return "duplicado" if previo == (estado,) else "conflicto"


with HTTPServer(("127.0.0.1", 0), Portal) as server:
    hilo = threading.Thread(target=server.serve_forever, daemon=True)
    hilo.start()
    try:
        a, b = sesiones
        for sede, token, estado in (("norte", a, 200), ("sur", b, 200), ("norte", None, 401),
                                    ("sur", a, 403), ("norte", b, 403)):
            cliente(server.server_port, sede, token, estado)
        del sesiones[a]
        cliente(server.server_port, "norte", a, 401)
    finally:
        server.shutdown()
        hilo.join()

with sqlite3.connect("/tmp/eventos.sqlite3") as db:
    db.execute("CREATE TABLE eventos(id INTEGER PRIMARY KEY, estado INTEGER NOT NULL)")
    for i in (0, 2, 3, 4, 5):
        exigir(recibir(db, cola[i]) == "nuevo")
    exigir(db.execute("SELECT max(id)-count(*) FROM eventos").fetchone() == (1,))
    exigir(recibir(db, (b"[2,403]", cola[1][1])) == "rechazado")
    exigir(recibir(db, cola[1]) == "nuevo")
    exigir(recibir(db, cola[1]) == "duplicado")
    exigir(recibir(db, (b"[2,403]", hmac.digest(clave, b"[2,403]", "sha256"))) == "conflicto")
    exigir(db.execute("SELECT estado,count(*) FROM eventos GROUP BY estado ORDER BY estado").fetchall()
           == [(200, 2), (401, 2), (403, 2)])
db.close()
print(json.dumps(dict(http=True, aislamiento=True, revocacion=True, cookie=True, brecha=True,
                      reingesta=True, duplicado=True, conflicto=True, firma=True)))
