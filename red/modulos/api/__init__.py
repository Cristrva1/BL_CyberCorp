"""Módulo Red: APIs y lógica de negocio."""
from ..base import Capacidad, LECTURA, VALIDACION
from ...modelo import Naturaleza, Riesgo

TITULO = "APIs y lógica"
FASE = 2
ESTADO = "base"

CAPACIDADES = (
    Capacidad("api.contrato", "api", "Lee y contrasta OpenAPI, GraphQL o gRPC declarados por el propietario.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
    Capacidad("api.configuracion", "api", "Revisa autenticación, rate limit, CORS y errores de la API.", Naturaleza.LECTURA, Riesgo.BAJO, LECTURA),
    Capacidad("api.autorizacion", "api", "Prueba BOLA, BFLA e IDOR con cuentas y objetos de prueba.", Naturaleza.VALIDACION, Riesgo.ALTO, VALIDACION, requiere_aprobacion=True),
    Capacidad("api.entrada", "api", "Prueba validación de esquema, mass assignment y límites de petición.", Naturaleza.VALIDACION, Riesgo.MEDIO, VALIDACION),
    Capacidad("api.integraciones", "api", "Verifica idempotencia, reintentos y estados inciertos en integraciones.", Naturaleza.VALIDACION, Riesgo.MEDIO, VALIDACION),
)
