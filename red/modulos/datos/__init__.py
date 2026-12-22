"""Módulo Red: datos, privacidad y continuidad."""
from ..base import Capacidad, LECTURA, VALIDACION
from ...modelo import Naturaleza, Riesgo

TITULO = "Datos, privacidad y continuidad"
FASE = 2
ESTADO = "base"

CAPACIDADES = (
    Capacidad("datos.mapa", "datos", "Elabora mapa de datos, clasificación y flujos autorizados.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
    Capacidad("datos.exposicion", "datos", "Revisa accesos, consultas y exposición de datos con objetos de prueba.", Naturaleza.VALIDACION, Riesgo.ALTO, VALIDACION, requiere_aprobacion=True),
    Capacidad("datos.cifrado", "datos", "Verifica cifrado en reposo y tránsito desde configuración autorizada.", Naturaleza.LECTURA, Riesgo.MEDIO, LECTURA),
    Capacidad("datos.respaldo", "datos", "Contrasta respaldos, retención y restauración en entorno aislado.", Naturaleza.VALIDACION, Riesgo.MEDIO, VALIDACION, requiere_aprobacion=True),
    Capacidad("datos.ciclo", "datos", "Revisa retención, borrado, minimización y redacción de registros.", Naturaleza.LECTURA, Riesgo.MEDIO, LECTURA),
)
