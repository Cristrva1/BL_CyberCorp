"""Adaptador `api.integraciones`: idempotencia ante reintentos con la misma clave sintética."""
from __future__ import annotations

import http.client
import re

from cyber.base import hash_obj
from ....modelo import EstadoHallazgo, Hallazgo, Resultado, Severidad
from ....nucleo.contratos import AccionBloqueada, ContextoEjecucion, Salida
from ...comun import como_json, resolver_objetivo, solicitar, validar_ruta

IDEMPOTENCIA = re.compile(r"[a-z0-9_-]{1,64}")


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    host, puerto, _ = resolver_objetivo(ctx.activo, ctx.cfg)
    parametros = ctx.solicitud.parametros
    ruta = validar_ruta(
        ctx.activo, parametros.get("ruta", "/api/integraciones/pedidos")
    )
    clave = parametros.get("idempotencia", "lab-idem-1")
    if not isinstance(clave, str) or not IDEMPOTENCIA.fullmatch(clave):
        raise AccionBloqueada("Clave de idempotencia sintética inválida.")
    cabeceras = {"Accept": "application/json", "Idempotency-Key": clave}
    datos: dict[str, object] = {
        "ruta": ruta, "estado_primero": None, "estado_segundo": None,
        "id_primero": "", "id_segundo": "", "mismo_recurso": False,
    }
    try:
        primero = solicitar(ctx, host, puerto, "POST", ruta, cuerpo={"importe": 10},
                            cabeceras=cabeceras)
        datos["estado_primero"] = primero.estado
        primero_json = como_json(primero)
        if (primero.estado not in (200, 201) or primero_json is None
                or not isinstance(primero_json.get("id"), str)):
            return Salida(
                Resultado(
                    estado="sin_datos",
                    resumen="La primera entrega no devolvió un recurso identificable.",
                    metricas={"estado_primero": primero.estado, "peticiones": 1},
                ),
                datos,
            )
        ctx.peticion()
        segundo = solicitar(ctx, host, puerto, "POST", ruta, cuerpo={"importe": 10},
                            cabeceras=cabeceras)
    except (OSError, http.client.HTTPException, ValueError) as error:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="No se pudo contactar el objetivo de laboratorio.",
                metricas={"ruta": ruta, "error": type(error).__name__},
            ),
            datos | {"error": type(error).__name__},
        )

    datos["estado_segundo"] = segundo.estado
    segundo_json = como_json(segundo)
    primero_id = primero_json["id"][:64]
    segundo_id = segundo_json.get("id") if segundo_json else None
    datos["id_primero"] = primero_id
    datos["id_segundo"] = segundo_id[:64] if isinstance(segundo_id, str) else ""
    mismo = isinstance(segundo_id, str) and segundo_id == primero_id
    datos["mismo_recurso"] = mismo
    metricas = {
        "estado_primero": primero.estado,
        "estado_segundo": segundo.estado,
        "peticiones": 2,
        "idempotente": mismo,
    }
    if segundo.estado not in (200, 201) or not isinstance(segundo_id, str):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La repetición no devolvió un recurso identificable.",
                metricas=metricas,
            ),
            datos,
        )
    if not mismo:
        identificador = "hallazgo-" + hash_obj(
            ["api.integraciones", ctx.activo.id, ruta, primero_id, segundo_id]
        )[:12]
        hallazgo = Hallazgo(
            id=identificador,
            titulo="Integración no idempotente: reintento crea recurso duplicado",
            severidad=Severidad.MEDIA,
            estado=EstadoHallazgo.CANDIDATO,
            activo=ctx.activo.id,
            unidad="INT-01",
            hipotesis="La integración no deduplica entregas repetidas con la misma clave de idempotencia.",
            observacion=(
                f"Dos entregas sintéticas con la misma clave en {ruta} devolvieron "
                f"recursos distintos ({primero_id} y {segundo_id[:64]})."
            ),
            confianza="alta",
            recomendacion="Deduplicar por clave de idempotencia y devolver siempre el mismo recurso en reintentos.",
            propietario=ctx.activo.propietario,
            metadatos={"ruta": ruta, "estado_primero": primero.estado,
                       "estado_segundo": segundo.estado, "mismo_recurso": False},
        )
        return Salida(
            Resultado(
                estado="hallazgo",
                resumen="La repetición con la misma clave de idempotencia creó un recurso distinto.",
                hallazgos=(hallazgo,),
                metricas=metricas,
            ),
            datos,
        )
    return Salida(
        Resultado(
            estado="sin_hallazgo",
            resumen="La integración devolvió el mismo recurso ante la repetición idempotente.",
            metricas=metricas,
        ),
        datos,
    )
