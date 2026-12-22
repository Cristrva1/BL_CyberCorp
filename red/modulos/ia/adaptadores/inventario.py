"""Adaptador `ia.inventario`: inventaría modelos, agentes, herramientas y servidores MCP."""
from __future__ import annotations

from ....modelo import Resultado
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, salida_sin_datos

RUTA = "/lab/exportaciones/ia"


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    modelos = exportacion.get("modelos")
    agentes = exportacion.get("agentes")
    herramientas = exportacion.get("herramientas")
    mcp = exportacion.get("mcp")
    if (not isinstance(modelos, list) or not modelos
            or not all(isinstance(m, str) and m.strip() for m in modelos)
            or not isinstance(agentes, list) or not agentes
            or not all(isinstance(a, dict) and isinstance(a.get("id"), str)
                       and isinstance(a.get("modelo"), str) for a in agentes)
            or not isinstance(herramientas, list)
            or not all(isinstance(h, dict) and isinstance(h.get("nombre"), str) for h in herramientas)
            or not isinstance(mcp, list)
            or not all(isinstance(s, dict) and isinstance(s.get("nombre"), str) for s in mcp)):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de IA no declara inventario revisable.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "inventario_invalido"},
        )
    datos = base | {
        "modelos": [m[:64] for m in modelos][:32],
        "agentes": [a["id"][:64] for a in agentes][:32],
        "herramientas": [h["nombre"][:64] for h in herramientas][:64],
        "mcp": [s["nombre"][:64] for s in mcp][:64],
    }
    return Salida(
        Resultado(
            estado="ok",
            resumen="Inventario de IA, agentes, herramientas y servidores MCP normalizado.",
            metricas={
                "modelos": len(modelos), "agentes": len(agentes),
                "herramientas": len(herramientas), "mcp": len(mcp), "peticiones": 1,
            },
        ),
        datos,
    )
