"""Módulo Red: informes, evidencia y entrega."""
from ..base import Capacidad, LECTURA
from ...modelo import Naturaleza, Riesgo

TITULO = "Informes, evidencia y entrega"
FASE = 1
ESTADO = "base"

CAPACIDADES = (
    Capacidad("informes.evidencia", "informes", "Registra evidencia redactada con huella y cadena de custodia.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
    Capacidad("informes.html", "informes", "Genera informe HTML y JSON verificable con sello de integridad.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
    Capacidad("informes.entrega", "informes", "Empaqueta resultados mínimos según rol y política de datos.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
    Capacidad("informes.retest", "informes", "Compara hallazgo, remediación y resultado de repetición.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
)
