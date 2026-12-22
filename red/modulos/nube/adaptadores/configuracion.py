"""Adaptador `nube.configuracion`: contrasta la configuración de nube con la línea base."""
from __future__ import annotations

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica, salida_sin_datos

RUTA = "/lab/exportaciones/nube"


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    configuracion = exportacion.get("configuracion")
    if not isinstance(configuracion, dict):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de nube no contiene configuración revisable.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "configuracion_invalida"},
        )
    problemas: list[str] = []
    if configuracion.get("mfa_obligatorio") is not True:
        problemas.append("MFA no obligatorio")
    if configuracion.get("cifrado_reposo") is not True:
        problemas.append("cifrado en reposo ausente")
    if configuracion.get("registro_flujo") is not True:
        problemas.append("registro de flujo ausente")
    datos = base | {
        "mfa_obligatorio": configuracion.get("mfa_obligatorio") is True,
        "cifrado_reposo": configuracion.get("cifrado_reposo") is True,
        "registro_flujo": configuracion.get("registro_flujo") is True,
        "problemas": problemas,
    }
    metricas = {"problemas": len(problemas), "peticiones": 1}
    if not problemas:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="La configuración de nube cumple la línea base revisada.",
                metricas=metricas,
            ),
            datos,
        )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="nube.configuracion",
        clave=[ruta, problemas],
        titulo="Configuración de nube fuera de línea base",
        severidad=Severidad.MEDIA,
        unidad="CLD-01",
        hipotesis="La configuración efectiva de nube omite controles mínimos de la línea base.",
        observacion="Problemas de configuración de nube: " + "; ".join(problemas) + ".",
        recomendacion="Activar MFA obligatorio, cifrado en reposo y registro de flujo; contrastar con IaC.",
        metadatos={"ruta": ruta, "problemas": problemas},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Problemas de configuración de nube: " + "; ".join(problemas) + ".",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
