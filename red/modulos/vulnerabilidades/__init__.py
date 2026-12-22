"""Módulo Red: gestión de vulnerabilidades y hallazgos."""
from ..base import Capacidad, LECTURA
from ...modelo import Naturaleza, Riesgo

TITULO = "Vulnerabilidades y hallazgos"
FASE = 3
ESTADO = "base"

CAPACIDADES = (
    Capacidad("vuln.ingesta", "vulnerabilidades", "Normaliza hallazgos de módulos y herramientas externas.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
    Capacidad("vuln.correlacion", "vulnerabilidades", "Deduplica y agrupa hallazgos equivalentes con trazabilidad.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
    Capacidad("vuln.severidad", "vulnerabilidades", "Propone severidad con CVSS, impacto y confianza.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
    Capacidad("vuln.seguimiento", "vulnerabilidades", "Gestiona estados, responsables, excepciones y retest.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
    Capacidad("vuln.metricas", "vulnerabilidades", "Calcula cobertura, tiempos y tasa de falsos positivos.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
)
