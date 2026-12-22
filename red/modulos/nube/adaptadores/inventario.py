"""Adaptador `nube.inventario`: normaliza cuentas y recursos de la exportación sintética."""
from __future__ import annotations

from ....modelo import Resultado
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, salida_sin_datos

RUTA = "/lab/exportaciones/nube"


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    cuentas = exportacion.get("cuentas")
    recursos = exportacion.get("recursos")
    if (not isinstance(cuentas, list) or not cuentas
            or not isinstance(recursos, list)
            or not all(isinstance(c, dict) and isinstance(c.get("id"), str) for c in cuentas)
            or not all(isinstance(r, dict) and isinstance(r.get("tipo"), str)
                       and isinstance(r.get("nombre"), str) for r in recursos)):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de nube no declara cuentas y recursos revisables.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "exportacion_invalida"},
        )
    por_tipo: dict[str, int] = {}
    for recurso in recursos:
        tipo = recurso["tipo"][:32]
        por_tipo[tipo] = por_tipo.get(tipo, 0) + 1
    datos = base | {
        "proveedor": str(exportacion.get("proveedor", ""))[:64],
        "cuentas": [c["id"][:64] for c in cuentas][:32],
        "recursos": len(recursos),
        "por_tipo": por_tipo,
    }
    return Salida(
        Resultado(
            estado="ok",
            resumen="Inventario de nube normalizado desde la exportación autorizada.",
            metricas={"cuentas": len(cuentas), "recursos": len(recursos), "peticiones": 1},
        ),
        datos,
    )
