"""Adaptador `agentes.revisar`: contrasta hallazgos con revisión independiente."""
from __future__ import annotations

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica, salida_sin_datos

RUTA = "/lab/exportaciones/agentes"
CONFIANZA = {"alta", "media", "baja"}


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    revision = exportacion.get("revision")
    hallazgos = revision.get("hallazgos") if isinstance(revision, dict) else None
    if (not isinstance(revision, dict) or not isinstance(hallazgos, list) or not hallazgos
            or not all(isinstance(h, dict) and isinstance(h.get("id"), str)
                       and isinstance(h.get("autor"), str)
                       and isinstance(h.get("revisor"), str)
                       and isinstance(h.get("coincide"), bool)
                       and h.get("confianza") in CONFIANZA for h in hallazgos)
            or not isinstance(revision.get("conflicto"), bool)
            or not isinstance(revision.get("independiente"), bool)):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de agentes no declara una revisión independiente revisable.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "revision_invalida"},
        )
    problemas: list[str] = []
    if not revision["independiente"]:
        problemas.append("revisión no independiente")
    if revision["conflicto"]:
        problemas.append("conflicto sin resolver")
    for hallazgo in hallazgos:
        if hallazgo["autor"].strip().casefold() == hallazgo["revisor"].strip().casefold():
            problemas.append(f"autoaprobación en {hallazgo['id'][:32]}")
        if not hallazgo["coincide"]:
            problemas.append(f"dictamen no coincide en {hallazgo['id'][:32]}")
        if hallazgo["confianza"] == "baja":
            problemas.append(f"confianza baja en {hallazgo['id'][:32]}")
    datos = base | {
        "hallazgos": len(hallazgos),
        "independiente": revision["independiente"],
        "conflicto": revision["conflicto"],
        "problemas": problemas[:32],
    }
    metricas = {"hallazgos": len(hallazgos), "problemas": len(problemas), "peticiones": 1}
    if not problemas:
        return Salida(
            Resultado(
                estado="ok",
                resumen="La revisión independiente coincide con los hallazgos y tiene confianza suficiente.",
                metricas=metricas,
            ),
            datos,
        )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="agentes.revisar",
        clave=[ruta, problemas],
        titulo="Revisión independiente ausente, autoaprobada o en conflicto",
        severidad=Severidad.MEDIA,
        unidad="AI-01",
        hipotesis="Un hallazgo se cierra sin revisión independiente o con desacuerdo no escalado.",
        observacion="Problemas de revisión: " + "; ".join(problemas[:8]) + ".",
        recomendacion="Asignar revisor independiente, escalar desacuerdos y abstenerse cuando la confianza sea baja.",
        metadatos={"ruta": ruta, "problemas": problemas[:32]},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Problemas de revisión: " + "; ".join(problemas[:8]) + ".",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
