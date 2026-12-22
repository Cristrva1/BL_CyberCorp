"""Adaptador `identidad.flujos`: revisa flujos OAuth/OIDC/SAML sintéticos."""
from __future__ import annotations

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica, salida_sin_datos

RUTA = "/lab/exportaciones/identidad"
PROTOCOLOS = {"oauth", "oidc", "saml"}


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    flujos = exportacion.get("flujos")
    if (not isinstance(flujos, list) or not flujos
            or not all(isinstance(f, dict) and isinstance(f.get("protocolo"), str)
                       and f["protocolo"].lower() in PROTOCOLOS for f in flujos)):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de identidad no declara flujos revisables.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "flujos_invalidos"},
        )
    problemas: list[str] = []
    for flujo in flujos:
        protocolo = flujo["protocolo"].lower()
        etiqueta = protocolo
        if protocolo in ("oauth", "oidc"):
            if flujo.get("redirect_uri") == "*" or not isinstance(flujo.get("redirect_uri"), str):
                problemas.append(f"{etiqueta}: redirect_uri comodín")
            elif not flujo["redirect_uri"].startswith("http://127.0.0.1") and not flujo["redirect_uri"].startswith("https://"):
                problemas.append(f"{etiqueta}: redirect_uri no confiable")
            if flujo.get("pkce") is not True:
                problemas.append(f"{etiqueta}: PKCE ausente")
            if flujo.get("state") is not True:
                problemas.append(f"{etiqueta}: state ausente")
            if flujo.get("firma") is not True:
                problemas.append(f"{etiqueta}: firma ausente")
        else:
            if flujo.get("firma") is not True:
                problemas.append("saml: firma ausente")
            if flujo.get("audiencia") == "*" or not isinstance(flujo.get("audiencia"), str):
                problemas.append("saml: audiencia comodín")
            expiracion = flujo.get("expiracion_min")
            if type(expiracion) is not int or not 1 <= expiracion <= 60:
                problemas.append("saml: expiración no acotada")
    datos = base | {"flujos": len(flujos), "protocolos": sorted({f["protocolo"].lower() for f in flujos}),
                    "problemas": problemas}
    metricas = {"flujos": len(flujos), "problemas": len(problemas), "peticiones": 1}
    if not problemas:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="Los flujos declarados aplican redirect, PKCE, state y firma.",
                metricas=metricas,
            ),
            datos,
        )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="identidad.flujos",
        clave=[ruta, problemas],
        titulo="Flujos de federación con controles insuficientes",
        severidad=Severidad.ALTA,
        unidad="INT-01",
        hipotesis="Un flujo OAuth, OIDC o SAML acepta redirecciones, audiencia o firmas no verificadas.",
        observacion="Problemas en flujos: " + "; ".join(problemas) + ".",
        recomendacion="Exigir PKCE y state, restringir redirect_uri y audiencia, y verificar firmas y expiración.",
        metadatos={"ruta": ruta, "problemas": problemas},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Problemas en flujos: " + "; ".join(problemas) + ".",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
