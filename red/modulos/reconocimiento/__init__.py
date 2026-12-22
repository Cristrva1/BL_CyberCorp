"""Módulo Red: reconocimiento y superficie."""
from ..base import Capacidad, LECTURA
from ...modelo import Naturaleza, Riesgo

TITULO = "Reconocimiento y superficie"
FASE = 2
ESTADO = "base"

CAPACIDADES = (
    Capacidad("recon.inventario", "reconocimiento", "Importa y normaliza el inventario autorizado de activos.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
    Capacidad("recon.superficie", "reconocimiento", "Descubre dominios, subdominios, certificados y rangos declarados en alcance.", Naturaleza.LECTURA, Riesgo.MEDIO, LECTURA),
    Capacidad("recon.huella", "reconocimiento", "Toma huella pasiva de tecnologías, servicios y versiones.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
    Capacidad("recon.tls", "reconocimiento", "Revisa certificados, protocolos y configuración TLS de un host autorizado.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
    Capacidad("recon.osint", "reconocimiento", "Correlaciona fuentes públicas limitadas al activo autorizado.", Naturaleza.LECTURA, Riesgo.MEDIO, LECTURA),
)
