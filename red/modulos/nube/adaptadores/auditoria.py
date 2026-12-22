"""Adaptador `nube.auditoria`: verifica registro de auditoría, retención y alertas."""
from __future__ import annotations

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica, salida_sin_datos

RUTA = "/lab/exportaciones/nube"
RETENCION_MINIMA = 30


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    auditoria = exportacion.get("auditoria")
    if not isinstance(auditoria, dict):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de nube no declara configuración de auditoría.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "auditoria_invalida"},
        )
    retencion = auditoria.get("retencion_dias")
    if type(retencion) is not int or not 0 <= retencion <= 3650:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La retención de auditoría declarada no es válida.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "retencion_invalida"},
        )
    problemas: list[str] = []
    if auditoria.get("habilitada") is not True:
        problemas.append("auditoría no habilitada")
    if retencion < RETENCION_MINIMA:
        problemas.append(f"retención menor a {RETENCION_MINIMA} días")
    if auditoria.get("alertas") is not True:
        problemas.append("alertas ausentes")
    datos = base | {
        "habilitada": auditoria.get("habilitada") is True,
        "retencion_dias": retencion,
        "alertas": auditoria.get("alertas") is True,
        "problemas": problemas,
    }
    metricas = {"problemas": len(problemas), "peticiones": 1}
    if not problemas:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="La auditoría de nube declara registro, retención y alertas.",
                metricas=metricas,
            ),
            datos,
        )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="nube.auditoria",
        clave=[ruta, problemas],
        titulo="Auditoría de nube incompleta",
        severidad=Severidad.MEDIA,
        unidad="OBS-01",
        hipotesis="La plataforma de nube no conserva o alerta sobre eventos críticos.",
        observacion="Problemas de auditoría de nube: " + "; ".join(problemas) + ".",
        recomendacion="Habilitar registro de auditoría, retener al menos 30 días y activar alertas de eventos críticos.",
        metadatos={"ruta": ruta, "problemas": problemas},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Problemas de auditoría de nube: " + "; ".join(problemas) + ".",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
