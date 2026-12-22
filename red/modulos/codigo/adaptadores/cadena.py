"""Adaptador `codigo.cadena`: verifica procedencia, firmas, rama y despliegue."""
from __future__ import annotations

import re

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica, salida_sin_datos

RUTA = "/lab/exportaciones/codigo"
COMMIT = re.compile(r"[0-9a-f]{40}")
DIGEST = re.compile(r"sha256:[0-9a-f]{64}")


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    artefacto = exportacion.get("artefacto")
    cadena = exportacion.get("cadena")
    if (not isinstance(artefacto, dict)
            or not isinstance(artefacto.get("commit"), str)
            or not COMMIT.fullmatch(artefacto["commit"])
            or not isinstance(artefacto.get("digest"), str)
            or not DIGEST.fullmatch(artefacto["digest"])
            or not isinstance(artefacto.get("repositorio"), str)
            or not isinstance(cadena, dict)):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de código no identifica el artefacto exacto o la cadena de entrega.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "artefacto_invalido"},
        )
    revisiones = cadena.get("revisiones_requeridas")
    if type(revisiones) is not int or not 0 <= revisiones <= 100:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación no declara revisiones requeridas válidas.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "cadena_invalida"},
        )
    problemas: list[str] = []
    if cadena.get("firma_commits") is not True:
        problemas.append("firma de commits ausente")
    if cadena.get("proteccion_rama") is not True:
        problemas.append("protección de rama ausente")
    if revisiones < 1:
        problemas.append("sin revisiones obligatorias")
    if cadena.get("digest_fijado") is not True:
        problemas.append("digest no fijado")
    if cadena.get("aprobacion_despliegue") is not True:
        problemas.append("aprobación de despliegue ausente")
    if cadena.get("despliegue_directo") is True:
        problemas.append("despliegue directo habilitado")
    datos = base | {
        "repositorio": artefacto["repositorio"][:128],
        "commit": artefacto["commit"],
        "digest": artefacto["digest"],
        "problemas": problemas,
    }
    metricas = {"problemas": len(problemas), "peticiones": 1}
    if not problemas:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="La cadena de entrega declara firmas, revisión, digest y aprobación.",
                metricas=metricas,
            ),
            datos,
        )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="codigo.cadena",
        clave=[ruta, problemas],
        titulo="Cadena de suministro y despliegue sin controles suficientes",
        severidad=Severidad.MEDIA,
        unidad="CI-01",
        hipotesis="Un cambio puede llegar a despliegue sin revisión, firma o trazabilidad de procedencia.",
        observacion="Problemas de cadena de entrega: " + "; ".join(problemas) + ".",
        recomendacion="Firmar commits, proteger la rama, exigir revisiones, fijar digest y aprobar despliegues.",
        metadatos={"ruta": ruta, "problemas": problemas},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Problemas de cadena de entrega: " + "; ".join(problemas) + ".",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
