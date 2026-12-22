"""Adaptador `lab.deteccion`: correlación Purple sintética ataque → alerta → caso.

Lee una exportación de práctica con ataques Red, telemetría de defensa, alertas
Blue y casos de centro; comprueba que cada ataque tenga la cadena completa y
calcula métricas de detección con denominadores explícitos. No modifica
`defensa` ni `centro`: correlaciona el estado sintético exportado en loopback.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica, salida_sin_datos

RUTA = "/lab/exportaciones/purple"
FUENTES = ("defensa", "centro")


def _fecha(valor: Any) -> datetime | None:
    if not isinstance(valor, str) or not valor.strip():
        return None
    try:
        fecha = datetime.fromisoformat(valor.replace("Z", "+00:00"))
    except ValueError:
        return None
    if fecha.tzinfo is None:
        return None
    return fecha.astimezone(timezone.utc)


def _texto(valor: Any, maximo: int = 64) -> bool:
    return isinstance(valor, str) and bool(valor.strip()) and len(valor) <= maximo


def _validar(exportacion: dict[str, Any]) -> bool:
    """Valida forma y unicidad de los registros de la exportación Purple."""
    if exportacion.get("version") != 1 or exportacion.get("dominio") != "purple":
        return False
    listas = ("ataques", "telemetria", "alertas", "casos")
    if any(not isinstance(exportacion.get(clave), list) for clave in listas):
        return False
    ataques = exportacion["ataques"]
    if not ataques:
        return False
    vistos: dict[str, set[str]] = {clave: set() for clave in listas}
    for ataque in ataques:
        if (not isinstance(ataque, dict)
                or not all(_texto(ataque.get(c)) for c in
                           ("id", "activo", "unidad", "capacidad", "correlacion"))
                or _fecha(ataque.get("ts")) is None):
            return False
        if ataque["id"] in vistos["ataques"]:
            return False
        vistos["ataques"].add(ataque["id"])
    for telemetria in exportacion["telemetria"]:
        if (not isinstance(telemetria, dict)
                or not all(_texto(telemetria.get(c)) for c in
                           ("id", "fuente", "unidad", "correlacion"))
                or telemetria["fuente"] not in FUENTES
                or not isinstance(telemetria.get("alerta", ""), str)
                or _fecha(telemetria.get("ts")) is None):
            return False
        if telemetria["id"] in vistos["telemetria"]:
            return False
        vistos["telemetria"].add(telemetria["id"])
    for alerta in exportacion["alertas"]:
        if (not isinstance(alerta, dict)
                or not all(_texto(alerta.get(c)) for c in
                           ("id", "unidad", "correlacion"))
                or _fecha(alerta.get("ts")) is None):
            return False
        if alerta["id"] in vistos["alertas"]:
            return False
        vistos["alertas"].add(alerta["id"])
    for caso in exportacion["casos"]:
        if (not isinstance(caso, dict)
                or not all(_texto(caso.get(c)) for c in
                           ("id", "fuente", "alerta", "unidad", "estado"))
                or caso["fuente"] not in FUENTES):
            return False
        if caso["id"] in vistos["casos"]:
            return False
        vistos["casos"].add(caso["id"])
    return True


def _sin_datos(base: dict[str, Any], motivo: str) -> Salida:
    return Salida(
        Resultado(
            estado="sin_datos",
            resumen="La exportación Purple no contiene una correlación válida.",
            metricas={"peticiones": 1},
        ),
        base | {"error": motivo},
    )


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    if not _validar(exportacion):
        return _sin_datos(base, "exportacion_purple_invalida")

    ataques = exportacion["ataques"]
    telemetria = exportacion["telemetria"]
    alertas = exportacion["alertas"]
    casos = exportacion["casos"]

    por_telemetria: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for evento in telemetria:
        por_telemetria.setdefault(
            (evento["correlacion"], evento["unidad"]), []
        ).append(evento)
    por_alerta: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for alerta in alertas:
        por_alerta.setdefault(
            (alerta["correlacion"], alerta["unidad"]), []
        ).append(alerta)
    por_caso: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for caso in casos:
        por_caso.setdefault((caso["alerta"], caso["unidad"]), []).append(caso)

    brechas: list[str] = []
    con_telemetria = 0
    detectados = 0
    con_caso = 0
    latencias: list[float] = []

    for ataque in ataques:
        clave = (ataque["correlacion"], ataque["unidad"])
        eventos = por_telemetria.get(clave, [])
        if not eventos:
            brechas.append(f"sin_telemetria: {ataque['id']}")
            continue
        con_telemetria += 1
        evento = eventos[0]
        inicio = _fecha(ataque["ts"])
        recepcion = _fecha(evento["ts"])
        assert inicio is not None and recepcion is not None
        if recepcion < inicio:
            brechas.append(f"reloj_inconsistente: {ataque['id']}")
            continue
        alertas_ataque = por_alerta.get(clave, [])
        if not alertas_ataque:
            brechas.append(f"sin_alerta: {ataque['id']}")
            continue
        detectados += 1
        alerta = alertas_ataque[0]
        momento_alerta = _fecha(alerta["ts"])
        assert momento_alerta is not None
        if momento_alerta < inicio or momento_alerta < recepcion:
            brechas.append(f"reloj_inconsistente: {ataque['id']}")
            continue
        latencias.append((momento_alerta - inicio).total_seconds())
        if not any(por_caso.get((a["id"], ataque["unidad"]), []) for a in alertas_ataque):
            brechas.append(f"sin_caso: {ataque['id']}")
            continue
        con_caso += 1

    total = len(ataques)
    cobertura_deteccion = round(100.0 * detectados / total, 1)
    cobertura_caso = round(100.0 * con_caso / total, 1)
    metricas: dict[str, Any] = {
        "peticiones": 1,
        "ataques": total,
        "telemetria": len(telemetria),
        "alertas": len(alertas),
        "casos": len(casos),
        "con_telemetria": con_telemetria,
        "detectados": detectados,
        "con_caso": con_caso,
        "cobertura_deteccion_porcentaje": cobertura_deteccion,
        "cobertura_caso_porcentaje": cobertura_caso,
        "brechas": len(brechas),
    }
    if latencias:
        metricas["latencia_media_segundos"] = round(sum(latencias) / len(latencias), 2)
        metricas["latencia_maxima_segundos"] = round(max(latencias), 2)

    datos = base | {
        "ataques": total,
        "telemetria": len(telemetria),
        "alertas": len(alertas),
        "casos": len(casos),
        "con_telemetria": con_telemetria,
        "detectados": detectados,
        "con_caso": con_caso,
        "cobertura_deteccion_porcentaje": cobertura_deteccion,
        "cobertura_caso_porcentaje": cobertura_caso,
        "brechas": brechas[:32],
    }
    if latencias:
        datos["latencia_media_segundos"] = metricas["latencia_media_segundos"]

    if not brechas:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen=(
                    f"Cadena Purple completa para {total} ataque(s); "
                    f"detección {cobertura_deteccion}% y caso {cobertura_caso}%."
                ),
                metricas=metricas,
            ),
            datos,
        )

    faltan_en_deteccion = any(
        brecha.startswith(("sin_telemetria", "sin_alerta", "reloj_inconsistente"))
        for brecha in brechas
    )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="lab.deteccion",
        clave=[ruta, brechas],
        titulo="Brecha en la correlación Purple de ataque y detección",
        severidad=Severidad.ALTA if faltan_en_deteccion else Severidad.MEDIA,
        unidad="OBS-01",
        hipotesis="Algún ataque sintético no completa la cadena telemetría → alerta → caso.",
        observacion="Brechas Purple: " + "; ".join(brechas[:8]) + ".",
        recomendacion=(
            "Revisar la cobertura de telemetría y reglas de detección, y abrir un caso "
            "en centro o defensa para cada ataque sintético autorizado."
        ),
        metadatos={
            "ruta": ruta,
            "brechas": brechas[:32],
            "cobertura_deteccion_porcentaje": cobertura_deteccion,
            "cobertura_caso_porcentaje": cobertura_caso,
        },
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Brechas Purple: " + "; ".join(brechas[:8]) + ".",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
