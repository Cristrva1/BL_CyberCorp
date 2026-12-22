"""Adaptador `ia.permisos`: revisa permisos, límites y aislamiento de herramientas y MCP."""
from __future__ import annotations

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica, salida_sin_datos

RUTA = "/lab/exportaciones/ia"


def _comodin(permisos: list[str]) -> bool:
    return any(p == "*" or p.startswith("*") for p in permisos)


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    agentes = exportacion.get("agentes")
    herramientas = exportacion.get("herramientas")
    mcp = exportacion.get("mcp")
    if (not isinstance(agentes, list) or not agentes
            or not all(isinstance(a, dict) and isinstance(a.get("id"), str)
                       and isinstance(a.get("herramientas"), list)
                       and all(isinstance(x, str) for x in a["herramientas"])
                       and isinstance(a.get("mcp"), list)
                       and all(isinstance(x, str) for x in a["mcp"])
                       and type(a.get("limite_uso")) is int
                       and isinstance(a.get("guardrails"), list)
                       and all(isinstance(x, str) for x in a["guardrails"]) for a in agentes)
            or not isinstance(herramientas, list)
            or not all(isinstance(h, dict) and isinstance(h.get("nombre"), str)
                       and isinstance(h.get("permisos"), list)
                       and all(isinstance(p, str) for p in h["permisos"])
                       and isinstance(h.get("escribe"), bool)
                       and isinstance(h.get("red"), bool) for h in herramientas)
            or not isinstance(mcp, list)
            or not all(isinstance(s, dict) and isinstance(s.get("nombre"), str)
                       and isinstance(s.get("permisos"), list)
                       and all(isinstance(p, str) for p in s["permisos"])
                       and isinstance(s.get("aislado"), bool)
                       and isinstance(s.get("autenticado"), bool) for s in mcp)):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de IA no declara permisos de herramientas y MCP revisables.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "permisos_invalidos"},
        )
    problemas: list[str] = []
    inventario_herramientas = {h["nombre"] for h in herramientas}
    inventario_mcp = {s["nombre"] for s in mcp}
    for agente in agentes:
        if agente["limite_uso"] <= 0:
            problemas.append(f"agente sin límite de uso: {agente['id'][:32]}")
        if not agente["guardrails"]:
            problemas.append(f"agente sin guardrails: {agente['id'][:32]}")
        for nombre in agente["herramientas"]:
            if nombre not in inventario_herramientas:
                problemas.append(f"herramienta no inventariada en {agente['id'][:32]}: {nombre[:32]}")
        for nombre in agente["mcp"]:
            if nombre not in inventario_mcp:
                problemas.append(f"MCP no inventariado en {agente['id'][:32]}: {nombre[:32]}")
    for herramienta in herramientas:
        nombre = herramienta["nombre"][:32]
        if _comodin(herramienta["permisos"]):
            problemas.append(f"herramienta con permisos comodín: {nombre}")
        if herramienta["escribe"]:
            problemas.append(f"herramienta con escritura: {nombre}")
        if herramienta["red"]:
            problemas.append(f"herramienta con acceso a red: {nombre}")
    for servidor in mcp:
        nombre = servidor["nombre"][:32]
        if _comodin(servidor["permisos"]):
            problemas.append(f"MCP con permisos comodín: {nombre}")
        if not servidor["aislado"]:
            problemas.append(f"MCP sin aislamiento: {nombre}")
        if not servidor["autenticado"]:
            problemas.append(f"MCP sin autenticación: {nombre}")
    datos = base | {
        "agentes": len(agentes),
        "herramientas": len(herramientas),
        "mcp": len(mcp),
        "problemas": problemas[:32],
    }
    metricas = {"problemas": len(problemas), "peticiones": 1}
    if not problemas:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="Herramientas y MCP declaran permisos acotados, límites y aislamiento.",
                metricas=metricas,
            ),
            datos,
        )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="ia.permisos",
        clave=[ruta, problemas],
        titulo="Herramientas o servidores MCP con permisos excesivos",
        severidad=Severidad.ALTA,
        unidad="AI-01",
        hipotesis="Un agente puede invocar herramientas con comodines, escritura, red o MCP sin aislamiento.",
        observacion="Problemas de permisos IA/MCP: " + "; ".join(problemas[:8]) + ".",
        recomendacion="Aplicar mínimo privilegio, límites de uso y guardrails, y aislar y autenticar servidores MCP.",
        metadatos={"ruta": ruta, "problemas": problemas[:32]},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Problemas de permisos IA/MCP: " + "; ".join(problemas[:8]) + ".",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
