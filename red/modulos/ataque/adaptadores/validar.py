"""Adaptador `ataque.validar`: prueba de concepto mínima y reversible en laboratorio.

Solo se ejecuta en modo `ataque_controlado` y con aprobación humana (lo exige
el guardián). Reejecuta la comprobación de la capacidad de origen y devuelve el
hallazgo como `confirmado` sin extraer ni conservar datos del objetivo.
"""
from __future__ import annotations

from cyber.base import hash_obj
from ....modelo import (
    EstadoHallazgo,
    Hallazgo,
    Modo,
    Resultado,
)
from ....nucleo.contratos import AccionBloqueada, ContextoEjecucion, Salida
from ._origen import reejecutar_origen, resolver_origen


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    if ctx.cfg.modo is not Modo.ATAQUE_CONTROLADO:
        raise AccionBloqueada("La validación de ataque exige modo ataque_controlado.")
    origen, adaptador, parametros = resolver_origen(ctx)
    if adaptador is None:
        return Salida(
            Resultado(
                estado="no_aplicable",
                resumen="La capacidad de origen no tiene adaptador validable en la práctica.",
                metricas={"origen": origen, "confirmado": False},
            ),
            {"origen": origen, "parametros_origen": parametros, "confirmado": False,
             "motivo": "origen_sin_adaptador"},
        )

    salida_origen = reejecutar_origen(ctx, origen, adaptador, parametros)
    resultado_origen = salida_origen.resultado
    datos = {
        "origen": origen,
        "parametros_origen": parametros,
        "estado_origen": resultado_origen.estado,
        "hallazgos_origen": len(resultado_origen.hallazgos),
        "confirmado": False,
        "unidad": "",
        "hallazgo_origen": "",
        "resumen_origen": resultado_origen.resumen[:512],
    }
    metricas = {"origen": origen, "estado_origen": resultado_origen.estado,
                "confirmado": False}

    if resultado_origen.estado == "hallazgo" and resultado_origen.hallazgos:
        base = resultado_origen.hallazgos[0]
        datos["confirmado"] = True
        datos["unidad"] = base.unidad
        datos["hallazgo_origen"] = base.id
        metricas["confirmado"] = True
        identificador = "hallazgo-" + hash_obj(
            ["ataque.validar", ctx.activo.id, origen, base.id, base.unidad]
        )[:12]
        hallazgo = Hallazgo(
            id=identificador,
            titulo=f"Hallazgo confirmado en validación controlada: {base.titulo}"[:180],
            severidad=base.severidad,
            estado=EstadoHallazgo.CONFIRMADO,
            activo=ctx.activo.id,
            unidad=base.unidad,
            hipotesis=base.hipotesis,
            observacion=(
                "Prueba de concepto mínima y reversible reprodujo el hallazgo candidato: "
                + base.observacion
            )[:512],
            confianza="alta",
            recomendacion=base.recomendacion,
            propietario=ctx.activo.propietario,
            metadatos={
                "origen": origen,
                "hallazgo_origen": base.id,
                "unidad_origen": base.unidad,
                "estado_origen": resultado_origen.estado,
                "validacion": "ataque_controlado",
            },
        )
        return Salida(
            Resultado(
                estado="hallazgo",
                resumen="Hallazgo confirmado con prueba de concepto mínima y reversible en laboratorio.",
                hallazgos=(hallazgo,),
                metricas=metricas,
            ),
            datos,
        )

    if resultado_origen.estado == "sin_hallazgo":
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="La prueba mínima no reprodujo el hallazgo candidato.",
                metricas=metricas,
            ),
            datos,
        )
    if resultado_origen.estado == "no_aplicable":
        return Salida(
            Resultado(
                estado="no_aplicable",
                resumen="La comprobación de origen no aplica en este activo.",
                metricas=metricas,
            ),
            datos | {"motivo": "origen_no_aplicable"},
        )
    return Salida(
        Resultado(
            estado="sin_datos",
            resumen="Validación sin conclusión: el origen no devolvió evidencia suficiente.",
            metricas=metricas,
        ),
        datos | {"motivo": "sin_datos_origen"},
    )
