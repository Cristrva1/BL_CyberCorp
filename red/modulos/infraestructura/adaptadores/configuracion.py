"""Adaptador `infra.configuracion`: revisa firewall, segmentación y reglas abiertas."""
from __future__ import annotations

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica

RUTA = "/lab/exportaciones/infra"


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    if exportacion is None:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="No se pudo leer la exportación sintética de infraestructura.",
                metricas={"peticiones": 1},
            ),
            base,
        )
    configuracion = exportacion.get("configuracion")
    if not isinstance(configuracion, dict):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación no contiene configuración de red revisable.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "configuracion_invalida"},
        )
    problemas: list[str] = []
    if configuracion.get("firewall_por_defecto") != "denegar":
        problemas.append("firewall sin denegación por defecto")
    if configuracion.get("segmentacion") is not True:
        problemas.append("segmentación de red ausente")
    reglas = configuracion.get("reglas_abiertas")
    if not isinstance(reglas, list):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación no declara reglas abiertas revisables.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "reglas_invalidas"},
        )
    if reglas:
        problemas.append(f"{len(reglas)} regla(s) abierta(s)")
    datos = base | {
        "firewall_por_defecto": str(configuracion.get("firewall_por_defecto", ""))[:32],
        "segmentacion": configuracion.get("segmentacion") is True,
        "reglas_abiertas": len(reglas),
        "problemas": problemas,
    }
    metricas = {"problemas": len(problemas), "peticiones": 1}
    if not problemas:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="La configuración de red declara denegación por defecto y segmentación.",
                metricas=metricas,
            ),
            datos,
        )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="infra.configuracion",
        clave=[ruta, problemas],
        titulo="Configuración de red permisiva",
        severidad=Severidad.MEDIA,
        unidad="INF-03",
        hipotesis="La configuración exportada no aplica denegación por defecto ni segmentación.",
        observacion="Problemas de configuración de red: " + "; ".join(problemas) + ".",
        recomendacion="Aplicar denegación por defecto, segmentar redes y retirar reglas abiertas innecesarias.",
        metadatos={"ruta": ruta, "problemas": problemas},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Problemas de configuración de red: " + "; ".join(problemas) + ".",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
