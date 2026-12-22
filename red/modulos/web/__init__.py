"""Módulo Red: superficie web."""
from ..base import Capacidad, LECTURA, VALIDACION
from ...modelo import Naturaleza, Riesgo

TITULO = "Superficie web"
FASE = 2
ESTADO = "base"

CAPACIDADES = (
    Capacidad("web.cabeceras", "web", "Revisa cabeceras de seguridad, cookies, CSP, CORS y exposición de configuración.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
    Capacidad("web.sesion", "web", "Comprueba atributos y ciclo de vida de sesiones con cuentas de prueba.", Naturaleza.VALIDACION, Riesgo.MEDIO, VALIDACION),
    Capacidad("web.autorizacion", "web", "Prueba control de acceso a rutas y objetos con identidades de prueba.", Naturaleza.VALIDACION, Riesgo.MEDIO, VALIDACION, requiere_aprobacion=True),
    Capacidad("web.entrada", "web", "Prueba validación de entrada y manejo de errores sin cargas destructivas.", Naturaleza.VALIDACION, Riesgo.MEDIO, VALIDACION),
    Capacidad("web.logica", "web", "Revisa flujos de negocio y condiciones de carrera con datos sintéticos.", Naturaleza.VALIDACION, Riesgo.ALTO, VALIDACION, requiere_aprobacion=True),
)
