"""Adaptador `identidad.ciclo`: contrasta altas, bajas y cuentas de servicio."""
from __future__ import annotations

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica, salida_sin_datos

RUTA = "/lab/exportaciones/identidad"
DIAS_INACTIVIDAD = 90


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    ciclo = exportacion.get("ciclo")
    servicio = exportacion.get("cuentas_servicio")
    if (not isinstance(ciclo, dict) or not isinstance(servicio, list)
            or not all(isinstance(ciclo.get(c), list)
                       and all(isinstance(x, str) for x in ciclo[c])
                       for c in ("bajas_pendientes", "altas_sin_aprobacion",
                                 "privilegiadas_sin_revision"))
            or not all(isinstance(s, dict) and isinstance(s.get("id"), str)
                       and type(s.get("ultimo_uso_dias")) is int
                       and s["ultimo_uso_dias"] >= 0
                       and isinstance(s.get("aprobado"), bool) for s in servicio)):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de identidad no declara ciclo de cuentas revisable.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "ciclo_invalido"},
        )
    problemas: list[str] = []
    if ciclo["bajas_pendientes"]:
        problemas.append("bajas pendientes: " + ", ".join(ciclo["bajas_pendientes"][:8]))
    if ciclo["altas_sin_aprobacion"]:
        problemas.append("altas sin aprobación: " + ", ".join(ciclo["altas_sin_aprobacion"][:8]))
    if ciclo["privilegiadas_sin_revision"]:
        problemas.append(
            "cuentas privilegiadas sin revisión: " + ", ".join(ciclo["privilegiadas_sin_revision"][:8])
        )
    for cuenta in servicio:
        if not cuenta["aprobado"] and cuenta["ultimo_uso_dias"] > DIAS_INACTIVIDAD:
            problemas.append(
                f"cuenta de servicio inactiva sin aprobación: {cuenta['id'][:32]}"
            )
    datos = base | {
        "bajas_pendientes": len(ciclo["bajas_pendientes"]),
        "altas_sin_aprobacion": len(ciclo["altas_sin_aprobacion"]),
        "privilegiadas_sin_revision": len(ciclo["privilegiadas_sin_revision"]),
        "cuentas_servicio": len(servicio),
        "problemas": problemas,
    }
    metricas = {"problemas": len(problemas), "peticiones": 1}
    if not problemas:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="El ciclo de cuentas no muestra bajas, altas ni privilegios pendientes.",
                metricas=metricas,
            ),
            datos,
        )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="identidad.ciclo",
        clave=[ruta, problemas],
        titulo="Ciclo de vida de cuentas incompleto",
        severidad=Severidad.ALTA,
        unidad="IAM-01",
        hipotesis="Existen cuentas activas o privilegiadas sin aprobación, revisión o baja efectiva.",
        observacion="Problemas de ciclo de cuentas: " + "; ".join(problemas) + ".",
        recomendacion="Ejecutar altas y bajas aprobadas, revisar privilegios y retirar cuentas de servicio inactivas.",
        metadatos={"ruta": ruta, "problemas": problemas},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Problemas de ciclo de cuentas: " + "; ".join(problemas) + ".",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
