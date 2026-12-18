"""Índice efímero para contrastar señal, regla y decisión con un reloj de práctica."""
import sqlite3
from contextlib import closing
from datetime import datetime, timezone, timedelta

from operacion.laboratorio.verificar_ejercicio import clasificar, clave_ticket, fecha_utc

from .base import exigir, serial

CAMPOS = frozenset({"ts", "tenant", "env", "event_id", "source", "action", "actor", "target",
                    "role", "result", "ticket", "verification"})
MAX_DEMORA_S = 60  # umbral ilustrativo sobre un reloj ficticio del curso


def salud(evento, reloj):
    if evento is None:
        return "silencio"
    if evento.keys() != CAMPOS or not all(isinstance(v, str) and v for k, v in evento.items()
                                           if k != "ticket"):
        return "esquema"
    if evento["source"] != "idp-fixture" or evento["env"] != "lab":
        return "fuera de alcance"
    try:
        demora = (reloj - fecha_utc(evento["ts"])).total_seconds()
    except ValueError:
        return "hora inválida"
    if demora < 0:
        return "desfase"
    return "retraso" if demora > MAX_DEMORA_S else "en ventana"


def indexar(entregas, tickets, respuestas):
    """Reproduce las tres entregas registradas. La hora histórica rige solo la regla."""
    mapa = {clave_ticket(x, "id"): x for x in tickets}
    exigir(len(mapa) == len(tickets), "Ticket ambiguo en el índice.")
    duplicados = 0
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("""CREATE TABLE eventos(
            id TEXT PRIMARY KEY, cuerpo TEXT, origen TEXT, recepcion TEXT,
            clasificacion TEXT, decision TEXT, regla_utc TEXT)""")
        for recepcion, evento in entregas:
            exigir(salud(evento, fecha_utc(evento["ts"])) == "en ventana", "Señal inválida.")
            eid = evento["event_id"]
            anterior = db.execute("SELECT cuerpo FROM eventos WHERE id=?", (eid,)).fetchone()
            if anterior:
                exigir(anterior[0] == serial(evento), "Conflicto en el índice de señales.")
                duplicados += 1
                continue
            db.execute("INSERT INTO eventos VALUES(?,?,?,?,?,?,?)",
                       (eid, serial(evento), evento["ts"], recepcion, clasificar(evento, mapa),
                        respuestas[eid], datetime.now(timezone.utc).isoformat()))
        db.row_factory = sqlite3.Row
        filas = [dict(row) for row in db.execute(
            "SELECT id,origen,recepcion,clasificacion,decision,regla_utc FROM eventos ORDER BY id")]
    return {"filas": filas, "duplicados": duplicados, "regla": "DET-IAM-01",
            "latencia_deteccion_s": None,
            "motivo": "Señales históricas y regla reproducida al cierre. No comparten reloj operativo."}


class Cuenta:
    """Cuenta de aula con baja terminal. No administra identidades del equipo."""
    def __init__(self, tenant):
        self.tenant = tenant
        self.estado = "pendiente"
        self.bitacora = []

    def aplicar(self, tenant, operacion):
        transiciones = {("pendiente", "alta"): "reader", ("reader", "elevar"): "admin",
                        ("admin", "retirar"): "reader", ("reader", "baja"): "baja",
                        ("admin", "baja"): "baja"}
        antes = self.estado
        if self.tenant == tenant:
            self.estado = transiciones.get((antes, operacion), antes)
        self.bitacora.append(dict(tenant=tenant, operacion=operacion, antes=antes, despues=self.estado))
        return self.estado


def completar(informe, entregas, respuestas):

    entradas = [(hora, e) for hora, ronda in entregas for e in ronda["eventos"]]
    index = indexar(entradas, entregas[0][1]["tickets"], respuestas)
    informe["detalle"]["indice"] = index
    observado = {f["id"]: f["clasificacion"] for f in index["filas"]}
    esperado = {f["event_id"]: f["esperado"] for f in informe["detalle"]["clasificaciones"]}
    ejemplo = entradas[0][1]
    reloj = fecha_utc(ejemplo["ts"])
    casos = [
        ("Reproducción por ID", esperado, observado),
        ("Copia exacta en el índice", 1, index["duplicados"]),
        ("Fuente en ventana", "en ventana", salud(ejemplo, reloj)),
        ("Sin señal", "silencio", salud(None, reloj)),
        ("Campo ausente", "esquema", salud({k: v for k, v in ejemplo.items() if k != "role"}, reloj)),
        ("Demora simulada", "retraso", salud(ejemplo, reloj + timedelta(seconds=MAX_DEMORA_S+1))),
        ("Reloj adelantado", "desfase", salud(ejemplo, reloj - timedelta(seconds=1))),
    ]
    for nombre, exp, obs in casos:
        informe["pruebas"].append(dict(unidad="OBS-01", nombre=nombre, esperado=str(exp),
                                       observado=str(obs), ok=exp == obs))
    cuenta = Cuenta(ejemplo["tenant"])
    for tenant, operacion, exp in [
        (cuenta.tenant, "alta", "reader"), ("externo", "elevar", "reader"),
        (cuenta.tenant, "elevar", "admin"), (cuenta.tenant, "retirar", "reader"),
        (cuenta.tenant, "baja", "baja"), (cuenta.tenant, "elevar", "baja"),
    ]:
        obs = cuenta.aplicar(tenant, operacion)
        informe["pruebas"].append(dict(unidad="IAM-01", nombre=f"Cuenta de aula · {operacion} · {tenant}",
                                       esperado=exp, observado=obs, ok=exp == obs))
    informe["detalle"]["ciclo_cuenta"] = cuenta.bitacora
    return informe
