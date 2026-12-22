"""Adaptador `codigo.estatico`: SAST determinista sobre archivos sintéticos exportados."""
from __future__ import annotations

import re

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica, salida_sin_datos

RUTA = "/lab/exportaciones/codigo"
REGLAS = (
    ("ejecucion_dinamica", re.compile(r"\b(?:eval|exec)\s*\(")),
    ("comando_sistema", re.compile(r"\bos\.system\s*\(")),
    ("consulta_concatenada", re.compile(r"SELECT\b[^\n]*\+", re.IGNORECASE)),
)


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    archivos = exportacion.get("archivos")
    if (not isinstance(archivos, list) or not archivos
            or not all(isinstance(a, dict) and isinstance(a.get("ruta"), str)
                       and isinstance(a.get("contenido"), str) for a in archivos)):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de código no contiene archivos revisables.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "archivos_invalidos"},
        )
    coincide: list[dict[str, object]] = []
    for archivo in archivos:
        for numero, linea in enumerate(archivo["contenido"].splitlines(), start=1):
            for regla, patron in REGLAS:
                if patron.search(linea):
                    coincide.append({"ruta": archivo["ruta"][:128], "linea": numero, "regla": regla})
    datos = base | {"archivos_revisados": len(archivos), "coincidencias": coincide[:32]}
    metricas = {"archivos": len(archivos), "coincidencias": len(coincide), "peticiones": 1}
    if not coincide:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="El análisis estático no encontró patrones inseguros en los archivos revisados.",
                metricas=metricas,
            ),
            datos,
        )
    resumen = "Patrones inseguros detectados: " + ", ".join(
        f"{c['ruta']}:{c['linea']} ({c['regla']})" for c in coincide[:8]
    ) + "."
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="codigo.estatico",
        clave=[ruta, coincide],
        titulo="Código con patrones inseguros detectados por análisis estático",
        severidad=Severidad.ALTA,
        unidad="CI-01",
        hipotesis="El código revisado evalúa entrada no confiable o ejecuta comandos sin validación.",
        observacion=resumen,
        recomendacion="Sustituir ejecución dinámica por APIs seguras, parametrizar consultas y validar entradas.",
        metadatos={"ruta": ruta, "coincidencias": coincide[:32]},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen=resumen[:512],
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
