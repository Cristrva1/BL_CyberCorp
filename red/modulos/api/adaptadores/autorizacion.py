"""Adaptador de ejemplo `api.autorizacion` para la API sintética local.

Comprueba acceso cruzado con dos identidades sintéticas. No usa credenciales
reales ni datos personales; la aprobación humana la exige el guardián y el Motor.
"""
from __future__ import annotations

import http.client
import json
import re

from cyber.base import hash_obj
from ....modelo import EstadoHallazgo, Hallazgo, Resultado, Severidad
from ...comun import cabecera_identidad, resolver_objetivo, validar_ruta
from ....nucleo.contratos import AccionBloqueada, ContextoEjecucion, Salida

IDENTIDAD = re.compile(r"[a-z0-9_-]{1,32}")
MAX_CUERPO = 65536


def _solicitar(ctx: ContextoEjecucion, host: str, puerto: int, ruta: str,
               cabecera: str, identidad: str) -> tuple[int, dict | None]:
    conexion = http.client.HTTPConnection(host, puerto, timeout=ctx.timeout_segundos)
    try:
        ctx.comprobar_parada()
        conexion.request("GET", ruta, headers={
            "User-Agent": "CyberCorp-Red-Lab/1.0",
            "Accept": "application/json",
            cabecera: identidad,
        })
        respuesta = conexion.getresponse()
        cuerpo = respuesta.read(MAX_CUERPO + 1)
        if len(cuerpo) > MAX_CUERPO:
            raise ValueError("Respuesta demasiado grande.")
        try:
            datos = json.loads(cuerpo.decode("utf-8")) if cuerpo else None
        except (UnicodeDecodeError, json.JSONDecodeError):
            datos = None
        return respuesta.status, datos if isinstance(datos, dict) else None
    finally:
        conexion.close()


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    host, puerto, _ = resolver_objetivo(ctx.activo, ctx.cfg)
    parametros = ctx.solicitud.parametros
    identidad = parametros.get("identidad", "alfa")
    if not isinstance(identidad, str) or not IDENTIDAD.fullmatch(identidad):
        raise AccionBloqueada("Identidad sintética inválida.")
    ruta_propia = validar_ruta(ctx.activo, parametros.get("ruta_propia", "/api/notas/alfa"))
    ruta_ajena = validar_ruta(ctx.activo, parametros.get("ruta", "/api/notas/beta"))
    if ruta_propia == ruta_ajena:
        raise AccionBloqueada("La ruta propia y la ajena deben ser distintas.")
    cabecera = cabecera_identidad(ctx.activo)

    try:
        estado_propio, cuerpo_propio = _solicitar(
            ctx, host, puerto, ruta_propia, cabecera, identidad
        )
    except (OSError, http.client.HTTPException, ValueError) as error:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="No se pudo contactar el objetivo de laboratorio.",
                metricas={"error": type(error).__name__},
            ),
            {"ruta_propia": ruta_propia, "ruta_ajena": ruta_ajena,
             "identidad": identidad, "error": type(error).__name__},
        )

    datos = {
        "ruta_propia": ruta_propia,
        "ruta_ajena": ruta_ajena,
        "identidad": identidad,
        "estado_propio": estado_propio,
        "estado_ajeno": None,
        "propietario_observado": "",
        "control_positivo": False,
    }
    propietario_propio = cuerpo_propio.get("propietario") if cuerpo_propio else None
    if estado_propio != 200 or propietario_propio != identidad:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="El control positivo no permite validar la autorización.",
                metricas={"estado_propio": estado_propio, "peticiones": 1},
            ),
            datos,
        )
    datos["control_positivo"] = True

    try:
        # Segunda petición: consume un cupo de tasa adicional y revisa la parada.
        ctx.peticion()
        estado_ajeno, cuerpo_ajeno = _solicitar(
            ctx, host, puerto, ruta_ajena, cabecera, identidad
        )
    except (OSError, http.client.HTTPException, ValueError) as error:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="No se pudo completar la petición de control de acceso.",
                metricas={"error": type(error).__name__, "peticiones": 2},
            ),
            datos | {"error": type(error).__name__},
        )
    datos["estado_ajeno"] = estado_ajeno
    propietario_ajeno = cuerpo_ajeno.get("propietario") if cuerpo_ajeno else None
    if isinstance(propietario_ajeno, str):
        datos["propietario_observado"] = propietario_ajeno[:64]

    metricas = {"estado_propio": estado_propio, "estado_ajeno": estado_ajeno, "peticiones": 2}
    if estado_ajeno == 200 and propietario_ajeno and propietario_ajeno != identidad:
        identificador = "hallazgo-" + hash_obj(
            ["api.autorizacion", ctx.activo.id, ruta_ajena, identidad, propietario_ajeno]
        )[:12]
        hallazgo = Hallazgo(
            id=identificador,
            titulo="Acceso cruzado a objeto de otro usuario en API",
            severidad=Severidad.ALTA,
            estado=EstadoHallazgo.CANDIDATO,
            activo=ctx.activo.id,
            unidad="API-01",
            hipotesis="La API confía en el identificador de objeto sin comprobar la propiedad con la identidad autenticada.",
            observacion=(
                f"La identidad sintética {identidad} obtuvo HTTP 200 sobre un objeto "
                f"cuyo propietario es {propietario_ajeno}."
            ),
            confianza="alta",
            recomendacion="Comprobar autorización por objeto en el servidor antes de devolver o modificar el recurso.",
            propietario=ctx.activo.propietario,
            metadatos={
                "ruta_propia": ruta_propia,
                "ruta_ajena": ruta_ajena,
                "identidad": identidad,
                "propietario_observado": propietario_ajeno[:64],
                "estado_ajeno": estado_ajeno,
            },
        )
        return Salida(
            Resultado(
                estado="hallazgo",
                resumen="Acceso cruzado confirmado con identidades sintéticas en laboratorio.",
                hallazgos=(hallazgo,),
                metricas=metricas,
            ),
            datos,
        )
    if estado_ajeno in (401, 403, 404):
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="La API denegó el acceso al objeto ajeno en el control negativo.",
                metricas=metricas,
            ),
            datos,
        )
    return Salida(
        Resultado(
            estado="sin_datos",
            resumen="Respuesta inesperada del control de autorización.",
            metricas=metricas,
        ),
        datos,
    )
