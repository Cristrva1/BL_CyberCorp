"""Adaptador de ejemplo `web.cabeceras` para el portal sintético local."""
from __future__ import annotations

import http.client

from cyber.base import hash_obj
from ....modelo import EstadoHallazgo, Hallazgo, Resultado, Severidad
from ...comun import resolver_objetivo, validar_ruta
from ....nucleo.contratos import ContextoEjecucion, Salida

CABECERAS_SEGURIDAD = (
    "content-security-policy",
    "x-content-type-options",
    "x-frame-options",
    "referrer-policy",
    "permissions-policy",
)
MAX_CUERPO = 65536


def _atributos_sesion(valor: str) -> dict[str, object]:
    """Resume atributos de cookie sin conservar su valor."""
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


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    host, puerto, _ = resolver_objetivo(ctx.activo, ctx.cfg)
    ruta = validar_ruta(ctx.activo, ctx.solicitud.parametros.get("ruta", "/portal"))
    ctx.comprobar_parada()
    conexion = http.client.HTTPConnection(host, puerto, timeout=ctx.timeout_segundos)
    try:
        conexion.request("GET", ruta, headers={
            "User-Agent": "CyberCorp-Red-Lab/1.0",
            "Accept": "text/html",
        })
        respuesta = conexion.getresponse()
        respuesta.read(MAX_CUERPO + 1)
        cabeceras: dict[str, str] = {}
        for nombre, valor in respuesta.getheaders():
            cabeceras.setdefault(nombre.lower(), valor)
    except (OSError, http.client.HTTPException) as error:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="No se pudo contactar el objetivo de laboratorio.",
                metricas={"ruta": ruta, "error": type(error).__name__},
            ),
            {"ruta": ruta, "error": type(error).__name__},
        )
    finally:
        conexion.close()

    faltantes = [nombre for nombre in CABECERAS_SEGURIDAD if nombre not in cabeceras]
    sesion = _atributos_sesion(cabeceras.get("set-cookie", ""))
    datos = {
        "ruta": ruta,
        "estado_http": respuesta.status,
        "cabeceras_seguridad": {
            nombre: cabeceras.get(nombre, "")[:160] for nombre in CABECERAS_SEGURIDAD
        },
        "faltantes": faltantes,
        "sesion": sesion,
        "servidor": cabeceras.get("server", "")[:80],
        "tecnologia": cabeceras.get("x-powered-by", "")[:80],
    }
    metricas = {
        "estado_http": respuesta.status,
        "faltantes": len(faltantes),
        "revisadas": len(CABECERAS_SEGURIDAD),
    }
    if respuesta.status != 200:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen=f"El objetivo respondió con estado HTTP {respuesta.status}.",
                metricas=metricas,
            ),
            datos,
        )
    if not faltantes:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen=f"Cabeceras de seguridad presentes en {ruta}.",
                metricas=metricas,
            ),
            datos,
        )

    atributos_incompletos = bool(sesion["presente"]) and not (
        sesion["http_only"] and sesion["secure"] and bool(sesion["same_site"])
    )
    observacion = f"Faltan cabeceras de seguridad: {', '.join(faltantes)}."
    if atributos_incompletos:
        observacion += " La cookie de sesión no declara todos los atributos recomendados."
    criticas = {"content-security-policy", "x-frame-options", "x-content-type-options"}
    severidad = Severidad.MEDIA if criticas & set(faltantes) else Severidad.BAJA
    identificador = "hallazgo-" + hash_obj(
        ["web.cabeceras", ctx.activo.id, ruta, faltantes]
    )[:12]
    hallazgo = Hallazgo(
        id=identificador,
        titulo="Cabeceras de seguridad incompletas en interfaz web",
        severidad=severidad,
        estado=EstadoHallazgo.CANDIDATO,
        activo=ctx.activo.id,
        unidad="WEB-02",
        hipotesis="La interfaz web no declara controles de cabecera esperados para el navegador.",
        observacion=observacion,
        confianza="alta",
        recomendacion="Configurar las cabeceras de seguridad ausentes y los atributos de cookie recomendados.",
        propietario=ctx.activo.propietario,
        metadatos={"faltantes": faltantes, "ruta": ruta, "estado_http": respuesta.status},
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
