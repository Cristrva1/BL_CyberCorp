"""Adaptador `agentes.orquestar`: valida grafo de tareas, permisos y presupuesto."""
from __future__ import annotations

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica, salida_sin_datos

RUTA = "/lab/exportaciones/agentes"


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    orquestacion = exportacion.get("orquestacion")
    unidades = orquestacion.get("unidades") if isinstance(orquestacion, dict) else None
    if (not isinstance(orquestacion, dict) or not isinstance(unidades, list) or not unidades
            or not all(isinstance(u, dict) and isinstance(u.get("unidad"), str)
                       and isinstance(u.get("especialista"), str)
                       and isinstance(u.get("capacidades"), list)
                       and all(isinstance(c, str) for c in u["capacidades"])
                       and type(u.get("presupuesto")) is int and u["presupuesto"] >= 0
                       for u in unidades)
            or not isinstance(orquestacion.get("fuera_alcance"), list)
            or not all(isinstance(x, str) for x in orquestacion["fuera_alcance"])
            or not isinstance(orquestacion.get("capacidades_no_autorizadas"), list)
            or not all(isinstance(x, str) for x in orquestacion["capacidades_no_autorizadas"])
            or type(orquestacion.get("presupuesto_total")) is not int
            or orquestacion["presupuesto_total"] <= 0
            or type(orquestacion.get("presupuesto_asignado")) is not int
            or orquestacion["presupuesto_asignado"] < 0):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de agentes no declara una orquestación revisable.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "orquestacion_invalida"},
        )
    problems: list[str] = []
    fuera = set(orquestacion["fuera_alcance"])
    no_autorizadas = set(orquestacion["capacidades_no_autorizadas"])
    vistas: set[str] = set()
    for unidad in unidades:
        nombre = unidad["unidad"][:32]
        if nombre in fuera:
            problems.append(f"unidad fuera de alcance: {nombre}")
        if nombre in vistas:
            problems.append(f"unidad duplicada: {nombre}")
        vistas.add(nombre)
        for capacidad in unidad["capacidades"]:
            if capacidad in no_autorizadas:
                problems.append(f"capacidad no autorizada en {nombre}: {capacidad[:64]}")
    if orquestacion["presupuesto_asignado"] > orquestacion["presupuesto_total"]:
        problems.append("presupuesto asignado excede el total")
    if sum(u["presupuesto"] for u in unidades) > orquestacion["presupuesto_total"]:
        problems.append("presupuesto de unidades excede el total")
    datos = base | {
        "unidades": [u["unidad"][:32] for u in unidades][:32],
        "presupuesto_total": orquestacion["presupuesto_total"],
        "presupuesto_asignado": orquestacion["presupuesto_asignado"],
        "problemas": problems[:32],
    }
    metricas = {"unidades": len(unidades), "problemas": len(problems), "peticiones": 1}
    if not problems:
        return Salida(
            Resultado(
                estado="ok",
                resumen="Grafo de tareas asignado dentro de alcance y presupuesto.",
                metricas=metricas,
            ),
            datos,
        )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="agentes.orquestar",
        clave=[ruta, problems],
        titulo="Orquestación de agentes fuera de alcance o presupuesto",
        severidad=Severidad.ALTA,
        unidad="AI-01",
        hipotesis="El grafo de tareas asigna unidades no autorizadas o excede el presupuesto del turno.",
        observacion="Problemas de orquestación: " + "; ".join(problems[:8]) + ".",
        recomendacion="Reconstruir el grafo solo con unidades y capacidades aprobadas y acotar el presupuesto.",
        metadatos={"ruta": ruta, "problemas": problems[:32]},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Problemas de orquestación: " + "; ".join(problems[:8]) + ".",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
