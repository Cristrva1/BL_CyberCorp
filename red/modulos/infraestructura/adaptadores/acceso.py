"""Adaptador `infra.acceso`: revisa aislamiento y pruebas sintéticas de acceso."""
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
    acceso = exportacion.get("acceso")
    if not isinstance(acceso, dict):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación no contiene resultados de acceso revisables.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "acceso_invalido"},
        )
    pruebas = acceso.get("pruebas")
    if not isinstance(pruebas, list) or not all(isinstance(p, dict) for p in pruebas):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación no declara pruebas de aislamiento.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "pruebas_invalidas"},
        )
    permitidas = [
        str(p.get("nombre", ""))[:32]
        for p in pruebas if p.get("resultado") == "permitido"
    ]
    problemas: list[str] = []
    if acceso.get("aislamiento") is not True:
        problemas.append("aislamiento no verificado")
    if permitidas:
        problemas.append("accesos permitidos: " + ", ".join(permitidas))
    datos = base | {
        "aislamiento": acceso.get("aislamiento") is True,
        "pruebas": len(pruebas),
        "permitidas": permitidas,
        "problemas": problemas,
    }
    metricas = {"problemas": len(problemas), "peticiones": 1}
    if not problemas:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="El aislamiento se declaró verificado sin accesos permitidos.",
                metricas=metricas,
            ),
            datos,
        )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="infra.acceso",
        clave=[ruta, problemas],
        titulo="Aislamiento de red insuficiente",
        severidad=Severidad.ALTA,
        unidad="INF-04",
        hipotesis="Las pruebas sintéticas de acceso indican rutas permitidas entre segmentos que deberían aislarse.",
        observacion="Problemas de aislamiento: " + "; ".join(problemas) + ".",
        recomendacion="Revisar reglas de segmentación, políticas de firewall y pruebas de aislamiento entre entornos.",
        metadatos={"ruta": ruta, "problemas": problemas},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Problemas de aislamiento: " + "; ".join(problemas) + ".",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
