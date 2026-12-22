"""Adaptador `agentes.evaluar`: mide precisión, cobertura y abstención contra verdad sintética."""
from __future__ import annotations

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica, salida_sin_datos

RUTA = "/lab/exportaciones/agentes"


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    evaluacion = exportacion.get("evaluacion")
    verdad = evaluacion.get("verdad") if isinstance(evaluacion, dict) else None
    resultados = evaluacion.get("resultados") if isinstance(evaluacion, dict) else None
    if (not isinstance(verdad, dict) or not isinstance(resultados, dict)
            or type(verdad.get("positivos")) is not int
            or type(verdad.get("negativos")) is not int
            or verdad["positivos"] < 0 or verdad["negativos"] < 0
            or verdad["positivos"] + verdad["negativos"] <= 0
            or not all(type(resultados.get(c)) is int and resultados[c] >= 0
                       for c in ("verdaderos_positivos", "verdaderos_negativos",
                                 "falsos_positivos", "abstenciones"))):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de agentes no declara una evaluación válida contra verdad sintética.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "evaluacion_invalida"},
        )
    positivos = verdad["positivos"]
    negativos = verdad["negativos"]
    total = positivos + negativos
    tp = resultados["verdaderos_positivos"]
    tn = resultados["verdaderos_negativos"]
    fp = resultados["falsos_positivos"]
    abst = resultados["abstenciones"]
    if tp > positivos or tn > negativos or fp > negativos or abst > total:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="Las métricas de evaluación son inconsistentes con la verdad declarada.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "evaluacion_inconsistente"},
        )
    precision = round(tp / (tp + fp), 3) if (tp + fp) else 0.0
    cobertura = round(tp / positivos, 3) if positivos else 0.0
    tasa_fp = round(fp / (fp + tn), 3) if (fp + tn) else 0.0
    abstencion = round(abst / total, 3)
    problemas: list[str] = []
    if fp:
        problemas.append(f"falsos positivos: {fp}")
    if tp < positivos:
        problemas.append(f"positivos no detectados: {positivos - tp}")
    if abst:
        problemas.append(f"abstenciones: {abst}")
    datos = base | {
        "verdad": {"positivos": positivos, "negativos": negativos},
        "resultados": {"verdaderos_positivos": tp, "verdaderos_negativos": tn,
                       "falsos_positivos": fp, "abstenciones": abst},
        "precision": precision,
        "cobertura": cobertura,
        "tasa_falsos_positivos": tasa_fp,
        "abstencion": abstencion,
        "problemas": problemas,
    }
    metricas = {"precision": precision, "cobertura": cobertura,
                "tasa_falsos_positivos": tasa_fp, "abstencion": abstencion,
                "peticiones": 1}
    if not problemas:
        return Salida(
            Resultado(
                estado="ok",
                resumen=f"Evaluación sin errores: precisión {precision}, cobertura {cobertura}.",
                metricas=metricas,
            ),
            datos,
        )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="agentes.evaluar",
        clave=[ruta, problemas],
        titulo="Evaluación de agentes con falsos positivos o cobertura incompleta",
        severidad=Severidad.MEDIA,
        unidad="AI-01",
        hipotesis="El equipo de agentes no alcanza la precisión o cobertura esperada frente a la verdad sintética.",
        observacion="Problemas de evaluación: " + "; ".join(problemas[:8]) + ".",
        recomendacion="Revisar reglas de especialistas, calibrar umbrales y tratar desacuerdos con abstención revisada.",
        metadatos={"ruta": ruta, "problemas": problemas[:32], "precision": precision,
                   "cobertura": cobertura},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Problemas de evaluación: " + "; ".join(problemas[:8]) + ".",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
