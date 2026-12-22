"""Adaptador `codigo.iac`: revisa infraestructura como código, contenedores y CI."""
from __future__ import annotations

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica, salida_sin_datos

RUTA = "/lab/exportaciones/codigo"


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    iac = exportacion.get("iac")
    if (not isinstance(iac, list) or not iac
            or not all(isinstance(i, dict) and isinstance(i.get("ruta"), str) for i in iac)):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de código no declara infraestructura como código revisable.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "iac_invalida"},
        )
    problemas: list[dict[str, str]] = []
    for elemento in iac:
        ruta_iac = elemento["ruta"][:128]
        if elemento.get("publico") is True:
            problemas.append({"ruta": ruta_iac, "problema": "recurso público"})
        if elemento.get("cifrado") is False:
            problemas.append({"ruta": ruta_iac, "problema": "cifrado ausente"})
        if elemento.get("usuario_root") is True:
            problemas.append({"ruta": ruta_iac, "problema": "contenedor ejecuta como root"})
        if elemento.get("accion_sin_fijar") is True:
            problemas.append({"ruta": ruta_iac, "problema": "acción CI sin fijar por digest"})
        if elemento.get("permisos") == "write-all":
            problemas.append({"ruta": ruta_iac, "problema": "permisos CI write-all"})
    datos = base | {"elementos": len(iac), "problemas": problemas[:32]}
    metricas = {"elementos": len(iac), "problemas": len(problemas), "peticiones": 1}
    if not problemas:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="La infraestructura como código revisada no presenta problemas declarados.",
                metricas=metricas,
            ),
            datos,
        )
    resumen = "Problemas de IaC/CI: " + "; ".join(
        f"{p['ruta']} ({p['problema']})" for p in problemas[:8]
    ) + "."
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="codigo.iac",
        clave=[ruta, problemas],
        titulo="Infraestructura como código o CI con configuración insegura",
        severidad=Severidad.ALTA,
        unidad="CI-01",
        hipotesis="La definición de infraestructura o pipeline permite exposición, root o permisos excesivos.",
        observacion=resumen,
        recomendacion="Cerrar recursos, cifrar, usar usuario no root, fijar acciones por digest y aplicar mínimo privilegio.",
        metadatos={"ruta": ruta, "problemas": problemas[:32]},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen=resumen[:512],
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
