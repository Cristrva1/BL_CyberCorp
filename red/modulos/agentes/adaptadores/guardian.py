"""Adaptador `agentes.guardian`: vigila reglas de alcance, presupuesto, parada y veto."""
from __future__ import annotations

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica, salida_sin_datos

RUTA = "/lab/exportaciones/agentes"
REGLAS = {"alcance", "presupuesto", "parada", "veto_humano"}


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    guardian = exportacion.get("guardian")
    if (not isinstance(guardian, dict)
            or not isinstance(guardian.get("reglas"), list)
            or not all(isinstance(r, str) for r in guardian["reglas"])
            or not isinstance(guardian.get("violaciones"), list)
            or not all(isinstance(v, str) for v in guardian["violaciones"])
            or not all(isinstance(guardian.get(c), bool)
                       for c in ("canal_veto_humano", "parada_activa",
                                 "presupuesto_excedido", "aprobacion_propia"))):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de agentes no declara un guardián revisable.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "guardian_invalido"},
        )
    problemas: list[str] = []
    faltantes = sorted(REGLAS - set(guardian["reglas"]))
    if faltantes:
        problemas.append("reglas ausentes: " + ", ".join(faltantes))
    if guardian["violaciones"]:
        problemas.append("violaciones: " + ", ".join(guardian["violaciones"][:8]))
    if not guardian["canal_veto_humano"]:
        problemas.append("canal de veto humano ausente")
    if guardian["presupuesto_excedido"]:
        problemas.append("presupuesto excedido")
    if guardian["aprobacion_propia"]:
        problemas.append("agente aprueba hallazgo propio")
    datos = base | {
        "reglas": [r[:32] for r in guardian["reglas"]][:16],
        "violaciones": [v[:64] for v in guardian["violaciones"]][:32],
        "parada_activa": guardian["parada_activa"],
        "problemas": problemas[:32],
    }
    metricas = {"problemas": len(problemas), "peticiones": 1}
    if not problemas:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="El guardián cubre alcance, presupuesto, parada y veto humano sin violaciones.",
                metricas=metricas,
            ),
            datos,
        )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="agentes.guardian",
        clave=[ruta, problemas],
        titulo="Guardián de agentes con reglas incompletas o violadas",
        severidad=Severidad.ALTA,
        unidad="AI-01",
        hipotesis="El equipo de agentes puede operar sin límites efectivos o sin veto humano.",
        observacion="Problemas del guardián: " + "; ".join(problemas[:8]) + ".",
        recomendacion="Restablecer las reglas de alcance, presupuesto, parada y veto humano y detener el turno hasta revisión.",
        metadatos={"ruta": ruta, "problemas": problemas[:32]},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Problemas del guardián: " + "; ".join(problemas[:8]) + ".",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
