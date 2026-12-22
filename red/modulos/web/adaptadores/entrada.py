"""Adaptador `web.entrada`: reflexión de entrada sintética en HTML y manejo de errores."""
from __future__ import annotations

import html
import http.client

from cyber.base import hash_obj
from ....modelo import EstadoHallazgo, Hallazgo, Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...comun import resolver_objetivo, solicitar, validar_ruta

CANARIO = "<b>cc-red</b>"


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    host, puerto, _ = resolver_objetivo(ctx.activo, ctx.cfg)
    ruta = validar_ruta(ctx.activo, ctx.solicitud.parametros.get("ruta", "/portal/entrada"))
    try:
        respuesta = solicitar(
            ctx, host, puerto, "POST", ruta,
            cuerpo={"nombre": CANARIO}, cabeceras={"Accept": "text/html"},
        )
    except (OSError, http.client.HTTPException, ValueError) as error:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="No se pudo contactar el objetivo de laboratorio.",
                metricas={"ruta": ruta, "error": type(error).__name__},
            ),
            {"ruta": ruta, "error": type(error).__name__},
        )

    datos: dict[str, object] = {
        "ruta": ruta,
        "estado_http": respuesta.estado,
        "canario": CANARIO,
        "reflejada_sin_escape": False,
        "neutralizada": False,
    }
    metricas = {"estado_http": respuesta.estado, "peticiones": 1}
    if respuesta.estado != 200:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen=f"El objetivo respondió con estado HTTP {respuesta.estado}.",
                metricas=metricas,
            ),
            datos,
        )
    texto = respuesta.cuerpo.decode("utf-8", errors="replace")
    reflejada = CANARIO in texto
    neutralizada = html.escape(CANARIO) in texto
    datos["reflejada_sin_escape"] = reflejada
    datos["neutralizada"] = neutralizada
    if reflejada:
        identificador = "hallazgo-" + hash_obj(
            ["web.entrada", ctx.activo.id, ruta, CANARIO]
        )[:12]
        hallazgo = Hallazgo(
            id=identificador,
            titulo="Entrada reflejada sin neutralizar en HTML",
            severidad=Severidad.MEDIA,
            estado=EstadoHallazgo.CANDIDATO,
            activo=ctx.activo.id,
            unidad="WEB-04",
            hipotesis="La aplicación inserta datos de entrada en HTML sin codificarlos.",
            observacion=f"El canario sintético se reflejó sin escape en la respuesta de {ruta}.",
            confianza="alta",
            recomendacion="Codificar la salida según el contexto (HTML, atributo, JavaScript) y validar la entrada.",
            propietario=ctx.activo.propietario,
            metadatos={"ruta": ruta, "canario": CANARIO, "estado_http": 200},
        )
        return Salida(
            Resultado(
                estado="hallazgo",
                resumen="La entrada sintética se reflejó sin escape en la respuesta HTML.",
                hallazgos=(hallazgo,),
                metricas=metricas,
            ),
            datos,
        )
    if neutralizada:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="La entrada sintética se reflejó codificada en la respuesta HTML.",
                metricas=metricas,
            ),
            datos,
        )
    return Salida(
        Resultado(
            estado="sin_datos",
            resumen="El objetivo no reflejó la entrada sintética en la respuesta.",
            metricas=metricas,
        ),
        datos,
    )
