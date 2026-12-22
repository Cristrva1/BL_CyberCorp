"""Módulo Red: infraestructura, IP, DNS, TLS y red."""
from ..base import Capacidad, LECTURA, VALIDACION
from ...modelo import Naturaleza, Riesgo

TITULO = "Infraestructura, IP y red"
FASE = 2
ESTADO = "base"

CAPACIDADES = (
    Capacidad("infra.inventario", "infraestructura", "Inventaría hosts, IP y rangos declarados dentro del alcance.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
    Capacidad("infra.servicios", "infraestructura", "Enumera puertos y servicios autorizados con tasa limitada.", Naturaleza.LECTURA, Riesgo.MEDIO, LECTURA),
    Capacidad("infra.dns", "infraestructura", "Revisa registros DNS, delegación y correo (SPF, DKIM y DMARC).", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
    Capacidad("infra.configuracion", "infraestructura", "Revisa configuración de red, exposición y segmentación en exportaciones.", Naturaleza.LECTURA, Riesgo.MEDIO, LECTURA),
    Capacidad("infra.acceso", "infraestructura", "Valida controles de acceso y aislamiento con pruebas puntuales.", Naturaleza.VALIDACION, Riesgo.ALTO, VALIDACION, requiere_aprobacion=True),
)
