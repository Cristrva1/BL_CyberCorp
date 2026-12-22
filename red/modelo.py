"""Modelo de dominio de la capa Red: activos genéricos, capacidades, hallazgos y resultados."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Modo(str, Enum):
    """Escalera de autorización: cada modo habilita más naturalezas de prueba."""
    SIMULACION = "simulacion"
    LECTURA = "lectura"
    VALIDACION = "validacion"
    ATAQUE_CONTROLADO = "ataque_controlado"


class Naturaleza(str, Enum):
    LECTURA = "lectura"
    VALIDACION = "validacion"
    EXPLOTACION = "explotacion"


class Riesgo(str, Enum):
    BAJO = "bajo"
    MEDIO = "medio"
    ALTO = "alto"


class TipoActivo(str, Enum):
    """Superficies genéricas: cualquier app, SaaS, IP, nube, repositorio o agente."""
    WEB = "web"
    API = "api"
    SAAS = "saas"
    IP = "ip"
    HOST = "host"
    DNS = "dns"
    TLS = "tls"
    CLOUD = "cloud"
    IDENTIDAD = "identidad"
    REPOSITORIO = "repositorio"
    CODIGO = "codigo"
    DATOS = "datos"
    IA = "ia"
    MCP = "mcp"
    CI_CD = "ci_cd"
    CONTENEDOR = "contenedor"
    RED = "red"
    ENDPOINT = "endpoint"
    OTRO = "otro"


class Entorno(str, Enum):
    LABORATORIO = "laboratorio"
    STAGING = "staging"
    PRODUCCION = "produccion"


class Severidad(str, Enum):
    CRITICA = "critica"
    ALTA = "alta"
    MEDIA = "media"
    BAJA = "baja"
    INFORMATIVA = "informativa"


class EstadoHallazgo(str, Enum):
    CANDIDATO = "candidato"
    VALIDADO = "validado"
    CONFIRMADO = "confirmado"
    FALSO_POSITIVO = "falso_positivo"
    ACEPTADO = "aceptado"
    REMEDIADO = "remediado"
    RETEST = "retest"


@dataclass(frozen=True)
class Activo:
    """Un activo autorizado. El alias sustituye al identificador real en informes."""
    id: str
    tipo: TipoActivo
    entorno: Entorno
    propietario: str
    autorizado: bool
    ubicacion: dict[str, Any]
    acciones: tuple[str, ...]
    exclusiones: tuple[str, ...] = ()
    red_externa: bool = False


@dataclass(frozen=True)
class Capacidad:
    """Contrato declarativo de una acción de módulo o agente."""
    id: str
    modulo: str
    descripcion: str
    naturaleza: Naturaleza
    riesgo: Riesgo
    modos: tuple[Modo, ...]
    requiere_aprobacion: bool = False


@dataclass(frozen=True)
class Decision:
    permitido: bool
    motivo: str
    activo: str = ""
    accion: str = ""
    requiere_aprobacion: bool = False


@dataclass(frozen=True)
class Hallazgo:
    """Hallazgo normalizado; se valida y revisa antes de cerrar."""
    id: str
    titulo: str
    severidad: Severidad
    estado: EstadoHallazgo
    activo: str
    unidad: str
    hipotesis: str
    observacion: str
    evidencia: tuple[str, ...] = ()
    confianza: str = "media"
    recomendacion: str = ""
    propietario: str = ""
    metadatos: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Resultado:
    """Salida estructurada de un módulo o agente."""
    estado: str
    resumen: str
    hallazgos: tuple[Hallazgo, ...] = ()
    evidencia: tuple[str, ...] = ()
    metricas: dict[str, Any] = field(default_factory=dict)
