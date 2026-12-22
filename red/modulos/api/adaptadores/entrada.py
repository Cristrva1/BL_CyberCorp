"""Adaptador `api.entrada`: asignación masiva de rol privilegiado con identidad sintética."""
from __future__ import annotations

import http.client

from cyber.base import hash_obj
from ....modelo import EstadoHallazgo, Hallazgo, Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...comun import (
    cabecera_identidad,
    como_json,
    identidad_sintetica,
    resolver_objetivo,
    solicitar,
    validar_ruta,
)


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    host, puerto, _ = resolver_objetivo(ctx.activo, ctx.cfg)
    parametros = ctx.solicitud.parametros
    ruta = validar_ruta(ctx.activo, parametros.get("ruta", "/api/entrada"))
    identidad = identidad_sintetica(parametros)
    cabecera = cabecera_identidad(ctx.activo)
    cuerpo = {"nombre": "cc-red", "rol": "admin"}
    try:
        respuesta = solicitar(
            ctx, host, puerto, "POST", ruta, cuerpo=cuerpo,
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
    datos: dict[str, object] = {
        "ruta": ruta, "identidad": identidad, "estado_http": respuesta.estado,
        "rol_observado": "",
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
    observado = como_json(respuesta)
    if observado is None or not isinstance(observado.get("rol"), str):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La respuesta no permite observar el rol aplicado.",
                metricas=metricas,
            ),
            datos,
        )
    rol = observado["rol"][:32]
    datos["rol_observado"] = rol
    metricas["rol_privilegiado"] = rol == "admin"
    if rol == "admin":
        identificador = "hallazgo-" + hash_obj(
            ["api.entrada", ctx.activo.id, ruta, identidad, rol]
        )[:12]
        hallazgo = Hallazgo(
            id=identificador,
            titulo="Asignación masiva de rol privilegiado en API",
            severidad=Severidad.ALTA,
            estado=EstadoHallazgo.CANDIDATO,
            activo=ctx.activo.id,
            unidad="API-04",
            hipotesis="La API acepta campos no editables del cliente y los aplica al recurso del usuario.",
            observacion=(
                f"La identidad sintética {identidad} envió el campo rol=admin y la API "
                f"respondió con rol={rol} en {ruta}."
            ),
            confianza="alta",
            recomendacion="Definir una lista blanca de campos editables y asignar roles solo en el servidor.",
            propietario=ctx.activo.propietario,
            metadatos={"ruta": ruta, "identidad": identidad, "rol_observado": rol,
                       "estado_http": 200},
        )
        return Salida(
            Resultado(
                estado="hallazgo",
                resumen="La API aceptó un rol privilegiado enviado por el cliente.",
                hallazgos=(hallazgo,),
                metricas=metricas,
            ),
            datos,
        )
    return Salida(
        Resultado(
            estado="sin_hallazgo",
            resumen="La API ignoró el campo de rol privilegiado enviado por el cliente.",
            metricas=metricas,
        ),
        datos,
    )
