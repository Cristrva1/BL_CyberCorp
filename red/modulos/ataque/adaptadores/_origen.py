"""Resolución y autorización del origen para validación y retest en laboratorio.

`ataque.validar` y `ataque.retest` reejecutan la comprobación mínima de una
capacidad de origen a través de su adaptador registrado. Para no saltarse la
puerta de aprobación humana, se vuelve a autorizar el origen con el alcance,
el modo y las aprobaciones válidas que el Motor puso en el contexto.
"""
from __future__ import annotations

import json
from typing import Any, Callable

from ....alcance import Alcance
from ....nucleo.contratos import (
    AccionBloqueada,
    ContextoEjecucion,
    Manejador,
    Salida,
    Solicitud,
)
from ... import capacidades as catalogo_capacidades


def parametros_origen(valor: Any) -> dict[str, Any]:
    """Acepta un objeto o su texto JSON acotado para los parámetros del origen."""
    if valor is None:
        return {}
    if isinstance(valor, dict):
        datos = dict(valor)
    elif isinstance(valor, str):
        if len(valor) > 4096:
            raise AccionBloqueada("Parámetros de origen demasiado grandes.")
        try:
            datos = json.loads(valor)
        except (json.JSONDecodeError, ValueError):
            raise AccionBloqueada("Parámetros de origen inválidos.") from None
    else:
        raise AccionBloqueada("Parámetros de origen inválidos.")
    if not isinstance(datos, dict) or len(datos) > 32:
        raise AccionBloqueada("Los parámetros de origen deben ser un objeto acotado.")
    if any(not isinstance(clave, str) or len(clave) > 64 for clave in datos):
        raise AccionBloqueada("Clave de parámetro de origen inválida.")
    try:
        serializado = json.dumps(datos, ensure_ascii=False, sort_keys=True)
    except (TypeError, ValueError):
        raise AccionBloqueada("Parámetros de origen no serializables.") from None
    if len(serializado) > 4096:
        raise AccionBloqueada("Parámetros de origen demasiado grandes.")
    return datos


def resolver_capacidad(ctx: ContextoEjecucion, origen: Any, parametros_valor: Any
                       ) -> tuple[str, Callable[[ContextoEjecucion], Salida] | None,
                                  dict[str, Any]]:
    """Valida una capacidad de origen, la autoriza de nuevo y devuelve su adaptador.

    Si la capacidad existe pero no tiene adaptador de práctica, no exige
    autorización y devuelve el adaptador como ``None`` para que el llamador
    responda `no_aplicable` sin ejecutar nada.
    """
    if not isinstance(origen, str) or not origen.strip() or len(origen) > 64:
        raise AccionBloqueada("Capacidad de origen inválida.")
    capacidad = next((c for c in catalogo_capacidades() if c.id == origen), None)
    if capacidad is None or capacidad.modulo == "ataque":
        raise AccionBloqueada("Capacidad de origen inválida.")
    parametros = parametros_origen(parametros_valor)
    # Importación perezosa: evita ciclos entre el registro y los adaptadores de ataque.
    from ....nucleo.registro import registro_por_defecto

    adaptador = registro_por_defecto().get(origen)
    if adaptador is None:
        return origen, None, parametros
    decision = Alcance(ctx.cfg).autorizar(
        ctx.activo.id, origen, capacidad=capacidad, ahora=ctx.ahora,
        recurso=ctx.solicitud.recurso, aprobaciones=ctx.aprobaciones,
    )
    if not decision.permitido:
        raise AccionBloqueada(f"Capacidad de origen no autorizada: {decision.motivo}")
    return origen, adaptador, parametros


def resolver_origen(ctx: ContextoEjecucion) -> tuple[str, Callable[[ContextoEjecucion], Salida] | None,
                                                      dict[str, Any]]:
    """Valida el origen solicitado, lo autoriza de nuevo y devuelve su adaptador."""
    origen = ctx.solicitud.parametros.get("origen")
    if not isinstance(origen, str) or not origen.strip() or len(origen) > 64:
        raise AccionBloqueada("Parámetro origen obligatorio para la validación.")
    return resolver_capacidad(ctx, origen, ctx.solicitud.parametros.get("parametros"))


def reejecutar_origen(ctx: ContextoEjecucion, origen: str,
                      adaptador: Callable[[ContextoEjecucion], Salida],
                      parametros: dict[str, Any]) -> Salida:
    """Ejecuta el adaptador de origen con el mismo contexto mediado y límites."""
    sub_solicitud = Solicitud(
        activo=ctx.solicitud.activo,
        capacidad=origen,
        parametros=parametros,
        agente=ctx.solicitud.agente,
        motivo=f"validación de origen para {ctx.solicitud.capacidad}",
        correlacion=ctx.solicitud.correlacion,
        recurso=ctx.solicitud.recurso,
    )
    sub_contexto = ContextoEjecucion(
        cfg=ctx.cfg,
        activo=ctx.activo,
        solicitud=sub_solicitud,
        timeout_segundos=ctx.timeout_segundos,
        _peticion=ctx._peticion,
        _parada=ctx._parada,
        aprobaciones=ctx.aprobaciones,
        ahora=ctx.ahora,
    )
    return adaptador(sub_contexto)
