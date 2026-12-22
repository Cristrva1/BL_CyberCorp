"""Adaptador `nube.iam`: detecta roles con comodines o confianza excesiva."""
from __future__ import annotations

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica, salida_sin_datos

RUTA = "/lab/exportaciones/nube"


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    iam = exportacion.get("iam")
    roles = iam.get("roles") if isinstance(iam, dict) else None
    if (not isinstance(roles, list) or not roles
            or not all(isinstance(r, dict) and isinstance(r.get("nombre"), str)
                       and isinstance(r.get("permisos"), list)
                       and all(isinstance(p, str) for p in r["permisos"]) for r in roles)):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de nube no declara roles revisables.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "iam_invalido"},
        )
    problemas: list[str] = []
    for rol in roles:
        nombre = rol["nombre"][:32]
        if any(p == "*" or p.startswith("*") for p in rol["permisos"]):
            problemas.append(f"rol con permisos comodín: {nombre}")
        if rol.get("confiable") is False:
            problemas.append(f"rol con confianza excesiva: {nombre}")
    datos = base | {"roles": len(roles), "problemas": problemas}
    metricas = {"roles": len(roles), "problemas": len(problemas), "peticiones": 1}
    if not problemas:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="Los roles de nube no declaran comodines ni confianza excesiva.",
                metricas=metricas,
            ),
            datos,
        )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="nube.iam",
        clave=[ruta, problemas],
        titulo="Permisos de nube excesivos o con confianza amplia",
        severidad=Severidad.ALTA,
        unidad="IAM-01",
        hipotesis="Un rol de nube concede privilegios comodín o confía en identidades no verificadas.",
        observacion="Problemas de IAM en nube: " + "; ".join(problemas) + ".",
        recomendacion="Aplicar mínimo privilegio, acotar permisos y limitar la confianza de cada rol.",
        metadatos={"ruta": ruta, "problemas": problemas},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Problemas de IAM en nube: " + "; ".join(problemas) + ".",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
