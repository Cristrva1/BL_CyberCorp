"""Módulo Red: laboratorio sintético, objetivos vulnerables y verdad de referencia."""
from ..base import Capacidad, LECTURA, VALIDACION
from ...modelo import Naturaleza, Riesgo

TITULO = "Laboratorio sintético y regresión"
FASE = 1
ESTADO = "base"

CAPACIDADES = (
    Capacidad("lab.objetivos", "laboratorio", "Despliega objetivos sintéticos vulnerables en contenedores aislados.", Naturaleza.VALIDACION, Riesgo.MEDIO, VALIDACION),
    Capacidad("lab.casos", "laboratorio", "Ejecuta casos conocidos contra objetivos sintéticos y compara verdad.", Naturaleza.VALIDACION, Riesgo.BAJO, VALIDACION),
    Capacidad("lab.deteccion", "laboratorio", "Correlaciona ataques sintéticos con alertas de Blue y casos del centro.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
    Capacidad("lab.regresion", "laboratorio", "Verifica que los módulos no rompan aislamiento ni contratos.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
)
