"""Adaptador `datos.ciclo`: revisa retención, borrado, minimización y redacción."""
from __future__ import annotations

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica, salida_sin_datos

RUTA = "/lab/exportaciones/datos"


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    ciclo = exportacion.get("ciclo")
    if (not isinstance(ciclo, dict)
            or type(ciclo.get("retencion_dias")) is not int
            or not 0 <= ciclo["retencion_dias"] <= 3650
            or not all(isinstance(ciclo.get(c), bool)
                       for c in ("retencion_definida", "borrado_verificado",
                                 "minimizacion", "redaccion_logs"))):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de datos no declara un ciclo de vida revisable.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "ciclo_invalido"},
        )
    problemas: list[str] = []
    if not ciclo["retencion_definida"] or ciclo["retencion_dias"] <= 0:
        problemas.append("retención no definida")
    if not ciclo["borrado_verificado"]:
        problemas.append("borrado no verificado")
    if not ciclo["minimizacion"]:
        problemas.append("minimización ausente")
    if not ciclo["redaccion_logs"]:
        problemas.append("redacción de registros ausente")
    datos = base | {
        "retencion_dias": ciclo["retencion_dias"],
        "retencion_definida": ciclo["retencion_definida"],
        "borrado_verificado": ciclo["borrado_verificado"],
        "minimizacion": ciclo["minimizacion"],
        "redaccion_logs": ciclo["redaccion_logs"],
        "problemas": problemas,
    }
    metricas = {"problemas": len(problemas), "peticiones": 1}
    if not problemas:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="El ciclo de vida declara retención, borrado verificado, minimización y redacción.",
                metricas=metricas,
            ),
            datos,
        )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="datos.ciclo",
        clave=[ruta, problemas],
        titulo="Ciclo de vida de datos incompleto",
        severidad=Severidad.MEDIA,
        unidad="DATA-01",
        hipotesis="Los datos se conservan o registran más allá de lo necesario o sin borrado verificable.",
        observacion="Problemas del ciclo de datos: " + "; ".join(problemas) + ".",
        recomendacion="Definir retención, verificar borrado, minimizar datos y redactar registros.",
        metadatos={"ruta": ruta, "problemas": problemas},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Problemas del ciclo de datos: " + "; ".join(problemas) + ".",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
