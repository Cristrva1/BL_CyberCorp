"""Módulo Red: equipo multiagente de ataque y verificación."""
from ..base import Capacidad, LECTURA
from ...modelo import Naturaleza, Riesgo

TITULO = "Equipo multiagente de ataque"
FASE = 4
ESTADO = "base"

CAPACIDADES = (
    Capacidad("agentes.orquestar", "agentes", "Construye el grafo de tareas y asigna especialistas con presupuesto.", Naturaleza.LECTURA, Riesgo.MEDIO, LECTURA),
    Capacidad("agentes.especialista", "agentes", "Ejecuta una unidad de revisión acotada con permisos y salida estructurada.", Naturaleza.LECTURA, Riesgo.MEDIO, LECTURA),
    Capacidad("agentes.revisar", "agentes", "Contrasta hallazgos de forma independiente y emite dictamen.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
    Capacidad("agentes.guardian", "agentes", "Vigila alcance, presupuesto, reglas de parada y veto humano.", Naturaleza.LECTURA, Riesgo.MEDIO, LECTURA),
    Capacidad("agentes.evaluar", "agentes", "Mide precisión, cobertura y abstención contra verdad sintética.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
)
