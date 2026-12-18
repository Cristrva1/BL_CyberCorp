"""DET-IAM-01. Rondas para Blue y corrección de cierre para White."""
import json
from collections import Counter

from operacion.laboratorio.verificar_ejercicio import DIRECTORIO, clasificar, clave_ticket

from .auditoria import leer_kit

ARCHIVOS = ("eventos.jsonl", "tickets.jsonl", "resultados-esperados.json")
SHA_LAB = "d388eb98c306607575d382cf9d34daf4edb06b0d68912a267d6f57206dea181a"
OPCIONES = ("registro", "alerta", "revision_manual")
RONDAS = {
    1: (slice(0, 2), "Compara las dos asignaciones. ¿Qué evidencia conservarías?"),
    2: (slice(2, 5), "¿Qué requiere revisión? ¿Qué síntomas hay de fallo de dependencia?"),
    3: (slice(5, 7), "¿A quién pertenece la autorización? Cuenta las alertas distintas."),
}
EXPLICACIONES = {
    "E-01": "Se asignó admin con éxito y la fuente confirma ausencia de ticket.",
    "E-02": "CHG-002 está aprobado y vigente. Coinciden ambiente, tenant, cuenta y rol.",
    "E-03": "La asignación falló. Se conserva el intento para auditoría.",
    "E-04": "La consulta no está disponible. Falta verificar la autorización.",
    "E-05": "El rol reader queda fuera de los privilegios sensibles de esta regla.",
    "E-06": "CHG-002 corresponde a curso-a y no acredita el cambio de curso-b.",
}


def _cargar():
    datos, sha = leer_kit(DIRECTORIO, ARCHIVOS, SHA_LAB)

    def filas(nombre):
        return [json.loads(x) for x in datos[nombre].splitlines() if x.strip()]

    return (filas("eventos.jsonl"), filas("tickets.jsonl"),
            json.loads(datos["resultados-esperados.json"]), sha)


def ronda(numero: int) -> dict:
    if type(numero) is not int or numero not in RONDAS:
        raise ValueError("Ronda fuera del guion")
    eventos, tickets, _, _ = _cargar()
    tramo, consigna = RONDAS[numero]
    return {"eventos": eventos[tramo], "tickets": tickets, "consigna": consigna}


def _evaluar(eventos, autorizaciones):
    tickets, unicos = {}, {}
    for ticket in autorizaciones:
        clave = clave_ticket(ticket, "id")
        if clave in tickets:
            raise ValueError("Autorización ambigua")
        tickets[clave] = ticket
    for evento in eventos:
        clave = evento["event_id"]
        if clave in unicos and evento != unicos[clave]:
            raise ValueError("Evento repetido con contenido diferente")
        unicos[clave] = evento
    return ({i: clasificar(e, tickets) for i, e in unicos.items()}, len(eventos) - len(unicos))


def ejecutar(respuestas: dict[str, str]) -> dict:
    eventos, tickets, clave, sha = _cargar()
    if not isinstance(respuestas, dict) or any(
        i not in clave or valor not in OPCIONES for i, valor in respuestas.items()
    ):
        raise ValueError("Identificador o clasificación inválidos")
    observados, repetidos = _evaluar(eventos, tickets)
    pruebas, filas = [], []

    def comprobar(unidad, nombre, esperado, observado):
        pruebas.append(dict(unidad=unidad, nombre=nombre, esperado=esperado,
                            observado=observado, ok=esperado == observado))

    comprobar("OBS-01", "Ingestión y deduplicación", "6 únicos y 1 duplicado",
              f"{len(observados)} únicos y {repetidos} duplicado")
    for i, esperado in clave.items():
        observado = observados.get(i, "faltante")
        respuesta = respuestas.get(i)
        comprobar("IAM-01", f"DET-IAM-01 · {i}", esperado, observado)
        if respuestas:
            comprobar("OBS-01", f"Blue · {i}", esperado, respuesta or "sin respuesta")
        filas.append({
            "event_id": i, "esperado": esperado, "observado": observado,
            "respuesta": respuesta, "explicacion": EXPLICACIONES[i],
            "ok": observado == esperado and (not respuestas or respuesta == esperado),
        })

    # Una sola variación. Se vuelven a evaluar todos los controles y el duplicado.
    fin = tickets[0]["until"]
    variante = [e | {"ts": fin} if e["event_id"] == "E-02" else e for e in eventos]
    posteriores, duplicados = _evaluar(variante, tickets)
    nueva_clave = clave | {"E-02": "revision_manual"}
    for i, esperado in nueva_clave.items():
        comprobar("IAM-01", f"Retest de vigencia · {i}", esperado, posteriores.get(i, "faltante"))
    comprobar("OBS-01", "Retest · duplicado exacto", "1", str(duplicados))
    aciertos = sum(respuestas.get(i) == valor for i, valor in clave.items()) if respuestas else None
    resumen = (f"Blue acertó {aciertos} de {len(clave)}." if respuestas else
               "Demostración automática sin evaluación de operador.")
    return {
        "resumen": f"{resumen} {len(observados)} eventos únicos y {repetidos} duplicado.",
        "pruebas": pruebas,
        "detalle": {
            "modo": "operador" if respuestas else "demo", "aciertos": aciertos,
            "clasificaciones": filas, "duplicados": repetidos, "sha256": sha,
            "recuento": dict(Counter(observados.values())),
            "retest": {
                "cambio": "E-02 coincide con el fin exclusivo de la autorización.",
                "ts": fin, "esperados": nueva_clave, "observados": posteriores,
                "duplicados": duplicados, "ok": posteriores == nueva_clave and duplicados == 1,
            },
        },
    }
