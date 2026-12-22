"""Adaptador `web.autorizacion`: acceso a ruta administrativa con identidad sintética."""
from __future__ import annotations

import http.client

from cyber.base import hash_obj
from ....modelo import EstadoHallazgo, Hallazgo, Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...comun import (
    cabecera_identidad,
    identidad_sintetica,
    resolver_objetivo,
    solicitar,
    validar_ruta,
)


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    host, puerto, _ = resolver_objetivo(ctx.activo, ctx.cfg)
    parametros = ctx.solicitud.parametros
    ruta = validar_ruta(ctx.activo, parametros.get("ruta", "/portal/admin"))
    identidad = identidad_sintetica(parametros)
    cabecera = cabecera_identidad(ctx.activo)
    try:
        respuesta = solicitar(
            ctx, host, puerto, "GET", ruta,
            cabeceras={"Accept": "application/json", cabecera: identidad},
        )
    except (OSError, http.client.HTTPException, ValueError) as error:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="No se pudo contactar el objetivo de laboratorio.",
                metricas={"ruta": ruta, "error": type(error).__name__},
            ),
            {"ruta": ruta, "identidad": identidad, "error": type(error).__name__},
        )

    datos = {
        "ruta": ruta,
        "identidad": identidad,
        "estado_http": respuesta.estado,
        "cabecera_prueba": cabecera,
    }
    metricas = {"estado_http": respuesta.estado, "peticiones": 1}
    if respuesta.estado == 200:
        identificador = "hallazgo-" + hash_obj(
            ["web.autorizacion", ctx.activo.id, ruta, identidad]
        )[:12]
        hallazgo = Hallazgo(
            id=identificador,
            titulo="Control de acceso insuficiente en ruta administrativa",
            severidad=Severidad.MEDIA,
            estado=EstadoHallazgo.CANDIDATO,
            activo=ctx.activo.id,
            unidad="WEB-03",
            hipotesis="La ruta reservada confía en la identidad declarada sin comprobar privilegios.",
            observacion=f"La identidad sintética {identidad} obtuvo HTTP 200 en la ruta administrativa {ruta}.",
            confianza="alta",
            recomendacion="Comprobar la autorización por rol en el servidor antes de servir rutas administrativas.",
            propietario=ctx.activo.propietario,
            metadatos={"ruta": ruta, "identidad": identidad, "estado_http": 200},
        )
        return Salida(
            Resultado(
                estado="hallazgo",
                resumen=f"La identidad sintética {identidad} accedió a una ruta administrativa.",
                hallazgos=(hallazgo,),
                metricas=metricas,
            ),
            datos,
        )
    if respuesta.estado in (403, 404):
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="La ruta denegó el acceso a la identidad sintética sin privilegios.",
                metricas=metricas,
            ),
            datos,
        )
    if respuesta.estado == 401:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La ruta no reconoce la identidad sintética de prueba.",
                metricas=metricas,
            ),
            datos,
        )
    return Salida(
        Resultado(
            estado="sin_datos",
            resumen="Respuesta inesperada del control de acceso.",
            metricas=metricas,
        ),
        datos,
    )
