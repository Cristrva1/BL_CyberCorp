"""Adaptador `vuln.severidad`: propone severidad desde CVSS, impacto y confianza."""
from __future__ import annotations

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica, salida_sin_datos

RUTA = "/lab/exportaciones/vuln"
CONFIANZA = {"alta", "media", "baja"}
SEVERIDADES = {"critica", "alta", "media", "baja", "informativa"}


def _propuesta(cvss: float) -> str:
    if cvss >= 9.0:
        return "critica"
    if cvss >= 7.0:
        return "alta"
    if cvss >= 4.0:
        return "media"
    if cvss > 0:
        return "baja"
    return "informativa"


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    hallazgos = exportacion.get("hallazgos")
    if (not isinstance(hallazgos, list) or not hallazgos
            or not all(isinstance(h, dict) and isinstance(h.get("id"), str)
                       and isinstance(h.get("confianza"), str) and h["confianza"] in CONFIANZA
                       and isinstance(h.get("severidad"), str) and h["severidad"] in SEVERIDADES
                       and isinstance(h.get("cvss"), (int, float))
                       and not isinstance(h.get("cvss"), bool)
                       and 0 <= h["cvss"] <= 10 for h in hallazgos)):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación no declara CVSS, severidad y confianza válidos para todos los hallazgos.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "hallazgos_invalidos"},
        )
    propuestas: list[dict[str, object]] = []
    discrepancias: list[str] = []
    for hallazgo in hallazgos:
        propuesta = _propuesta(float(hallazgo["cvss"]))
        propuestas.append({
            "id": hallazgo["id"][:64],
            "severidad_declarada": hallazgo["severidad"],
            "severidad_propuesta": propuesta,
            "cvss": hallazgo["cvss"],
            "confianza": hallazgo["confianza"],
        })
        if propuesta != hallazgo["severidad"]:
            discrepancias.append(
                f"{hallazgo['id'][:64]}: declarada {hallazgo['severidad']} frente a {propuesta}"
            )
    datos = base | {"propuestas": propuestas[:32], "discrepancias": discrepancias}
    metricas = {"hallazgos": len(hallazgos), "discrepancias": len(discrepancias), "peticiones": 1}
    if not discrepancias:
        return Salida(
            Resultado(
                estado="ok",
                resumen="Las severidades declaradas son coherentes con el CVSS y la confianza.",
                metricas=metricas,
            ),
            datos,
        )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="vuln.severidad",
        clave=[ruta, discrepancias],
        titulo="Severidad declarada inconsistente con el CVSS",
        severidad=Severidad.MEDIA,
        unidad="OBS-01",
        hipotesis="La priorización de hallazgos no refleja el impacto técnico ni la confianza declarada.",
        observacion="Discrepancias de severidad: " + "; ".join(discrepancias[:8]) + ".",
        recomendacion="Recalcular la severidad con CVSS, impacto y confianza y documentar excepciones de priorización.",
        metadatos={"ruta": ruta, "discrepancias": discrepancias[:32]},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Discrepancias de severidad: " + "; ".join(discrepancias[:8]) + ".",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
