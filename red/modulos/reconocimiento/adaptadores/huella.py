"""Adaptador `recon.huella`: huella pasiva de tecnología en el objetivo de laboratorio."""
from __future__ import annotations

import http.client

from cyber.base import hash_obj
from ....modelo import EstadoHallazgo, Hallazgo, Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...comun import resolver_objetivo, solicitar, validar_ruta


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    host, puerto, _ = resolver_objetivo(ctx.activo, ctx.cfg)
    ruta = validar_ruta(ctx.activo, ctx.solicitud.parametros.get("ruta", "/portal"))
    try:
        respuesta = solicitar(ctx, host, puerto, "GET", ruta, cabeceras={"Accept": "text/html"})
    except (OSError, http.client.HTTPException, ValueError) as error:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="No se pudo contactar el objetivo de laboratorio.",
                metricas={"ruta": ruta, "error": type(error).__name__},
            ),
            {"ruta": ruta, "error": type(error).__name__},
        )
    tecnologia = respuesta.cabeceras.get("x-powered-by", "")[:80]
    servidor = respuesta.cabeceras.get("server", "")[:80]
    datos = {
        "ruta": ruta,
        "estado_http": respuesta.estado,
        "servidor": servidor,
        "tecnologia": tecnologia,
    }
    metricas = {"estado_http": respuesta.estado, "tecnologia_expuesta": bool(tecnologia)}
    if respuesta.estado != 200:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen=f"El objetivo respondió con estado HTTP {respuesta.estado}.",
                metricas=metricas,
            ),
            datos,
        )
    if not tecnologia:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="Sin cabecera de tecnología expuesta en la respuesta.",
                metricas=metricas,
            ),
            datos,
        )
    identificador = "hallazgo-" + hash_obj(
        ["recon.huella", ctx.activo.id, ruta, tecnologia]
    )[:12]
    hallazgo = Hallazgo(
        id=identificador,
        titulo="Tecnología expuesta en cabeceras HTTP",
        severidad=Severidad.BAJA,
        estado=EstadoHallazgo.CANDIDATO,
        activo=ctx.activo.id,
        unidad="RECON-01",
        hipotesis="La respuesta identifica la tecnología o su versión sin necesidad.",
        observacion=f"La ruta {ruta} expone la cabecera X-Powered-By con valor de tecnología.",
        confianza="alta",
        recomendacion="Ocultar cabeceras de tecnología y versiones en las respuestas HTTP.",
        propietario=ctx.activo.propietario,
        metadatos={"ruta": ruta, "tecnologia": tecnologia, "estado_http": respuesta.estado},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Cabecera de tecnología expuesta en la respuesta del objetivo.",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
