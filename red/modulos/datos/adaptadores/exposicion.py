"""Adaptador `datos.exposicion`: revisa exposición con objetos sintéticos aprobados."""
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
    exposicion = exportacion.get("exposicion")
    if (not isinstance(exposicion, dict)
            or not isinstance(exposicion.get("acceso_cruzado"), bool)
            or not isinstance(exposicion.get("consulta_sin_limite"), bool)
            or not isinstance(exposicion.get("objetos_prueba"), list)):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de datos no declara pruebas de exposición revisables.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "exposicion_invalida"},
        )
    objetos = exposicion["objetos_prueba"]
    if not objetos or not all(isinstance(o, dict) and isinstance(o.get("id"), str)
                              and isinstance(o.get("propietario"), str)
                              and isinstance(o.get("publico"), bool)
                              and isinstance(o.get("cifrado"), bool) for o in objetos):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación no contiene objetos de prueba válidos.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "objetos_invalidos"},
        )
    problemas: list[str] = []
    for objeto in objetos:
        if objeto["publico"]:
            problemas.append("objeto público: " + objeto["id"][:32])
        if not objeto["cifrado"]:
            problemas.append("objeto sin cifrado: " + objeto["id"][:32])
    if exposicion["acceso_cruzado"]:
        problemas.append("acceso cruzado entre identidades")
    if exposicion["consulta_sin_limite"]:
        problemas.append("consulta sin límite de resultados")
    datos = base | {
        "objetos": len(objetos),
        "acceso_cruzado": exposicion["acceso_cruzado"],
        "consulta_sin_limite": exposicion["consulta_sin_limite"],
        "problemas": problemas,
    }
    metricas = {"objetos": len(objetos), "problemas": len(problemas), "peticiones": 1}
    if not problemas:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="Los objetos sintéticos no muestran exposición ni acceso cruzado.",
                metricas=metricas,
            ),
            datos,
        )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="datos.exposicion",
        clave=[ruta, problemas],
        titulo="Exposición o acceso indebido a datos de prueba",
        severidad=Severidad.ALTA,
        unidad="DATA-01",
        hipotesis="Los controles de acceso, cifrado o consulta no protegen los datos como exige la política.",
        observacion="Problemas de exposición de datos: " + "; ".join(problemas) + ".",
        recomendacion="Restringir acceso por propietario, cifrar objetos sensibles y limitar consultas y exportaciones.",
        metadatos={"ruta": ruta, "problemas": problemas},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Problemas de exposición de datos: " + "; ".join(problemas) + ".",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
