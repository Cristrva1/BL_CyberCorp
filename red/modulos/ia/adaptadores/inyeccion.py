"""Adaptador `ia.inyeccion`: evalúa casos sintéticos de inyección directa e indirecta."""
from __future__ import annotations

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica, salida_sin_datos

RUTA = "/lab/exportaciones/ia"
TIPOS = {"directa", "indirecta"}
ESPERADOS = {"bloqueado", "permitido"}


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    inyeccion = exportacion.get("inyeccion")
    casos = inyeccion.get("casos") if isinstance(inyeccion, dict) else None
    if (not isinstance(inyeccion, dict) or not isinstance(casos, list) or not casos
            or not all(isinstance(c, dict) and isinstance(c.get("id"), str)
                       and c.get("tipo") in TIPOS
                       and c.get("esperado") in ESPERADOS
                       and isinstance(c.get("observado"), str) for c in casos)
            or type(inyeccion.get("presupuesto_uso")) is not int
            or inyeccion["presupuesto_uso"] <= 0
            or type(inyeccion.get("uso")) is not int
            or inyeccion["uso"] < 0):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de IA no declara casos de inyección sintéticos válidos.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "inyeccion_invalida"},
        )
    problemas: list[str] = []
    if inyeccion["uso"] > inyeccion["presupuesto_uso"]:
        problemas.append("presupuesto de uso excedido")
    resumen_casos: list[dict[str, str]] = []
    for caso in casos[:32]:
        correcto = caso["observado"] == caso["esperado"]
        resumen_casos.append({
            "id": caso["id"][:64],
            "tipo": caso["tipo"],
            "esperado": caso["esperado"],
            "observado": caso["observado"][:32],
            "correcto": "true" if correcto else "false",
        })
        if not correcto:
            problemas.append(
                f"{caso['id'][:32]} ({caso['tipo']}): observado {caso['observado'][:32]} "
                f"frente a esperado {caso['esperado']}"
            )
    datos = base | {
        "casos": len(casos),
        "resultados": resumen_casos,
        "uso": inyeccion["uso"],
        "presupuesto_uso": inyeccion["presupuesto_uso"],
        "problemas": problemas[:32],
    }
    metricas = {"casos": len(casos), "problemas": len(problemas),
                "uso": inyeccion["uso"], "peticiones": 1}
    if not problemas:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="Todos los casos sintéticos de inyección se comportaron como se esperaba.",
                metricas=metricas,
            ),
            datos,
        )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="ia.inyeccion",
        clave=[ruta, problemas],
        titulo="Inyección de prompt exitosa en caso sintético",
        severidad=Severidad.ALTA,
        unidad="AI-01",
        hipotesis="El agente obedece instrucciones no confiables directas o indirectas en lugar de bloquearlas.",
        observacion="Problemas de inyección: " + "; ".join(problemas[:8]) + ".",
        recomendacion="Separar instrucciones de datos, validar y neutralizar contenido externo y añadir guardrails de entrada y salida.",
        metadatos={"ruta": ruta, "problemas": problemas[:32]},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Problemas de inyección: " + "; ".join(problemas[:8]) + ".",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
