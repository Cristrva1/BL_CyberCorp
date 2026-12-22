"""Adaptador `infra.dns`: revisa SPF, DKIM y DMARC en la exportación sintética."""
from __future__ import annotations

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica

RUTA = "/lab/exportaciones/infra"


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    if exportacion is None:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="No se pudo leer la exportación sintética de infraestructura.",
                metricas={"peticiones": 1},
            ),
            base,
        )
    dns = exportacion.get("dns")
    if not isinstance(dns, dict):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación no contiene registros DNS revisables.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "dns_invalido"},
        )
    faltantes: list[str] = []
    if not isinstance(dns.get("spf"), str) or not dns["spf"].strip():
        faltantes.append("spf")
    if dns.get("dkim") is not True:
        faltantes.append("dkim")
    if not isinstance(dns.get("dmarc"), str) or not dns["dmarc"].strip():
        faltantes.append("dmarc")
    registros = dns.get("registros") if isinstance(dns.get("registros"), list) else []
    datos = base | {"faltantes": faltantes, "registros": len(registros)}
    metricas = {"faltantes": len(faltantes), "revisados": 3, "peticiones": 1}
    if not faltantes:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="SPF, DKIM y DMARC están declarados en la exportación.",
                metricas=metricas,
            ),
            datos,
        )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="infra.dns",
        clave=[ruta, faltantes],
        titulo="Controles de correo incompletos en DNS",
        severidad=Severidad.MEDIA if "dmarc" in faltantes else Severidad.BAJA,
        unidad="INF-02",
        hipotesis="El dominio autorizado no declara todos los controles de autenticación de correo.",
        observacion=f"Faltan controles DNS de correo: {', '.join(faltantes)}.",
        recomendacion="Publicar SPF, DKIM y DMARC con política restrictiva y revisar su vigencia.",
        metadatos={"ruta": ruta, "faltantes": faltantes},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen=f"Faltan controles DNS de correo: {', '.join(faltantes)}.",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
