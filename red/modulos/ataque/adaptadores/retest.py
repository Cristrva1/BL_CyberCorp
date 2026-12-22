"""Adaptador `ataque.retest`: repite la comprobación y distingue remediado/persistente."""
from __future__ import annotations

from cyber.base import hash_obj
from ....modelo import EstadoHallazgo, Hallazgo, Resultado
from ....nucleo.contratos import ContextoEjecucion, Salida
from ._origen import reejecutar_origen, resolver_origen


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    origen, adaptador, parametros = resolver_origen(ctx)
    if adaptador is None:
        return Salida(
            Resultado(
                estado="no_aplicable",
                resumen="La capacidad de origen no tiene adaptador para retest en la práctica.",
                metricas={"origen": origen, "retest": "no_concluyente"},
            ),
            {"origen": origen, "parametros_origen": parametros,
             "retest": "no_concluyente", "motivo": "origen_sin_adaptador"},
        )

    salida_origen = reejecutar_origen(ctx, origen, adaptador, parametros)
    resultado_origen = salida_origen.resultado
    datos = {
        "origen": origen,
        "parametros_origen": parametros,
        "estado_origen": resultado_origen.estado,
        "hallazgos_origen": len(resultado_origen.hallazgos),
        "retest": "no_concluyente",
        "persistente": False,
        "remediado": False,
        "unidad": "",
        "hallazgo_origen": "",
        "resumen_origen": resultado_origen.resumen[:512],
    }
    metricas = {"origen": origen, "estado_origen": resultado_origen.estado,
                "persistente": False, "remediado": False}

    if resultado_origen.estado == "hallazgo" and resultado_origen.hallazgos:
        base = resultado_origen.hallazgos[0]
        datos["retest"] = "persistente"
        datos["persistente"] = True
        datos["unidad"] = base.unidad
        datos["hallazgo_origen"] = base.id
        metricas["persistente"] = True
        identificador = "hallazgo-" + hash_obj(
            ["ataque.retest", ctx.activo.id, origen, base.id, base.unidad]
        )[:12]
        hallazgo = Hallazgo(
            id=identificador,
            titulo=f"Hallazgo persistente tras retest: {base.titulo}"[:180],
            severidad=base.severidad,
            estado=EstadoHallazgo.RETEST,
            activo=ctx.activo.id,
            unidad=base.unidad,
            hipotesis=base.hipotesis,
            observacion=("El retest volvió a reproducir el hallazgo candidato: "
                         + base.observacion)[:512],
            confianza="alta",
            recomendacion=base.recomendacion,
            propietario=ctx.activo.propietario,
            metadatos={
                "origen": origen,
                "hallazgo_origen": base.id,
                "unidad_origen": base.unidad,
                "estado_origen": resultado_origen.estado,
                "retest": "persistente",
            },
        )
        return Salida(
            Resultado(
                estado="hallazgo",
                resumen="Retest persistente: el hallazgo se reproduce tras la corrección.",
                hallazgos=(hallazgo,),
                metricas=metricas,
            ),
            datos,
        )

    if resultado_origen.estado == "sin_hallazgo":
        datos["retest"] = "remediado"
        datos["remediado"] = True
        metricas["remediado"] = True
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="Retest remediado: el hallazgo no se reproduce tras la corrección.",
                metricas=metricas,
            ),
            datos,
        )
    if resultado_origen.estado == "no_aplicable":
        return Salida(
            Resultado(
                estado="no_aplicable",
                resumen="El retest no aplica en este activo.",
                metricas=metricas,
            ),
            datos | {"motivo": "origen_no_aplicable"},
        )
    return Salida(
        Resultado(
            estado="sin_datos",
            resumen="Retest sin conclusión: el origen no devolvió evidencia suficiente.",
            metricas=metricas,
        ),
        datos | {"motivo": "sin_datos_origen"},
    )
