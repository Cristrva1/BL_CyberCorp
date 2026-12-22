"""Adaptador `identidad.permisos`: analiza comodines y rutas de escalamiento."""
from __future__ import annotations

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica, salida_sin_datos

RUTA = "/lab/exportaciones/identidad"


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    permisos = exportacion.get("permisos")
    roles = exportacion.get("roles")
    if (not isinstance(permisos, dict) or not isinstance(roles, list) or not roles
            or not isinstance(permisos.get("wildcard"), bool)
            or not isinstance(permisos.get("rutas_escalamiento"), list)
            or not all(isinstance(r, list) and len(r) == 2
                       and all(isinstance(p, str) for p in r)
                       for r in permisos["rutas_escalamiento"])
            or not all(isinstance(rol, dict) and isinstance(rol.get("nombre"), str)
                       and isinstance(rol.get("permisos"), list)
                       and all(isinstance(p, str) for p in rol["permisos"]) for rol in roles)):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de identidad no declara permisos revisables.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "permisos_invalidos"},
        )
    problemas: list[str] = []
    if permisos["wildcard"]:
        problemas.append("permisos comodín en la matriz")
    for origen, destino in permisos["rutas_escalamiento"]:
        problemas.append(f"ruta de escalamiento: {origen[:32]} -> {destino[:32]}")
    for rol in roles:
        if any(p == "*" or p.startswith("*") for p in rol["permisos"]):
            problemas.append(f"rol con permisos comodín: {rol['nombre'][:32]}")
    datos = base | {
        "roles": len(roles),
        "rutas_escalamiento": len(permisos["rutas_escalamiento"]),
        "wildcard": permisos["wildcard"],
        "problemas": problemas,
    }
    metricas = {"roles": len(roles), "problemas": len(problemas), "peticiones": 1}
    if not problemas:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="La matriz de permisos no muestra comodines ni rutas de escalamiento.",
                metricas=metricas,
            ),
            datos,
        )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="identidad.permisos",
        clave=[ruta, problemas],
        titulo="Rutas de escalamiento o permisos comodín en identidad",
        severidad=Severidad.ALTA,
        unidad="IAM-01",
        hipotesis="Un rol de menor privilegio puede alcanzar permisos administrativos.",
        observacion="Problemas de permisos: " + "; ".join(problemas) + ".",
        recomendacion="Aplicar mínimo privilegio, eliminar comodines y romper rutas de escalamiento entre roles.",
        metadatos={"ruta": ruta, "problemas": problemas},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Problemas de permisos: " + "; ".join(problemas) + ".",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
