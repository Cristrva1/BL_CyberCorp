"""Módulo Red: identidad y control de acceso."""
from ..base import Capacidad, LECTURA, VALIDACION
from ...modelo import Naturaleza, Riesgo

TITULO = "Identidad y control de acceso"
FASE = 2
ESTADO = "base"

CAPACIDADES = (
    Capacidad("identidad.inventario", "identidad", "Lee usuarios, grupos, roles y cuentas de servicio autorizados.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
    Capacidad("identidad.mfa", "identidad", "Revisa cobertura MFA, métodos y políticas de sesión.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
    Capacidad("identidad.ciclo", "identidad", "Contrasta altas, bajas, aprobaciones y cuentas privilegiadas.", Naturaleza.LECTURA, Riesgo.MEDIO, LECTURA),
    Capacidad("identidad.flujos", "identidad", "Prueba flujos OAuth, OIDC y SAML con identidades de prueba.", Naturaleza.VALIDACION, Riesgo.ALTO, VALIDACION, requiere_aprobacion=True),
    Capacidad("identidad.permisos", "identidad", "Analiza rutas de escalamiento y mínimo privilegio.", Naturaleza.LECTURA, Riesgo.MEDIO, LECTURA),
)
