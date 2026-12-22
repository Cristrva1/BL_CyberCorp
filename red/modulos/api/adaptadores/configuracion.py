"""Adaptador `api.configuracion`: CORS, caché y exposición de tecnología de la API."""
from __future__ import annotations

import http.client

from cyber.base import hash_obj
from ....modelo import EstadoHallazgo, Hallazgo, Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...comun import resolver_objetivo, solicitar, validar_ruta


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    host, puerto, _ = resolver_objetivo(ctx.activo, ctx.cfg)
    ruta = validar_ruta(ctx.activo, ctx.solicitud.parametros.get("ruta", "/api/configuracion"))
    try:
        respuesta = solicitar(ctx, host, puerto, "GET", ruta,
                              cabeceras={"Accept": "application/json"})
    except (OSError, http.client.HTTPException, ValueError) as error:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="No se pudo contactar el objetivo de laboratorio.",
                metricas={"ruta": ruta, "error": type(error).__name__},
            ),
            {"ruta": ruta, "error": type(error).__name__},
        )
    metricas = {"estado_http": respuesta.estado, "peticiones": 1}
    if respuesta.estado != 200:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen=f"El objetivo respondió con estado HTTP {respuesta.estado}.",
                metricas=metricas,
            ),
            {"ruta": ruta, "estado_http": respuesta.estado},
        )
    cabeceras = respuesta.cabeceras
    origen = cabeceras.get("access-control-allow-origin", "")[:80]
    cors_abierto = origen.strip() == "*"
    cors_autenticado = cabeceras.get("access-control-allow-credentials", "").strip().lower() == "true"
    tecnologia = cabeceras.get("x-powered-by", "")[:80]
    cache = cabeceras.get("cache-control", "")[:80]
    sin_no_store = "no-store" not in cache.lower()
    problemas: list[str] = []
    if cors_abierto:
        problemas.append("CORS permite cualquier origen")
    if cors_autenticado:
        problemas.append("CORS admite envío autenticado")
    if tecnologia:
        problemas.append("expone cabecera de tecnología")
    if sin_no_store:
        problemas.append("no declara Cache-Control: no-store")
    datos = {
        "ruta": ruta,
        "estado_http": respuesta.estado,
        "cors_origen": origen,
        "cors_autenticado": cors_autenticado,
        "tecnologia": tecnologia,
        "cache_control": cache,
        "problemas": problemas,
    }
    metricas.update({"cors_abierto": cors_abierto, "tecnologia_expuesta": bool(tecnologia),
                     "sin_no_store": sin_no_store})
    if not problemas:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="Configuración observable de la API sin hallazgos en la práctica.",
                metricas=metricas,
            ),
            datos,
        )
    observacion = "Configuración observable de la API: " + "; ".join(problemas) + "."
    severidad = Severidad.MEDIA if (cors_abierto and cors_autenticado) else Severidad.BAJA
    identificador = "hallazgo-" + hash_obj(
        ["api.configuracion", ctx.activo.id, ruta, problemas]
    )[:12]
    hallazgo = Hallazgo(
        id=identificador,
        titulo="Configuración insegura de API",
        severidad=severidad,
        estado=EstadoHallazgo.CANDIDATO,
        activo=ctx.activo.id,
        unidad="API-02",
        hipotesis="La API expone configuración de CORS, caché o tecnología más permisiva de lo necesario.",
        observacion=observacion,
        confianza="alta",
        recomendacion="Restringir CORS a orígenes de confianza, declarar Cache-Control: no-store y ocultar tecnología.",
        propietario=ctx.activo.propietario,
        metadatos={"ruta": ruta, "problemas": problemas, "cors_origen": origen,
                   "estado_http": 200},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen=observacion,
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
