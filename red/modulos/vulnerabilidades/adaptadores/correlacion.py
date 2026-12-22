"""Adaptador `vuln.correlacion`: agrupa hallazgos equivalentes y detecta conflictos."""
from __future__ import annotations

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica, salida_sin_datos

RUTA = "/lab/exportaciones/vuln"


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    hallazgos = exportacion.get("hallazgos")
    if (not isinstance(hallazgos, list) or not hallazgos
            or not all(isinstance(h, dict) and isinstance(h.get("id"), str)
                       and isinstance(h.get("activo"), str)
                       and isinstance(h.get("unidad"), str)
                       and isinstance(h.get("titulo"), str)
                       and isinstance(h.get("severidad"), str)
                       and isinstance(h.get("origen"), str) for h in hallazgos)):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de vulnerabilidades no contiene hallazgos correlacionables.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "hallazgos_invalidos"},
        )
    grupos: dict[tuple[str, str, str], dict[str, object]] = {}
    for hallazgo in hallazgos:
        clave = (hallazgo["activo"], hallazgo["unidad"], hallazgo["titulo"].strip().casefold())
        grupo = grupos.get(clave)
        if grupo is None:
            grupos[clave] = {
                "activo": hallazgo["activo"][:64],
                "unidad": hallazgo["unidad"][:32],
                "titulo": hallazgo["titulo"][:180],
                "ids": [hallazgo["id"][:64]],
                "origenes": [hallazgo["origen"][:64]],
                "severidades": sorted({hallazgo["severidad"][:16]}),
            }
        else:
            grupo["ids"].append(hallazgo["id"][:64])  # type: ignore[union-attr]
            origenes = grupo["origenes"]
            if isinstance(origenes, list) and hallazgo["origen"][:64] not in origenes:
                origenes.append(hallazgo["origen"][:64])
            severidades = grupo["severidades"]
            if isinstance(severidades, list) and hallazgo["severidad"][:16] not in severidades:
                severidades.append(hallazgo["severidad"][:16])
                severidades.sort()
    conflictos = [
        f"{g['activo']}/{g['unidad']} con severidades {', '.join(g['severidades'])}"
        for g in grupos.values()
        if isinstance(g["severidades"], list) and len(g["severidades"]) > 1
    ]
    duplicados = len(hallazgos) - len(grupos)
    datos = base | {
        "hallazgos": len(hallazgos),
        "grupos": len(grupos),
        "duplicados": duplicados,
        "conflictos": conflictos,
    }
    metricas = {"hallazgos": len(hallazgos), "grupos": len(grupos),
                "duplicados": duplicados, "conflictos": len(conflictos),
                "peticiones": 1}
    if conflictos:
        hallazgo = hallazgo_practica(
            ctx,
            capacidad="vuln.correlacion",
            clave=[ruta, conflictos],
            titulo="Hallazgos duplicados con severidad contradictoria",
            severidad=Severidad.MEDIA,
            unidad="OBS-01",
            hipotesis="Dos fuentes describen el mismo hallazgo con severidades incompatibles sin criterio de cierre.",
            observacion="Conflictos de correlación: " + "; ".join(conflictos[:8]) + ".",
            recomendacion="Consolidar el hallazgo con trazabilidad de orígenes y una única severidad revisada.",
            metadatos={"ruta": ruta, "conflictos": conflictos[:32]},
        )
        return Salida(
            Resultado(
                estado="hallazgo",
                resumen="Conflictos de correlación: " + "; ".join(conflictos[:8]) + ".",
                hallazgos=(hallazgo,),
                metricas=metricas,
            ),
            datos,
        )
    if duplicados > 0:
        return Salida(
            Resultado(
                estado="ok",
                resumen=f"Hallazgos duplicados agrupados sin conflictos ({duplicados}).",
                metricas=metricas,
            ),
            datos,
        )
    return Salida(
        Resultado(
            estado="sin_hallazgo",
            resumen="No se detectaron hallazgos duplicados en la exportación.",
            metricas=metricas,
        ),
        datos,
    )
