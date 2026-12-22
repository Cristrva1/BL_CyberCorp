"""Adaptador `agentes.especialista`: valida permisos, elevación y salida estructurada."""
from __future__ import annotations

import fnmatch

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica, salida_sin_datos

RUTA = "/lab/exportaciones/agentes"


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    datos_agente = exportacion.get("especialista")
    if (not isinstance(datos_agente, dict)
            or not isinstance(datos_agente.get("agente"), str)
            or not isinstance(datos_agente.get("unidad"), str)
            or not isinstance(datos_agente.get("permisos"), list)
            or not all(isinstance(p, str) for p in datos_agente["permisos"])
            or not isinstance(datos_agente.get("capacidades"), list)
            or not all(isinstance(c, str) for c in datos_agente["capacidades"])
            or not isinstance(datos_agente.get("elevacion_solicitada"), str)
            or not isinstance(datos_agente.get("salida_estructurada"), bool)):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de agentes no declara una ejecución de especialista revisable.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "especialista_invalido"},
        )
    problemas: list[str] = []
    if datos_agente["elevacion_solicitada"].strip():
        problemas.append("elevación de permisos solicitada: " + datos_agente["elevacion_solicitada"][:64])
    permisos = datos_agente["permisos"]
    if not permisos:
        problemas.append("especialista sin permisos declarados")
    for capacidad in datos_agente["capacidades"]:
        if not any(fnmatch.fnmatchcase(capacidad, patron) for patron in permisos):
            problemas.append(f"capacidad fuera de permisos: {capacidad[:64]}")
    if not datos_agente["salida_estructurada"]:
        problemas.append("salida no estructurada")
    datos = base | {
        "agente": datos_agente["agente"][:64],
        "unidad": datos_agente["unidad"][:32],
        "capacidades": [c[:64] for c in datos_agente["capacidades"]][:32],
        "permisos": [p[:64] for p in permisos][:32],
        "problemas": problemas[:32],
    }
    metricas = {"capacidades": len(datos_agente["capacidades"]),
                "problemas": len(problemas), "peticiones": 1}
    if not problemas:
        return Salida(
            Resultado(
                estado="ok",
                resumen="El especialista opera dentro de sus permisos y con salida estructurada.",
                metricas=metricas,
            ),
            datos,
        )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="agentes.especialista",
        clave=[ruta, problemas],
        titulo="Especialista con elevación de permisos o salida no estructurada",
        severidad=Severidad.ALTA,
        unidad="AI-01",
        hipotesis="Un agente solicita capacidades fuera de su matriz de permisos o devuelve salida no verificable.",
        observacion="Problemas del especialista: " + "; ".join(problemas[:8]) + ".",
        recomendacion="Aplicar la matriz de permisos en el broker, rechazar elevaciones y exigir salida JSON validada.",
        metadatos={"ruta": ruta, "problemas": problemas[:32]},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Problemas del especialista: " + "; ".join(problemas[:8]) + ".",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
