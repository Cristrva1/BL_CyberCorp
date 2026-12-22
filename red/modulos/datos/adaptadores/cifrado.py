"""Adaptador `datos.cifrado`: verifica cifrado en reposo, tránsito y gestión de llaves."""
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
    cifrado = exportacion.get("cifrado")
    if (not isinstance(cifrado, dict)
            or not all(isinstance(cifrado.get(c), bool)
                       for c in ("reposo", "transito", "gestion_claves"))):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de datos no declara estado de cifrado revisable.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "cifrado_invalido"},
        )
    problemas: list[str] = []
    if not cifrado["reposo"]:
        problemas.append("cifrado en reposo ausente")
    if not cifrado["transito"]:
        problemas.append("cifrado en tránsito ausente")
    if not cifrado["gestion_claves"]:
        problemas.append("gestión de llaves ausente")
    datos = base | {
        "reposo": cifrado["reposo"],
        "transito": cifrado["transito"],
        "gestion_llaves": cifrado["gestion_claves"],
        "problemas": problemas,
    }
    metricas = {"problemas": len(problemas), "peticiones": 1}
    if not problemas:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="La configuración declara cifrado en reposo y tránsito con gestión de llaves.",
                metricas=metricas,
            ),
            datos,
        )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="datos.cifrado",
        clave=[ruta, problemas],
        titulo="Cifrado de datos incompleto",
        severidad=Severidad.MEDIA,
        unidad="DATA-01",
        hipotesis="Los datos pueden almacenarse o transmitirse sin cifrado o sin control de llaves.",
        observacion="Problemas de cifrado: " + "; ".join(problemas) + ".",
        recomendacion="Cifrar en reposo y tránsito y centralizar la gestión y rotación de llaves.",
        metadatos={"ruta": ruta, "problemas": problemas},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Problemas de cifrado: " + "; ".join(problemas) + ".",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
