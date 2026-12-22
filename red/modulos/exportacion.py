"""Lectura acotada de exportaciones sintéticas para adaptadores de práctica."""
from __future__ import annotations

import http.client
from datetime import datetime, timezone
from typing import Any

from cyber.base import hash_obj
from ..modelo import EstadoHallazgo, Hallazgo, Resultado, Severidad
from ..nucleo.contratos import ContextoEjecucion, Salida
from .comun import como_json, resolver_objetivo, solicitar, validar_ruta


def salida_sin_datos(exportacion: dict[str, Any] | None, ruta: str,
                     base: dict[str, Any]) -> Salida | None:
    """Devuelve una Salida `sin_datos` si no se obtuvo la exportación esperada."""
    if exportacion is not None:
        return None
    return Salida(
        Resultado(
            estado="sin_datos",
            resumen=f"No se pudo leer la exportación sintética en {ruta}.",
            metricas={"peticiones": 1},
        ),
        base,
    )


def ahora_utc(ctx: ContextoEjecucion) -> datetime:
    """Devuelve el instante de la ejecución como datetime UTC."""
    valor = ctx.ahora
    if isinstance(valor, datetime):
        return valor if valor.tzinfo is not None else valor.replace(tzinfo=timezone.utc)
    return datetime.now(timezone.utc)


def consultar_exportacion(ctx: ContextoEjecucion, ruta_defecto: str
                          ) -> tuple[dict[str, Any] | None, str, dict[str, Any]]:
    """Lee una exportación JSON de la allowlist y devuelve datos, ruta y evidencia base."""
    host, puerto, _ = resolver_objetivo(ctx.activo, ctx.cfg)
    ruta = validar_ruta(ctx.activo, ctx.solicitud.parametros.get("ruta", ruta_defecto))
    base: dict[str, Any] = {"ruta": ruta, "peticiones": 1}
    try:
        respuesta = solicitar(
            ctx, host, puerto, "GET", ruta,
            cabeceras={"Accept": "application/json"},
        )
    except (OSError, http.client.HTTPException, ValueError) as error:
        return None, ruta, base | {"error": type(error).__name__}
    if respuesta.estado != 200:
        return None, ruta, base | {"estado_http": respuesta.estado}
    cuerpo = como_json(respuesta)
    if cuerpo is None:
        return None, ruta, base | {"error": "respuesta_no_json"}
    return cuerpo, ruta, base


def hallazgo_practica(
    ctx: ContextoEjecucion,
    *,
    capacidad: str,
    clave: list[Any],
    titulo: str,
    severidad: Severidad,
    unidad: str,
    hipotesis: str,
    observacion: str,
    recomendacion: str,
    metadatos: dict[str, Any],
) -> Hallazgo:
    """Construye un hallazgo candidato con identificador estable."""
    identificador = "hallazgo-" + hash_obj([capacidad, ctx.activo.id, *clave])[:12]
    return Hallazgo(
        id=identificador,
        titulo=titulo,
        severidad=severidad,
        estado=EstadoHallazgo.CANDIDATO,
        activo=ctx.activo.id,
        unidad=unidad,
        hipotesis=hipotesis,
        observacion=observacion[:512],
        confianza="alta",
        recomendacion=recomendacion,
        propietario=ctx.activo.propietario,
        metadatos=metadatos,
    )
