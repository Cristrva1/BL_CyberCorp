"""Adaptador `nube.exposicion`: detecta recursos públicos en la exportación sintética."""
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
    recursos = exportacion.get("recursos")
    if (not isinstance(recursos, list) or not recursos
            or not all(isinstance(r, dict) and isinstance(r.get("tipo"), str)
                       and isinstance(r.get("nombre"), str) for r in recursos)):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de nube no declara recursos revisables.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "recursos_invalidos"},
        )
    publicos = [
        {"tipo": r["tipo"][:32], "nombre": r["nombre"][:64],
         "cifrado": r.get("cifrado") is True}
        for r in recursos if r.get("publico") is True
    ]
    datos = base | {"revisados": len(recursos), "publicos": publicos}
    metricas = {"revisados": len(recursos), "publicos": len(publicos), "peticiones": 1}
    if not publicos:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="No se declaran recursos de nube expuestos públicamente.",
                metricas=metricas,
            ),
            datos,
        )
    listado = ", ".join(f"{r['tipo']}/{r['nombre']}" for r in publicos)
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="nube.exposicion",
        clave=[ruta, publicos],
        titulo="Recurso de nube expuesto públicamente",
        severidad=Severidad.ALTA,
        unidad="CLD-01",
        hipotesis="La configuración de nube expone recursos que deberían permanecer privados.",
        observacion=f"Recursos públicos declarados: {listado}.",
        recomendacion="Restringir el acceso público, aplicar políticas de bucket privado y revisar la red del recurso.",
        metadatos={"ruta": ruta, "publicos": publicos},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen=f"Recursos públicos declarados: {listado}.",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
