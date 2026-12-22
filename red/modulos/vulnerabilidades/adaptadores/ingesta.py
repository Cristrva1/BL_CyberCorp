"""Adaptador `vuln.ingesta`: normaliza e ingiere hallazgos de forma idempotente."""
from __future__ import annotations

import re

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica, salida_sin_datos

RUTA = "/lab/exportaciones/vuln"
ID_HALLAZGO = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}")
SEVERIDADES = {"critica", "alta", "media", "baja", "informativa"}
ESTADOS = {"candidato", "validado", "confirmado", "falso_positivo",
           "aceptado", "remediado", "retest"}


def _valido(item: object) -> bool:
    return (isinstance(item, dict)
            and isinstance(item.get("id"), str) and bool(ID_HALLAZGO.fullmatch(item["id"]))
            and isinstance(item.get("activo"), str) and bool(item["activo"].strip())
            and isinstance(item.get("unidad"), str) and bool(item["unidad"].strip())
            and isinstance(item.get("titulo"), str) and bool(item["titulo"].strip())
            and isinstance(item.get("origen"), str) and bool(item["origen"].strip())
            and item.get("severidad") in SEVERIDADES
            and item.get("estado") in ESTADOS)


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    hallazgos = exportacion.get("hallazgos")
    if not isinstance(hallazgos, list) or not hallazgos:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de vulnerabilidades no contiene hallazgos para ingerir.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "hallazgos_invalidos"},
        )
    validos = [h for h in hallazgos if _valido(h)]
    invalidos = len(hallazgos) - len(validos)
    if not validos:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="Ningún hallazgo declarado cumple el contrato de ingesta.",
                metricas={"invalidos": invalidos, "peticiones": 1},
            ),
            base | {"error": "hallazgos_invalidos", "invalidos": invalidos},
        )
    agrupados: dict[str, dict[str, object]] = {}
    for hallazgo in validos:
        actual = agrupados.get(hallazgo["id"])
        if actual is None:
            agrupados[hallazgo["id"]] = {
                "id": hallazgo["id"],
                "activo": hallazgo["activo"][:64],
                "unidad": hallazgo["unidad"][:32],
                "titulo": hallazgo["titulo"][:180],
                "severidad": hallazgo["severidad"],
                "estado": hallazgo["estado"],
                "origenes": [hallazgo["origen"][:64]],
            }
        else:
            origenes = actual["origenes"]
            if isinstance(origenes, list) and hallazgo["origen"][:64] not in origenes:
                origenes.append(hallazgo["origen"][:64])
    datos = base | {
        "total": len(hallazgos),
        "unicos": len(agrupados),
        "duplicados": len(validos) - len(agrupados),
        "invalidos": invalidos,
        "hallazgos": list(agrupados.values())[:32],
    }
    metricas = {"total": len(hallazgos), "unicos": len(agrupados),
                "duplicados": len(validos) - len(agrupados),
                "invalidos": invalidos, "peticiones": 1}
    if invalidos:
        hallazgo = hallazgo_practica(
            ctx,
            capacidad="vuln.ingesta",
            clave=[ruta, invalidos],
            titulo="Ingesta con hallazgos que incumplen el contrato",
            severidad=Severidad.BAJA,
            unidad="OBS-01",
            hipotesis="Una fuente externa envía registros sin campos obligatorios o con valores no reconocidos.",
            observacion=f"Se descartaron {invalidos} registro(s) inválidos de {len(hallazgos)} recibidos.",
            recomendacion="Corregir la fuente en origen y validar el esquema antes de reingresar los hallazgos.",
            metadatos={"ruta": ruta, "invalidos": invalidos},
        )
        return Salida(
            Resultado(
                estado="hallazgo",
                resumen=f"Ingesta parcial: {invalidos} registro(s) inválidos descartados.",
                hallazgos=(hallazgo,),
                metricas=metricas,
            ),
            datos,
        )
    return Salida(
        Resultado(
            estado="ok",
            resumen="Hallazgos normalizados e ingeridos de forma idempotente.",
            metricas=metricas,
        ),
        datos,
    )
