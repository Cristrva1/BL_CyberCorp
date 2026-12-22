"""Adaptador `datos.respaldo`: contrasta respaldo, restauración aislada e integridad."""
from __future__ import annotations

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica, salida_sin_datos

RUTA = "/lab/exportaciones/datos"
DIAS_MAXIMOS = 30


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    respaldo = exportacion.get("respaldo")
    if (not isinstance(respaldo, dict)
            or not all(isinstance(respaldo.get(c), bool)
                       for c in ("verificado", "restauracion_aislada", "integridad", "filas_prueba_ok"))
            or type(respaldo.get("ultimo_dias")) is not int
            or not 0 <= respaldo["ultimo_dias"] <= 3650):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de datos no declara un respaldo verificable.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "respaldo_invalido"},
        )
    problemas: list[str] = []
    if not respaldo["verificado"]:
        problemas.append("respaldo no verificado")
    if not respaldo["restauracion_aislada"]:
        problemas.append("restauración no aislada")
    if not respaldo["integridad"]:
        problemas.append("integridad no verificada")
    if respaldo["ultimo_dias"] > DIAS_MAXIMOS:
        problemas.append(f"respaldo antiguo ({respaldo['ultimo_dias']} días)")
    if not respaldo["filas_prueba_ok"]:
        problemas.append("prueba de filas de práctica no superada")
    datos = base | {
        "verificado": respaldo["verificado"],
        "restauracion_aislada": respaldo["restauracion_aislada"],
        "integridad": respaldo["integridad"],
        "ultimo_dias": respaldo["ultimo_dias"],
        "filas_prueba_ok": respaldo["filas_prueba_ok"],
        "problemas": problemas,
    }
    metricas = {"problemas": len(problemas), "peticiones": 1}
    if not problemas:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="El respaldo está vigente y la restauración aislada verificó integridad y filas de prueba.",
                metricas=metricas,
            ),
            datos,
        )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="datos.respaldo",
        clave=[ruta, problemas],
        titulo="Respaldo o restauración no verificables",
        severidad=Severidad.ALTA,
        unidad="REC-01",
        hipotesis="La organización no puede recuperar datos íntegros dentro del RTO/RPO acordado.",
        observacion="Problemas de respaldo: " + "; ".join(problemas) + ".",
        recomendacion="Verificar respaldos periódicamente, restaurar en entorno aislado y comprobar integridad y filas de prueba.",
        metadatos={"ruta": ruta, "problemas": problemas},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Problemas de respaldo: " + "; ".join(problemas) + ".",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
