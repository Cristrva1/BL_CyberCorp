"""Módulo Red: código fuente y cadena de suministro."""
from ..base import Capacidad, LECTURA
from ...modelo import Naturaleza, Riesgo

TITULO = "Código y cadena de suministro"
FASE = 2
ESTADO = "base"

CAPACIDADES = (
    Capacidad("codigo.estatico", "codigo", "Ejecuta análisis estático (SAST) sobre el código propio autorizado.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
    Capacidad("codigo.secretos", "codigo", "Busca secretos en código e historial y reporta referencias redactadas.", Naturaleza.LECTURA, Riesgo.MEDIO, LECTURA),
    Capacidad("codigo.dependencias", "codigo", "Genera SBOM y contrasta avisos con el artefacto exacto.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
    Capacidad("codigo.iac", "codigo", "Revisa infraestructura como código, contenedores y configuración CI.", Naturaleza.LECTURA, Riesgo.MEDIO, LECTURA),
    Capacidad("codigo.cadena", "codigo", "Verifica procedencia, firmas, protección de rama y despliegue.", Naturaleza.LECTURA, Riesgo.MEDIO, LECTURA),
)
