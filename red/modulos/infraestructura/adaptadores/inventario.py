"""Adaptador `infra.inventario`: normaliza hosts, rangos y servicios declarados."""
from __future__ import annotations

from ....modelo import Resultado
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion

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
    hosts = exportacion.get("hosts")
    rangos = exportacion.get("rangos")
    servicios = exportacion.get("servicios")
    if (not isinstance(hosts, list) or not isinstance(rangos, list)
            or not isinstance(servicios, list)
            or not all(isinstance(h, str) for h in hosts)
            or not all(isinstance(r, str) for r in rangos)):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de infraestructura está incompleta.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "exportacion_invalida"},
        )
    datos = base | {
        "hosts": hosts[:32],
        "rangos": rangos[:32],
        "servicios": len(servicios),
        "dominios": len(exportacion.get("dns", {}).get("registros", []))
        if isinstance(exportacion.get("dns"), dict) else 0,
    }
    return Salida(
        Resultado(
            estado="ok",
            resumen="Inventario de infraestructura normalizado desde la exportación autorizada.",
            metricas={"hosts": len(hosts), "servicios": len(servicios), "peticiones": 1},
        ),
        datos,
    )
