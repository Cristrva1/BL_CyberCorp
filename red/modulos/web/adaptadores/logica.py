"""Adaptador `web.logica`: reutilización de un código sintético de un solo uso."""
from __future__ import annotations

import http.client
import re

from cyber.base import hash_obj
from ....modelo import EstadoHallazgo, Hallazgo, Resultado, Severidad
from ....nucleo.contratos import AccionBloqueada, ContextoEjecucion, Salida
from ...comun import identidad_sintetica, resolver_objetivo, solicitar, validar_ruta

CODIGO = re.compile(r"[A-Z0-9_-]{1,32}")


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    host, puerto, _ = resolver_objetivo(ctx.activo, ctx.cfg)
    parametros = ctx.solicitud.parametros
    ruta = validar_ruta(ctx.activo, parametros.get("ruta", "/portal/logica/canjear"))
    identidad = identidad_sintetica(parametros)
    codigo = parametros.get("codigo", "BIENVENIDA")
    if not isinstance(codigo, str) or not CODIGO.fullmatch(codigo):
        raise AccionBloqueada("Código sintético inválido.")
    cuerpo = {"identidad": identidad, "codigo": codigo}
    datos: dict[str, object] = {
        "ruta": ruta, "identidad": identidad, "codigo": codigo,
        "estado_primero": None, "estado_segundo": None,
    }
    try:
        primero = solicitar(ctx, host, puerto, "POST", ruta, cuerpo=cuerpo,
                            cabeceras={"Accept": "application/json"})
        datos["estado_primero"] = primero.estado
        if primero.estado != 200:
            return Salida(
                Resultado(
                    estado="sin_datos",
                    resumen="El control positivo no permitió validar el flujo de negocio.",
                    metricas={"estado_primero": primero.estado, "peticiones": 1},
                ),
                datos,
            )
        ctx.peticion()
        segundo = solicitar(ctx, host, puerto, "POST", ruta, cuerpo=cuerpo,
                            cabeceras={"Accept": "application/json"})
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
    metricas = {
        "estado_primero": primero.estado,
        "estado_segundo": segundo.estado,
        "peticiones": 2,
    }
    if segundo.estado == 200:
        identificador = "hallazgo-" + hash_obj(
            ["web.logica", ctx.activo.id, ruta, identidad, codigo]
        )[:12]
        hallazgo = Hallazgo(
            id=identificador,
            titulo="Reutilización de código promocional de un solo uso",
            severidad=Severidad.MEDIA,
            estado=EstadoHallazgo.CANDIDATO,
            activo=ctx.activo.id,
            unidad="WEB-05",
            hipotesis="El flujo de negocio no impide canjear dos veces el mismo código sintético.",
            observacion=f"La identidad sintética {identidad} canjeó dos veces el código {codigo} en {ruta}.",
            confianza="alta",
            recomendacion="Registrar el uso por identidad y código de forma atómica y rechazar repeticiones.",
            propietario=ctx.activo.propietario,
            metadatos={"ruta": ruta, "identidad": identidad, "codigo": codigo,
                       "estado_primero": primero.estado, "estado_segundo": segundo.estado},
        )
        return Salida(
            Resultado(
                estado="hallazgo",
                resumen="El código sintético de un solo uso se pudo canjear dos veces.",
                hallazgos=(hallazgo,),
                metricas=metricas,
            ),
            datos,
        )
    if segundo.estado in (400, 403, 404, 409):
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="El flujo rechazó la segunda redención del código sintético.",
                metricas=metricas,
            ),
            datos,
        )
    return Salida(
        Resultado(
            estado="sin_datos",
            resumen="Respuesta inesperada del flujo de negocio.",
            metricas=metricas,
        ),
        datos,
    )
