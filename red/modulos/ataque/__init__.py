"""Módulo Red: validación controlada de ataques y cadenas."""
from ..base import Capacidad, EXPLOTACION, VALIDACION
from ...modelo import Naturaleza, Riesgo

TITULO = "Ataque y validación controlada"
FASE = 3
ESTADO = "base"

CAPACIDADES = (
    Capacidad("ataque.validar", "ataque", "Valida un hallazgo candidato con prueba de concepto mínima y reversible.", Naturaleza.EXPLOTACION, Riesgo.ALTO, EXPLOTACION, requiere_aprobacion=True),
    Capacidad("ataque.cadena", "ataque", "Ejecuta una cadena multi-paso autorizada con control de daño y limpieza.", Naturaleza.EXPLOTACION, Riesgo.ALTO, EXPLOTACION, requiere_aprobacion=True),
    Capacidad("ataque.retest", "ataque", "Repite la validación tras la corrección en el mismo alcance.", Naturaleza.VALIDACION, Riesgo.MEDIO, VALIDACION, requiere_aprobacion=True),
    Capacidad("ataque.limpieza", "ataque", "Verifica y documenta la reversión de artefactos de la prueba.", Naturaleza.VALIDACION, Riesgo.BAJO, VALIDACION),
)
