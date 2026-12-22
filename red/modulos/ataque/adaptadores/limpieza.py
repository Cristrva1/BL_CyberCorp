"""Adaptador `ataque.limpieza`: verifica y revierte artefactos sintéticos en laboratorio."""
from __future__ import annotations

import http.client
from typing import Any

from cyber.base import hash_obj
from ....modelo import (
    EstadoHallazgo,
    Hallazgo,
    Resultado,
    Severidad,
    TipoActivo,
)
from ....nucleo.contratos import AccionBloqueada, ContextoEjecucion, Salida
from ...comun import como_json, resolver_objetivo, solicitar, validar_ruta

RUTAS = {
    TipoActivo.WEB: ("/portal/lab/estado", "/portal/lab/limpiar"),
    TipoActivo.API: ("/api/lab/estado", "/api/lab/limpiar"),
}


def _booleano(valor: Any) -> bool:
    if valor is None or valor == "":
        return False
    if isinstance(valor, bool):
        return valor
    if isinstance(valor, str) and valor.strip().lower() in ("true", "1", "si", "sí"):
        return True
    if isinstance(valor, str) and valor.strip().lower() in ("false", "0", "no"):
        return False
    raise AccionBloqueada("Parámetro limpiar inválido.")


def _artefactos(ctx: ContextoEjecucion, host: str, puerto: int, ruta: str) -> int | None:
    respuesta = solicitar(
        ctx, host, puerto, "GET", ruta,
        cabeceras={"Accept": "application/json"},
    )
    if respuesta.estado != 200:
        return None
    cuerpo = como_json(respuesta)
    valor = cuerpo.get("artefactos") if cuerpo else None
    if type(valor) is not int or not 0 <= valor <= 100000:
        return None
    return valor


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    host, puerto, _ = resolver_objetivo(ctx.activo, ctx.cfg)
    parametros = ctx.solicitud.parametros
    defecto_estado, defecto_limpiar = RUTAS.get(
        ctx.activo.tipo,
        ("/portal/lab/estado", "/portal/lab/limpiar"),
    )
    ruta_estado = validar_ruta(
        ctx.activo, parametros.get("ruta_estado") or defecto_estado
    )
    ruta_limpiar = validar_ruta(
        ctx.activo, parametros.get("ruta_limpiar") or defecto_limpiar
    )
    limpiar = _booleano(parametros.get("limpiar"))
    datos: dict[str, Any] = {
        "ruta_estado": ruta_estado,
        "ruta_limpiar": ruta_limpiar,
        "limpiar_solicitado": limpiar,
        "artefactos_antes": None,
        "artefactos_despues": None,
        "limpiado": False,
        "revertido": False,
        "peticiones": 0,
    }
    peticiones = 0
    antes = 0
    try:
        peticiones += 1
        antes = _artefactos(ctx, host, puerto, ruta_estado)
        if antes is None:
            return Salida(
                Resultado(
                    estado="sin_datos",
                    resumen="El objetivo no informó del estado de artefactos sintéticos.",
                    metricas={"peticiones": peticiones},
                ),
                datos | {"error": "estado_no_disponible"},
            )
        datos["artefactos_antes"] = antes
        despues = antes
        if limpiar and antes > 0:
            peticiones += 1
            ctx.peticion()
            respuesta = solicitar(
                ctx, host, puerto, "POST", ruta_limpiar, cuerpo={},
                cabeceras={"Accept": "application/json"},
            )
            if respuesta.estado != 200:
                return Salida(
                    Resultado(
                        estado="sin_datos",
                        resumen="El objetivo rechazó la limpieza de artefactos sintéticos.",
                        metricas={"estado_limpieza": respuesta.estado,
                                  "peticiones": peticiones},
                    ),
                    datos | {"estado_limpieza": respuesta.estado},
                )
            datos["limpiado"] = True
            peticiones += 1
            ctx.peticion()
            verificado = _artefactos(ctx, host, puerto, ruta_estado)
            if verificado is None:
                return Salida(
                    Resultado(
                        estado="sin_datos",
                        resumen="No se pudo verificar el estado tras la limpieza.",
                        metricas={"peticiones": peticiones},
                    ),
                    datos | {"error": "verificacion_no_disponible"},
                )
            despues = verificado
    except (OSError, http.client.HTTPException, ValueError) as error:
        datos["peticiones"] = peticiones
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="No se pudo contactar el objetivo de laboratorio.",
                metricas={"error": type(error).__name__, "peticiones": peticiones},
            ),
            datos | {"error": type(error).__name__},
        )

    datos["artefactos_despues"] = despues
    datos["peticiones"] = peticiones
    metricas = {
        "artefactos_antes": antes,
        "artefactos_despues": despues,
        "limpiado": bool(datos["limpiado"]),
        "revertido": bool(antes > 0 and despues == 0),
        "peticiones": peticiones,
    }
    if antes == 0:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="Sin artefactos residuales de la prueba en el objetivo.",
                metricas=metricas,
            ),
            datos,
        )
    if despues == 0:
        datos["revertido"] = True
        metricas["revertido"] = True
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen=f"Artefactos sintéticos revertidos y verificados ({antes} -> 0).",
                metricas=metricas,
            ),
            datos,
        )

    if datos["limpiado"]:
        observacion = (
            f"La limpieza solicitada dejó {despues} artefacto(s) sintético(s) residual(es) "
            f"de {antes}."
        )
    else:
        observacion = (
            f"El objetivo conserva {antes} artefacto(s) sintético(s) sin revertir; "
            "ejecuta la limpieza controlada y verifica el resultado."
        )
    identificador = "hallazgo-" + hash_obj(
        ["ataque.limpieza", ctx.activo.id, ruta_estado, antes, despues]
    )[:12]
    hallazgo = Hallazgo(
        id=identificador,
        titulo="Artefactos residuales de la prueba en laboratorio",
        severidad=Severidad.BAJA,
        estado=EstadoHallazgo.CANDIDATO,
        activo=ctx.activo.id,
        unidad="ATQ-03",
        hipotesis="Los datos sintéticos creados por la prueba no se revirtieron al terminar.",
        observacion=observacion[:512],
        confianza="alta",
        recomendacion="Revertir los artefactos de cada prueba y verificar que el estado queda limpio.",
        propietario=ctx.activo.propietario,
        metadatos={"ruta_estado": ruta_estado, "ruta_limpiar": ruta_limpiar,
                   "artefactos_antes": antes, "artefactos_despues": despues,
                   "limpiado": bool(datos["limpiado"])},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen=observacion[:512],
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
