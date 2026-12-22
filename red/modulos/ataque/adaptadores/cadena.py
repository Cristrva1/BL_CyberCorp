"""Adaptador `ataque.cadena`: cadena multi-paso controlada en laboratorio.

Solo se ejecuta en modo `ataque_controlado` y con aprobación humana. Cada paso
se valida contra el catálogo, se reautoriza con `Alcance.autorizar()` usando las
aprobaciones válidas del turno y se ejecuta en un subcontexto con los mismos
límites, parada y tasa. La cadena se valida completa antes de ejecutar el primer
paso y se detiene si un paso devuelve un estado no concluyente.
"""
from __future__ import annotations

import json
from typing import Any

from ....modelo import Modo, Resultado
from ....nucleo.contratos import AccionBloqueada, ContextoEjecucion, Salida
from ._origen import reejecutar_origen, resolver_capacidad

MAX_PASOS = 5
ESTADOS_CONTINUABLES = ("hallazgo", "sin_hallazgo", "ok")


def _leer_pasos(valor: Any) -> list[dict[str, Any]]:
    """Valida la forma acotada de la lista de pasos (objeto o texto JSON)."""
    if valor is None or valor == [] or valor == "":
        raise AccionBloqueada("Parámetro pasos obligatorio para la cadena.")
    if isinstance(valor, str):
        if len(valor) > 8192:
            raise AccionBloqueada("Pasos de cadena demasiado grandes.")
        try:
            crudo = json.loads(valor)
        except (json.JSONDecodeError, ValueError):
            raise AccionBloqueada("Pasos de cadena inválidos.") from None
    elif isinstance(valor, list):
        crudo = valor
    else:
        raise AccionBloqueada("Pasos de cadena inválidos.")
    if not isinstance(crudo, list) or not 1 <= len(crudo) <= MAX_PASOS:
        raise AccionBloqueada(f"La cadena debe declarar entre 1 y {MAX_PASOS} pasos.")
    pasos: list[dict[str, Any]] = []
    for indice, paso in enumerate(crudo, start=1):
        if not isinstance(paso, dict):
            raise AccionBloqueada(f"Paso {indice} inválido.")
        if set(paso) - {"capacidad", "parametros"}:
            raise AccionBloqueada(f"Paso {indice} con campos no permitidos.")
        capacidad = paso.get("capacidad")
        if (not isinstance(capacidad, str) or not capacidad.strip()
                or len(capacidad) > 64):
            raise AccionBloqueada(f"Paso {indice} con capacidad inválida.")
        pasos.append({"capacidad": capacidad.strip(),
                      "parametros": paso.get("parametros")})
    return pasos


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    if ctx.cfg.modo is not Modo.ATAQUE_CONTROLADO:
        raise AccionBloqueada("La cadena de ataque exige modo ataque_controlado.")
    solicitados = _leer_pasos(ctx.solicitud.parametros.get("pasos"))

    # Se valida y reautoriza la cadena completa antes de ejecutar ningún paso.
    preparados: list[tuple[int, str, Any, dict[str, Any]]] = []
    for orden, paso in enumerate(solicitados, start=1):
        try:
            origen, adaptador, parametros = resolver_capacidad(
                ctx, paso["capacidad"], paso["parametros"]
            )
        except AccionBloqueada as error:
            raise AccionBloqueada(f"Paso {orden} inválido: {error}") from None
        if adaptador is None:
            return Salida(
                Resultado(
                    estado="no_aplicable",
                    resumen=(
                        f"El paso {orden} ({origen}) no tiene adaptador de práctica; "
                        "la cadena no ejecuta ningún paso."
                    ),
                    metricas={"pasos": len(solicitados), "pasos_ejecutados": 0,
                              "paso_sin_adaptador": orden},
                ),
                {"pasos_totales": len(solicitados), "pasos_ejecutados": 0,
                 "completada": False, "detenida_en": 0, "hallazgos": 0,
                 "motivo": "paso_sin_adaptador", "paso": orden,
                 "capacidad": origen, "pasos": []},
            )
        preparados.append((orden, origen, adaptador, parametros))

    datos: dict[str, Any] = {
        "pasos_totales": len(preparados),
        "pasos_ejecutados": 0,
        "completada": False,
        "detenida_en": 0,
        "hallazgos": 0,
        "pasos": [],
    }
    acumulados: list[Any] = []
    estado_final = "sin_hallazgo"
    ejecutados = 0
    resumen = ""
    for indice, (orden, origen, adaptador, parametros) in enumerate(preparados):
        if indice > 0:
            ctx.peticion()
        else:
            ctx.comprobar_parada()
        salida = reejecutar_origen(ctx, origen, adaptador, parametros)
        resultado = salida.resultado
        ejecutados += 1
        datos["pasos_ejecutados"] = ejecutados
        datos["pasos"].append({
            "orden": orden,
            "capacidad": origen,
            "parametros": parametros,
            "estado": resultado.estado,
            "unidades": [hallazgo.unidad for hallazgo in resultado.hallazgos],
            "hallazgos": len(resultado.hallazgos),
            "metricas": dict(resultado.metricas),
            "resumen": resultado.resumen[:512],
        })
        if resultado.hallazgos:
            acumulados.extend(resultado.hallazgos)
        if resultado.estado not in ESTADOS_CONTINUABLES:
            estado_final = resultado.estado
            datos["detenida_en"] = orden
            resumen = (
                f"Cadena detenida en el paso {orden} ({origen}) con estado "
                f"{resultado.estado}; no se ejecutan pasos posteriores."
            )
            break
        if resultado.estado == "hallazgo":
            estado_final = "hallazgo"
    else:
        datos["completada"] = True
        if estado_final == "hallazgo":
            resumen = (
                f"Cadena controlada completada ({ejecutados} pasos); "
                f"{len(acumulados)} hallazgo(s) reproducido(s) en laboratorio."
            )
        else:
            resumen = (
                f"Cadena controlada completada ({ejecutados} pasos) sin "
                "hallazgos reproducidos."
            )

    datos["hallazgos"] = len(acumulados)
    metricas: dict[str, Any] = {
        "pasos": len(preparados),
        "pasos_ejecutados": ejecutados,
        "completada": bool(datos["completada"]),
        "hallazgos": len(acumulados),
    }
    if datos["detenida_en"]:
        metricas["detenida_en"] = datos["detenida_en"]
    return Salida(
        Resultado(
            estado=estado_final,
            resumen=resumen[:512],
            hallazgos=tuple(acumulados),
            metricas=metricas,
        ),
        datos,
    )
