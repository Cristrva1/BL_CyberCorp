"""Adaptador `infra.servicios`: detecta servicios sensibles expuestos fuera de loopback."""
from __future__ import annotations

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica

RUTA = "/lab/exportaciones/infra"
SENSIBLES = {"telnet", "ssh", "rdp", "smb", "ftp", "admin", "base-datos"}
EXPONIBLE = {"0.0.0.0", "*", "publico", "externo"}


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    if exportacion is None:
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="No se pudo leer la exportación sintética de infraestructura.",
                metricas={"peticiones": 1},
            ),
            base,
        )
    servicios = exportacion.get("servicios")
    if not isinstance(servicios, list) or not all(isinstance(s, dict) for s in servicios):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación no declara servicios revisables.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "servicios_invalidos"},
        )
    expuestos: list[dict[str, object]] = []
    for servicio in servicios:
        nombre = servicio.get("servicio")
        puerto = servicio.get("puerto")
        expuesto = servicio.get("expuesto")
        if (not isinstance(nombre, str) or type(puerto) is not int
                or not 0 < puerto <= 65535 or not isinstance(expuesto, str)):
            return Salida(
                Resultado(
                    estado="sin_datos",
                    resumen="Un servicio declarado tiene forma inválida.",
                    metricas={"peticiones": 1},
                ),
                base | {"error": "servicio_invalido"},
            )
        if expuesto.lower() in EXPONIBLE:
            expuestos.append({
                "host": str(servicio.get("host", ""))[:64],
                "puerto": puerto,
                "servicio": nombre[:32],
                "sensible": nombre.lower() in SENSIBLES,
            })
    datos = base | {"revisados": len(servicios), "expuestos": expuestos}
    metricas = {"revisados": len(servicios), "expuestos": len(expuestos), "peticiones": 1}
    if not expuestos:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="No se observan servicios expuestos fuera de loopback.",
                metricas=metricas,
            ),
            datos,
        )
    listado = ", ".join(f"{s['servicio']}/{s['puerto']} en {s['host']}" for s in expuestos)
    sensible = any(bool(s["sensible"]) for s in expuestos)
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="infra.servicios",
        clave=[ruta, expuestos],
        titulo="Servicio de infraestructura expuesto fuera de loopback",
        severidad=Severidad.ALTA if sensible else Severidad.MEDIA,
        unidad="INF-01",
        hipotesis="La configuración de red expone servicios que deberían limitarse al plano interno.",
        observacion=f"Servicios expuestos fuera de loopback: {listado}.",
        recomendacion="Restringir el acceso de red a loopback o a la red interna autorizada y revisar las reglas de firewall.",
        metadatos={"ruta": ruta, "expuestos": expuestos},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen=f"Servicios expuestos fuera de loopback: {listado}.",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
