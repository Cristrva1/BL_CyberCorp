"""Adaptador `codigo.secretos`: detecta referencias sintéticas sin exponer su valor."""
from __future__ import annotations

import hashlib
import re

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica, salida_sin_datos

RUTA = "/lab/exportaciones/codigo"
PATRON = re.compile(
    r"(?i)\b(?:api[_-]?key|password|passwd|secret|token)\b\s*[:=]\s*[\"']([^\"']+)[\"']"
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
    referencias: list[dict[str, object]] = []
    for archivo in archivos:
        for numero, linea in enumerate(archivo["contenido"].splitlines(), start=1):
            for coincidencia in PATRON.finditer(linea):
                valor = coincidencia.group(1).encode("utf-8")
                referencias.append({
                    "ruta": archivo["ruta"][:128],
                    "linea": numero,
                    "huella": hashlib.sha256(valor).hexdigest()[:16],
                    "regla": "asignacion_de_credencial",
                })
    datos = base | {"archivos_revisados": len(archivos), "referencias": referencias[:32]}
    metricas = {"archivos": len(archivos), "referencias": len(referencias), "peticiones": 1}
    if not referencias:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="No se encontraron referencias de credenciales en los archivos revisados.",
                metricas=metricas,
            ),
            datos,
        )
    resumen = "Referencias de credenciales encontradas (valores redactados): " + ", ".join(
        f"{r['ruta']}:{r['linea']}" for r in referencias[:8]
    ) + "."
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="codigo.secretos",
        clave=[ruta, referencias],
        titulo="Credencial sintética en código fuente",
        severidad=Severidad.ALTA,
        unidad="CI-01",
        hipotesis="El repositorio contiene credenciales versionadas que podrían reutilizarse.",
        observacion=resumen,
        recomendacion="Retirar la credencial del repositorio e historial, rotarla y usar un gestor de secretos.",
        metadatos={"ruta": ruta, "referencias": referencias[:32]},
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
