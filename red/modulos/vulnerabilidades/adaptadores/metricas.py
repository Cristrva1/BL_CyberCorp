"""Adaptador `vuln.metricas`: calcula cobertura y tasa de falsos positivos con denominador."""
from __future__ import annotations

from ....modelo import Resultado
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, salida_sin_datos

RUTA = "/lab/exportaciones/vuln"


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    metricas = exportacion.get("metricas")
    periodo = metricas.get("periodo") if isinstance(metricas, dict) else None
    if (not isinstance(metricas, dict) or not isinstance(periodo, dict)
            or not isinstance(periodo.get("inicio"), str) or not periodo["inicio"].strip()
            or not isinstance(periodo.get("fin"), str) or not periodo["fin"].strip()
            or type(metricas.get("unidades_totales")) is not int
            or type(metricas.get("unidades_evaluadas")) is not int
            or type(metricas.get("hallazgos_totales")) is not int
            or type(metricas.get("falsos_positivos")) is not int
            or metricas["unidades_totales"] <= 0
            or metricas["hallazgos_totales"] <= 0
            or not 0 <= metricas["unidades_evaluadas"] <= metricas["unidades_totales"]
            or not 0 <= metricas["falsos_positivos"] <= metricas["hallazgos_totales"]):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación no declara métricas con periodo y denominadores válidos.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "metricas_invalidas"},
        )
    total_unidades = metricas["unidades_totales"]
    evaluadas = metricas["unidades_evaluadas"]
    total_hallazgos = metricas["hallazgos_totales"]
    falsos_positivos = metricas["falsos_positivos"]
    cobertura = round(100.0 * evaluadas / total_unidades, 1)
    tasa_fp = round(100.0 * falsos_positivos / total_hallazgos, 1)
    datos = base | {
        "periodo": {"inicio": periodo["inicio"][:32], "fin": periodo["fin"][:32]},
        "unidades_totales": total_unidades,
        "unidades_evaluadas": evaluadas,
        "unidades_pendientes": total_unidades - evaluadas,
        "cobertura_pct": cobertura,
        "hallazgos_totales": total_hallazgos,
        "falsos_positivos": falsos_positivos,
        "tasa_falsos_positivos_pct": tasa_fp,
    }
    return Salida(
        Resultado(
            estado="ok",
            resumen=(
                f"Cobertura {cobertura}% ({evaluadas}/{total_unidades}) y "
                f"tasa de falsos positivos {tasa_fp}% ({falsos_positivos}/{total_hallazgos})."
            ),
            metricas={
                "cobertura_pct": cobertura,
                "tasa_falsos_positivos_pct": tasa_fp,
                "unidades_totales": total_unidades,
                "hallazgos_totales": total_hallazgos,
                "peticiones": 1,
            },
        ),
        datos,
    )
