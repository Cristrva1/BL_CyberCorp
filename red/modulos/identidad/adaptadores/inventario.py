"""Adaptador `identidad.inventario`: normaliza usuarios, grupos, roles y cuentas de servicio."""
from __future__ import annotations

from ....modelo import Resultado
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, salida_sin_datos

RUTA = "/lab/exportaciones/identidad"


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    usuarios = exportacion.get("usuarios")
    grupos = exportacion.get("grupos")
    roles = exportacion.get("roles")
    servicio = exportacion.get("cuentas_servicio")
    if (not isinstance(usuarios, list) or not usuarios
            or not isinstance(grupos, list) or not all(isinstance(g, str) for g in grupos)
            or not isinstance(roles, list) or not roles
            or not isinstance(servicio, list)
            or not all(isinstance(u, dict) and isinstance(u.get("id"), str) for u in usuarios)
            or not all(isinstance(r, dict) and isinstance(r.get("nombre"), str) for r in roles)
            or not all(isinstance(s, dict) and isinstance(s.get("id"), str) for s in servicio)):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de identidad no declara inventario revisable.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "exportacion_invalida"},
        )
    datos = base | {
        "usuarios": [u["id"][:32] for u in usuarios][:32],
        "grupos": [g[:32] for g in grupos][:32],
        "roles": [r["nombre"][:32] for r in roles][:32],
        "cuentas_servicio": [s["id"][:32] for s in servicio][:32],
    }
    return Salida(
        Resultado(
            estado="ok",
            resumen="Inventario de identidad normalizado desde la exportación autorizada.",
            metricas={
                "usuarios": len(usuarios), "roles": len(roles),
                "cuentas_servicio": len(servicio), "peticiones": 1,
            },
        ),
        datos,
    )
