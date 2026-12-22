"""Adaptador `vuln.seguimiento`: valida estados, responsables, excepciones y retest."""
from __future__ import annotations

from datetime import date, datetime, timezone

from ....alcance import instante
from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import ahora_utc, consultar_exportacion, hallazgo_practica, salida_sin_datos

RUTA = "/lab/exportaciones/vuln"
ESTADOS = {"candidato", "validado", "confirmado", "falso_positivo",
           "aceptado", "remediado", "retest"}


def _vence_vigente(valor: object, momento: datetime) -> bool:
    if not isinstance(valor, str) or not valor.strip():
        return False
    try:
        if "T" in valor or " " in valor:
            return instante(valor) >= momento
        return date.fromisoformat(valor) >= momento.astimezone(timezone.utc).date()
    except ValueError:
        return False


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    seguimiento = exportacion.get("seguimiento")
    if (not isinstance(seguimiento, dict)
            or not isinstance(seguimiento.get("transiciones"), list)
            or not isinstance(seguimiento.get("excepciones"), list)
            or not all(isinstance(t, dict) and isinstance(t.get("id"), str)
                       and isinstance(t.get("de"), str) and t["de"] in ESTADOS
                       and isinstance(t.get("a"), str) and t["a"] in ESTADOS
                       and isinstance(t.get("responsable"), str)
                       and isinstance(t.get("retest"), bool)
                       for t in seguimiento["transiciones"])
            or not all(isinstance(e, dict) and isinstance(e.get("id"), str)
                       and isinstance(e.get("responsable"), str)
                       and isinstance(e.get("vence"), str)
                       for e in seguimiento["excepciones"])):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación no declara seguimiento de hallazgos válido.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "seguimiento_invalido"},
        )
    excepciones = {e["id"]: e for e in seguimiento["excepciones"]}
    momento = ahora_utc(ctx)
    problemas: list[str] = []
    for excepcion in seguimiento["excepciones"]:
        if not excepcion["responsable"].strip():
            problemas.append(f"excepción sin responsable: {excepcion['id'][:64]}")
        if not _vence_vigente(excepcion["vence"], momento):
            problemas.append(f"excepción sin vencimiento vigente: {excepcion['id'][:64]}")
    for transicion in seguimiento["transiciones"]:
        identificador = transicion["id"][:64]
        if transicion["a"] == "remediado" and not transicion["retest"]:
            problemas.append(f"cierre sin retest: {identificador}")
        if transicion["a"] == "aceptado":
            excepcion = excepciones.get(transicion["id"])
            if excepcion is None:
                problemas.append(f"aceptación sin excepción: {identificador}")
            elif not excepcion["responsable"].strip() or not _vence_vigente(excepcion["vence"], momento):
                problemas.append(f"aceptación con excepción incompleta: {identificador}")
    datos = base | {
        "transiciones": len(seguimiento["transiciones"]),
        "excepciones": len(seguimiento["excepciones"]),
        "problemas": problemas,
    }
    metricas = {"transiciones": len(seguimiento["transiciones"]),
                "problemas": len(problemas), "peticiones": 1}
    if not problemas:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="Las transiciones y excepciones cumplen retest, responsable y vencimiento.",
                metricas=metricas,
            ),
            datos,
        )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="vuln.seguimiento",
        clave=[ruta, problemas],
        titulo="Seguimiento de hallazgos con cierres o excepciones inválidas",
        severidad=Severidad.MEDIA,
        unidad="OBS-01",
        hipotesis="Se cierran hallazgos sin retest o se acepta riesgo sin responsable y vencimiento.",
        observacion="Problemas de seguimiento: " + "; ".join(problemas[:8]) + ".",
        recomendacion="Exigir retest para cerrar y responsable con vencimiento para aceptar excepciones.",
        metadatos={"ruta": ruta, "problemas": problemas[:32]},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Problemas de seguimiento: " + "; ".join(problemas[:8]) + ".",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
