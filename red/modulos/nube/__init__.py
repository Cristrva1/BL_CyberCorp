"""Módulo Red: nube y plataformas gestionadas."""
from ..base import Capacidad, LECTURA
from ...modelo import Naturaleza, Riesgo

TITULO = "Nube y plataformas gestionadas"
FASE = 2
ESTADO = "base"

CAPACIDADES = (
    Capacidad("nube.inventario", "nube", "Lee inventario de cuentas, proyectos y recursos autorizados.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
    Capacidad("nube.iam", "nube", "Revisa identidades, roles y permisos efectivos de la nube.", Naturaleza.LECTURA, Riesgo.MEDIO, LECTURA),
    Capacidad("nube.exposicion", "nube", "Detecta almacenamiento, redes y servicios expuestos sin aprobación.", Naturaleza.LECTURA, Riesgo.MEDIO, LECTURA),
    Capacidad("nube.configuracion", "nube", "Contrasta configuración efectiva con línea base e IaC.", Naturaleza.LECTURA, Riesgo.MEDIO, LECTURA),
    Capacidad("nube.auditoria", "nube", "Verifica registro de auditoría, retención y alertas.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
)
