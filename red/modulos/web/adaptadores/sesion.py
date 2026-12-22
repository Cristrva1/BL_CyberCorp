"""Adaptador `web.sesion`: atributos y rotación del identificador de sesión sintético."""
from __future__ import annotations

import http.client

from cyber.base import hash_obj
from ....modelo import EstadoHallazgo, Hallazgo, Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...comun import resolver_objetivo, solicitar, validar_ruta


def _atributos(valor: str) -> dict[str, object]:
    """Resume atributos de la sesión sintética sin conservar su valor."""
    if not valor:
        return {"presente": False, "http_only": False, "secure": False, "same_site": ""}
    partes = [p.strip() for p in valor.split(";") if p.strip()]
    atributos = [p.lower() for p in partes[1:]]
    same_site = ""
    for parte in partes[1:]:
        if parte.lower().startswith("samesite="):
            same_site = parte.split("=", 1)[1].strip()[:20]
            break
    return {
        "presente": True,
        "http_only": "httponly" in atributos,
        "secure": "secure" in atributos,
        "same_site": same_site,
    }


def _valor_sesion(valor: str) -> str:
    primera = valor.split(";", 1)[0]
    if "=" not in primera:
        return ""
    return primera.split("=", 1)[1].strip()


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    host, puerto, _ = resolver_objetivo(ctx.activo, ctx.cfg)
    ruta = validar_ruta(ctx.activo, ctx.solicitud.parametros.get("ruta", "/portal/sesion"))
    try:
        primera = solicitar(ctx, host, puerto, "GET", ruta, cabeceras={"Accept": "text/html"})
        if primera.estado != 200:
            return Salida(
                Resultado(
                    estado="sin_datos",
                    resumen=f"El objetivo respondió con estado HTTP {primera.estado}.",
                    metricas={"ruta": ruta, "estado_http": primera.estado, "peticiones": 1},
                ),
                {"ruta": ruta, "estado_http": primera.estado},
            )
        ctx.peticion()
        segunda = solicitar(ctx, host, puerto, "GET", ruta, cabeceras={"Accept": "text/html"})
    except (OSError, http.client.HTTPException, ValueError) as error:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="No se pudo contactar el objetivo de laboratorio.",
                metricas={"ruta": ruta, "error": type(error).__name__},
            ),
            {"ruta": ruta, "error": type(error).__name__},
        )

    cabecera_primera = primera.cabeceras.get("set-cookie", "")
    cabecera_segunda = segunda.cabeceras.get("set-cookie", "")
    atributos = _atributos(cabecera_primera)
    valor_primero = _valor_sesion(cabecera_primera)
    valor_segundo = _valor_sesion(cabecera_segunda)
    rota = bool(valor_primero and valor_segundo and valor_primero != valor_segundo)
    datos = {
        "ruta": ruta,
        "estado_http": primera.estado,
        "estado_segundo": segunda.estado,
        "sesion_presente": atributos["presente"],
        "rota": rota,
        "atributos": {
            "http_only": atributos["http_only"],
            "secure": atributos["secure"],
            "same_site": atributos["same_site"],
        },
    }
    completos = bool(
        atributos["http_only"] and atributos["secure"] and atributos["same_site"]
    )
    metricas = {"estado_http": primera.estado, "rota": rota,
                "atributos_completos": completos, "peticiones": 2}
    if not atributos["presente"] or segunda.estado != 200:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="El objetivo no permitió observar el ciclo de sesión sintético.",
                metricas=metricas,
            ),
            datos,
        )

    debilidades: list[str] = []
    if not rota:
        debilidades.append("el identificador de sesión no rota entre inicios")
    if not atributos["http_only"]:
        debilidades.append("falta el atributo HttpOnly")
    if not atributos["secure"]:
        debilidades.append("falta el atributo Secure")
    if not atributos["same_site"]:
        debilidades.append("falta el atributo SameSite")
    if not debilidades:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="La sesión rota su identificador y declara los atributos recomendados.",
                metricas=metricas,
            ),
            datos,
        )

    observacion = "Debilidades de sesión observadas: " + "; ".join(debilidades) + "."
    severidad = Severidad.MEDIA if (
        not rota or (not atributos["http_only"] and not atributos["secure"])
    ) else Severidad.BAJA
    identificador = "hallazgo-" + hash_obj(
        ["web.sesion", ctx.activo.id, ruta, rota, atributos]
    )[:12]
    hallazgo = Hallazgo(
        id=identificador,
        titulo="Sesión débil: identificador fijo o atributos incompletos",
        severidad=severidad,
        estado=EstadoHallazgo.CANDIDATO,
        activo=ctx.activo.id,
        unidad="WEB-01",
        hipotesis="La sesión sintética no renueva su identificador o no declara atributos de protección del navegador.",
        observacion=observacion,
        confianza="alta",
        recomendacion="Rotar el identificador de sesión al autenticar y declarar HttpOnly, Secure y SameSite.",
        propietario=ctx.activo.propietario,
        metadatos={
            "ruta": ruta,
            "rota": rota,
            "http_only": atributos["http_only"],
            "secure": atributos["secure"],
            "same_site": atributos["same_site"],
        },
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
