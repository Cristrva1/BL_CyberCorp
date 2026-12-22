"""Adaptador `ia.auditoria`: verifica trazabilidad, guardrails y política de datos."""
from __future__ import annotations

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica, salida_sin_datos

RUTA = "/lab/exportaciones/ia"
CONTROLES = (
    ("habilitada", "auditoría no habilitada"),
    ("trazabilidad", "trazabilidad ausente"),
    ("guardrails", "guardrails ausentes"),
    ("politica_datos", "política de datos ausente"),
    ("registro_redactado", "registro sin redacción"),
)


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    auditoria = exportacion.get("auditoria")
    if (not isinstance(auditoria, dict)
            or not all(isinstance(auditoria.get(c), bool) for c, _ in CONTROLES)):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de IA no declara controles de auditoría revisables.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "auditoria_invalida"},
        )
    problemas = [descripcion for clave, descripcion in CONTROLES if auditoria[clave] is not True]
    datos = base | {
        clave: auditoria[clave] for clave, _ in CONTROLES
    } | {"problemas": problemas}
    metricas = {"problemas": len(problemas), "peticiones": 1}
    if not problemas:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="La auditoría de agentes declara trazabilidad, guardrails y redacción.",
                metricas=metricas,
            ),
            datos,
        )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="ia.auditoria",
        clave=[ruta, problemas],
        titulo="Auditoría de agentes insuficiente",
        severidad=Severidad.MEDIA,
        unidad="AI-01",
        hipotesis="Las interacciones de agentes no son trazables o no aplican guardrails y política de datos.",
        observacion="Problemas de auditoría de IA: " + "; ".join(problemas) + ".",
        recomendacion="Habilitar registro redactado por interacción, trazabilidad de herramientas y guardrails de entrada y salida.",
        metadatos={"ruta": ruta, "problemas": problemas},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Problemas de auditoría de IA: " + "; ".join(problemas) + ".",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
