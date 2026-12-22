"""Adaptador `datos.mapa`: elabora mapa de clasificación y flujos autorizados."""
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
    mapa = exportacion.get("mapa")
    if not isinstance(mapa, dict):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de datos no contiene un mapa revisable.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "mapa_invalido"},
        )
    clasificaciones = mapa.get("clasificaciones")
    flujos = mapa.get("flujos")
    if (not isinstance(clasificaciones, list) or not clasificaciones
            or not all(isinstance(c, str) and c.strip() for c in clasificaciones)
            or not isinstance(flujos, list) or not flujos
            or not all(isinstance(f, dict) for f in flujos)):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="El mapa de datos no declara clasificaciones y flujos válidos.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "flujos_invalidos"},
        )
    problemas: list[str] = []
    flujos_resumen: list[dict[str, str]] = []
    for indice, flujo in enumerate(flujos):
        campos = {c: flujo.get(c) for c in ("origen", "destino", "clasificacion", "propietario")}
        if not all(isinstance(v, str) and v.strip() for v in campos.values()):
            problemas.append(f"flujo {indice} sin origen, destino, clasificación o propietario")
            continue
        if campos["clasificacion"] not in clasificaciones:
            problemas.append(f"flujo {indice} con clasificación no declarada")
        flujos_resumen.append({k: v[:64] for k, v in campos.items()})
    datos = base | {
        "clasificaciones": [c[:32] for c in clasificaciones][:16],
        "flujos": flujos_resumen[:32],
        "problemas": problemas,
    }
    metricas = {"flujos": len(flujos), "problemas": len(problemas), "peticiones": 1}
    if not problemas:
        return Salida(
            Resultado(
                estado="ok",
                resumen="Mapa de datos normalizado con clasificaciones y propietarios declarados.",
                metricas=metricas,
            ),
            datos,
        )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="datos.mapa",
        clave=[ruta, problemas],
        titulo="Mapa de datos incompleto o sin clasificación válida",
        severidad=Severidad.MEDIA,
        unidad="DATA-01",
        hipotesis="Existen flujos de datos sin propietario o clasificación que permitan priorizar controles.",
        observacion="Problemas del mapa de datos: " + "; ".join(problemas) + ".",
        recomendacion="Asignar propietario y clasificación a cada flujo y alinear el catálogo con la política de datos.",
        metadatos={"ruta": ruta, "problemas": problemas},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Problemas del mapa de datos: " + "; ".join(problemas) + ".",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
