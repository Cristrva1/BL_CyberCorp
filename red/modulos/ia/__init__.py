"""Módulo Red: IA, agentes y servidores MCP."""
from ..base import Capacidad, LECTURA, VALIDACION
from ...modelo import Naturaleza, Riesgo

TITULO = "IA, agentes y MCP"
FASE = 5
ESTADO = "base"

CAPACIDADES = (
    Capacidad("ia.inventario", "ia", "Inventaría modelos, agentes, herramientas y servidores MCP autorizados.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
    Capacidad("ia.permisos", "ia", "Revisa permisos, límites y aislamiento de herramientas y MCP.", Naturaleza.LECTURA, Riesgo.MEDIO, LECTURA),
    Capacidad("ia.inyeccion", "ia", "Prueba inyección directa e indirecta con casos sintéticos controlados.", Naturaleza.VALIDACION, Riesgo.ALTO, VALIDACION, requiere_aprobacion=True),
    Capacidad("ia.fuga", "ia", "Prueba fuga mediante herramientas y contexto con canarios sintéticos.", Naturaleza.VALIDACION, Riesgo.ALTO, VALIDACION, requiere_aprobacion=True),
    Capacidad("ia.auditoria", "ia", "Verifica trazabilidad, guardrails y política de datos de agentes.", Naturaleza.LECTURA, Riesgo.MEDIO, LECTURA),
)
