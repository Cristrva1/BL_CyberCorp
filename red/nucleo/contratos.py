"""Contratos del núcleo ejecutable Red (Fase 1).

Un `Plan` contiene `Tarea`s; cada `Tarea` pide una capacidad del catálogo y
puede llevar aprobaciones humanas explícitas. El `Motor` es el único punto que
decide y ejecuta: aplica alcance, aprobación, presupuesto, tasa, concurrencia,
timeout, parada y evidencia.
"""
from __future__ import annotations

import secrets
from dataclasses import dataclass, field
from typing import Any, Callable

from ..evidencia import CORRELACION, redactar
from ..modelo import Decision, Resultado


class ErrorNucleo(Exception):
    """Error base del núcleo; los motivos son aptos para auditoría."""


class AccionBloqueada(ErrorNucleo):
    """Un adaptador o el núcleo bloquean la acción antes de completarla."""


class ParadaActiva(AccionBloqueada):
    """El interruptor de parada (kill switch) está activo."""


class PresupuestoAgotado(AccionBloqueada):
    """Se agotó el presupuesto de acciones del turno."""


class LimiteConcurrencia(AccionBloqueada):
    """No se obtuvo cupo de concurrencia dentro del tiempo permitido."""


class TiempoExcedido(ErrorNucleo):
    """La acción superó el timeout configurado."""


class CapacidadDesconocida(ErrorNucleo):
    """La capacidad no existe en el catálogo declarativo."""


@dataclass(frozen=True)
class Solicitud:
    """Petición normalizada de una capacidad sobre un activo autorizado."""

    activo: str
    capacidad: str
    parametros: dict[str, Any] = field(default_factory=dict)
    agente: str = "coordinador"
    motivo: str = ""
    correlacion: str = ""
    recurso: str = ""

    def __post_init__(self) -> None:
        for nombre in ("activo", "capacidad", "agente"):
            valor = getattr(self, nombre)
            if not isinstance(valor, str) or not valor.strip() or len(valor) > 128:
                raise ValueError(f"Campo inválido en la solicitud: {nombre}.")
        if not isinstance(self.parametros, dict):
            raise ValueError("Los parámetros de la solicitud deben ser un objeto.")
        if not isinstance(self.motivo, str) or len(self.motivo) > 512:
            raise ValueError("Motivo de solicitud inválido.")
        if not isinstance(self.recurso, str) or len(self.recurso) > 512:
            raise ValueError("Recurso de solicitud inválido.")
        if not isinstance(self.correlacion, str):
            raise ValueError("Correlación inválida.")
        if not self.correlacion:
            object.__setattr__(self, "correlacion", f"cor-{secrets.token_hex(8)}")
        if len(self.correlacion) > 64 or not CORRELACION.fullmatch(self.correlacion):
            raise ValueError("Correlación inválida.")


@dataclass(frozen=True)
class Aprobacion:
    """Aprobación humana explícita para una capacidad concreta."""

    capacidad: str
    aprobador: str
    acta: str
    vence: str | Any | None = None

    def __post_init__(self) -> None:
        for nombre in ("capacidad", "aprobador", "acta"):
            valor = getattr(self, nombre)
            if not isinstance(valor, str) or not valor.strip() or len(valor) > 128:
                raise ValueError(f"Campo inválido en la aprobación: {nombre}.")


@dataclass(frozen=True)
class Salida:
    """Respuesta de un adaptador: resultado normalizado y datos de evidencia."""

    resultado: Resultado
    datos: dict[str, Any] = field(default_factory=dict)


@dataclass
class ContextoEjecucion:
    """Contexto limitado que recibe un adaptador durante una acción."""

    cfg: Any
    activo: Any
    solicitud: Solicitud
    timeout_segundos: float
    _peticion: Callable[[], None]
    _parada: Callable[[], None]
    aprobaciones: frozenset[str] = frozenset()
    ahora: Any = None

    def peticion(self) -> None:
        """Registra una petición adicional: comprueba parada y consume tasa."""
        self._parada()
        self._peticion()

    def comprobar_parada(self) -> None:
        """Comprueba el kill switch antes de una operación de red."""
        self._parada()


Manejador = Callable[[ContextoEjecucion], Salida]


@dataclass(frozen=True)
class Tarea:
    solicitud: Solicitud
    aprobaciones: tuple[Aprobacion, ...] = ()


@dataclass(frozen=True)
class Plan:
    correlacion: str
    tareas: tuple[Tarea, ...]

    def __post_init__(self) -> None:
        if (not isinstance(self.correlacion, str) or len(self.correlacion) > 64
                or not CORRELACION.fullmatch(self.correlacion)):
            raise ValueError("Correlación de plan inválida.")
        if not isinstance(self.tareas, tuple) or not all(isinstance(t, Tarea) for t in self.tareas):
            raise ValueError("Las tareas del plan deben ser una tupla de Tarea.")


@dataclass(frozen=True)
class ResultadoTurno:
    """Resultado completo y serializable de una acción mediada por el motor."""

    correlacion: str
    permitido: bool
    motivo: str
    solicitud: Solicitud
    decision: Decision
    resultado: Resultado
    evidencia: tuple[dict[str, Any], ...] = ()
    duracion_ms: int = 0
    acciones_restantes: int = 0

    def a_dict(self) -> dict[str, Any]:
        """Convierte el turno a JSON redactado para CLI e informes."""
        return {
            "correlacion": self.correlacion,
            "permitido": self.permitido,
            "motivo": self.motivo,
            "solicitud": {
                "activo": self.solicitud.activo,
                "capacidad": self.solicitud.capacidad,
                "agente": self.solicitud.agente,
                "motivo": self.solicitud.motivo,
                "recurso": self.solicitud.recurso,
                "parametros": redactar(self.solicitud.parametros),
            },
            "decision": {
                "permitido": self.decision.permitido,
                "motivo": self.decision.motivo,
                "requiere_aprobacion": self.decision.requiere_aprobacion,
            },
            "resultado": _resultado_dict(self.resultado),
            "evidencia": [dict(ref) for ref in self.evidencia],
            "duracion_ms": self.duracion_ms,
            "acciones_restantes": self.acciones_restantes,
        }


def _valor(valor: Any) -> Any:
    return valor.value if hasattr(valor, "value") else valor


def _resultado_dict(resultado: Resultado) -> dict[str, Any]:
    return {
        "estado": resultado.estado,
        "resumen": redactar(resultado.resumen),
        "hallazgos": [
            {
                "id": hallazgo.id,
                "titulo": hallazgo.titulo,
                "severidad": _valor(hallazgo.severidad),
                "estado": _valor(hallazgo.estado),
                "activo": hallazgo.activo,
                "unidad": hallazgo.unidad,
                "hipotesis": hallazgo.hipotesis,
                "observacion": redactar(hallazgo.observacion),
                "evidencia": list(hallazgo.evidencia),
                "confianza": hallazgo.confianza,
                "recomendacion": hallazgo.recomendacion,
                "propietario": hallazgo.propietario,
                "metadatos": redactar(hallazgo.metadatos),
            }
            for hallazgo in resultado.hallazgos
        ],
        "evidencia": list(resultado.evidencia),
        "metricas": redactar(resultado.metricas),
    }
