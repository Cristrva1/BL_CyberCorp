"""Comprueba escenarios de auditoría sintéticos con la biblioteca estándar."""
import json
from datetime import datetime
from pathlib import Path

DIRECTORIO = Path(__file__).resolve().parent
ROLES_SENSIBLES = {"admin"}


def leer_jsonl(nombre):
    return [
        json.loads(linea)
        for linea in (DIRECTORIO / nombre).read_text(encoding="utf-8").splitlines()
        if linea.strip()
    ]


def fecha_utc(texto):
    fecha = datetime.fromisoformat(texto.replace("Z", "+00:00"))
    if fecha.utcoffset() is None:
        raise ValueError("Se requiere un sello de tiempo con zona")
    return fecha


def clave_ticket(registro, campo_id):
    return registro["env"], registro["tenant"], registro[campo_id]


def clasificar(evento, tickets):
    if (
        evento["source"] != "idp-fixture"
        or evento["action"] != "role_assignment"
        or evento["result"] != "success"
        or evento["role"] not in ROLES_SENSIBLES
    ):
        return "registro"

    if evento["verification"] == "no_ticket" and evento["ticket"] is None:
        return "alerta"

    if evento["verification"] != "lookup_ok":
        return "revision_manual"

    ticket = tickets.get(clave_ticket(evento, "ticket"))
    if ticket is None:
        return "revision_manual"

    hora = fecha_utc(evento["ts"])
    aprobado = (
        ticket["target"] == evento["target"]
        and ticket["role"] == evento["role"]
        and ticket["state"] == "approved"
        and fecha_utc(ticket["from"]) <= hora < fecha_utc(ticket["until"])
    )
    return "registro" if aprobado else "revision_manual"


def comprobar():
    tickets = {}
    for ticket in leer_jsonl("tickets.jsonl"):
        clave = clave_ticket(ticket, "id")
        if clave in tickets:
            raise SystemExit(f"Autorización ambigua: {clave}")
        tickets[clave] = ticket

    observados = {}
    eventos_por_id = {}
    duplicados = 0
    for evento in leer_jsonl("eventos.jsonl"):
        evento_id = evento["event_id"]
        anterior = eventos_por_id.get(evento_id)
        if anterior is not None:
            if anterior != evento:
                raise SystemExit(f"Duplicado con contenido diferente: {evento_id}")
            duplicados += 1
            continue
        eventos_por_id[evento_id] = evento
        observados[evento_id] = clasificar(evento, tickets)

    esperados = json.loads(
        (DIRECTORIO / "resultados-esperados.json").read_text(encoding="utf-8")
    )
    for evento_id in sorted(esperados.keys() | observados.keys()):
        print(f"{evento_id}: {observados.get(evento_id, 'faltante')}")
    if observados != esperados or duplicados != 1:
        raise SystemExit("La clasificación o la deduplicación difiere de lo esperado.")
    print(f"OK: {len(observados)} eventos únicos y {duplicados} duplicado exacto.")


if __name__ == "__main__":
    comprobar()
