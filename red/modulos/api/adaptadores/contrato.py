"""Adaptador `api.contrato`: lectura del contrato OpenAPI declarado por el propietario."""
from __future__ import annotations

import http.client

from cyber.base import hash_obj
from ....modelo import EstadoHallazgo, Hallazgo, Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...comun import como_json, resolver_objetivo, solicitar, validar_ruta


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    host, puerto, _ = resolver_objetivo(ctx.activo, ctx.cfg)
    ruta = validar_ruta(ctx.activo, ctx.solicitud.parametros.get("ruta", "/api/contrato"))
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
    datos: dict[str, object] = {
        "ruta": ruta, "estado_http": respuesta.estado, "version": "",
        "rutas": 0, "esquemas_seguridad": [], "seguridad_global": False,
    }
    metricas = {"estado_http": respuesta.estado, "peticiones": 1}
    if respuesta.estado != 200:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen=f"El contrato respondió con estado HTTP {respuesta.estado}.",
                metricas=metricas,
            ),
            datos,
        )
    documento = como_json(respuesta)
    if documento is None:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="El contrato no es un objeto JSON válido.",
                metricas=metricas,
            ),
            datos,
        )
    version = documento.get("openapi", documento.get("swagger"))
    rutas = documento.get("paths")
    if not isinstance(version, str) or not isinstance(rutas, dict):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="El documento no declara versión OpenAPI ni rutas.",
                metricas=metricas,
            ),
            datos,
        )
    componentes = documento.get("components")
    esquemas = (componentes.get("securitySchemes")
                if isinstance(componentes, dict) else None)
    nombres = sorted(str(k)[:40] for k in esquemas)[:10] if isinstance(esquemas, dict) else []
    seguridad_global = isinstance(documento.get("security"), list) and bool(documento["security"])
    datos.update({
        "version": version[:16],
        "rutas": len(rutas),
        "esquemas_seguridad": nombres,
        "seguridad_global": seguridad_global,
    })
    metricas.update({"rutas": len(rutas), "esquemas_seguridad": len(nombres),
                     "seguridad_global": seguridad_global})
    if nombres or seguridad_global:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="El contrato declara mecanismos de seguridad para la API.",
                metricas=metricas,
            ),
            datos,
        )
    identificador = "hallazgo-" + hash_obj(
        ["api.contrato", ctx.activo.id, ruta, version[:16], len(rutas)]
    )[:12]
    hallazgo = Hallazgo(
        id=identificador,
        titulo="Contrato OpenAPI sin esquema de seguridad declarado",
        severidad=Severidad.BAJA,
        estado=EstadoHallazgo.CANDIDATO,
        activo=ctx.activo.id,
        unidad="API-03",
        hipotesis="El contrato no documenta cómo se autentican ni autorizan las operaciones.",
        observacion=(
            f"El documento {version[:16]} declara {len(rutas)} rutas pero ningún "
            "securityScheme ni requisito de seguridad global."
        ),
        confianza="alta",
        recomendacion="Declarar securitySchemes y los requisitos de seguridad por operación en el contrato.",
        propietario=ctx.activo.propietario,
        metadatos={"ruta": ruta, "version": version[:16], "rutas": len(rutas)},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="El contrato OpenAPI no declara mecanismos de seguridad.",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
