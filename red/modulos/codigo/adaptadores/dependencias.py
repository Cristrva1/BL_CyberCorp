"""Adaptador `codigo.dependencias`: contrasta avisos con versiones exactas y lockfile."""
from __future__ import annotations

from ....modelo import Resultado, Severidad
from ....nucleo.contratos import ContextoEjecucion, Salida
from ...exportacion import consultar_exportacion, hallazgo_practica, salida_sin_datos

RUTA = "/lab/exportaciones/codigo"
SEVERIDADES = {
    "critica": Severidad.CRITICA,
    "alta": Severidad.ALTA,
    "media": Severidad.MEDIA,
    "baja": Severidad.BAJA,
    "informativa": Severidad.INFORMATIVA,
}


def ejecutar(ctx: ContextoEjecucion) -> Salida:
    exportacion, ruta, base = consultar_exportacion(ctx, RUTA)
    vacio = salida_sin_datos(exportacion, ruta, base)
    if vacio is not None:
        return vacio
    dependencias = exportacion.get("dependencias")
    avisos = exportacion.get("avisos")
    if (not isinstance(dependencias, list) or not dependencias
            or not isinstance(avisos, list)
            or not all(isinstance(d, dict) and isinstance(d.get("nombre"), str)
                       and isinstance(d.get("version"), str)
                       and isinstance(d.get("lockfile"), str) for d in dependencias)
            or not all(isinstance(a, dict) and isinstance(a.get("paquete"), str)
                       and isinstance(a.get("version"), str)
                       and isinstance(a.get("id"), str) for a in avisos)):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de código no declara dependencias y avisos revisables.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "dependencias_invalidas"},
        )
    afectadas: list[dict[str, str]] = []
    sin_lockfile: list[str] = []
    for dependencia in dependencias:
        if not dependencia["lockfile"].strip():
            sin_lockfile.append(dependencia["nombre"][:64])
        for aviso in avisos:
            if (aviso["paquete"] == dependencia["nombre"]
                    and aviso["version"] == dependencia["version"]):
                afectadas.append({
                    "paquete": dependencia["nombre"][:64],
                    "version": dependencia["version"][:32],
                    "aviso": aviso["id"][:64],
                    "corregido_en": str(aviso.get("corregido_en", ""))[:32],
                    "severidad": str(aviso.get("severidad", "media"))[:16],
                })
    problemas = len(afectadas) + len(sin_lockfile)
    datos = base | {
        "dependencias": len(dependencias),
        "avisos": len(avisos),
        "afectadas": afectadas[:32],
        "sin_lockfile": sin_lockfile[:32],
    }
    metricas = {"dependencias": len(dependencias), "afectadas": len(afectadas),
                "sin_lockfile": len(sin_lockfile), "peticiones": 1}
    if problemas == 0:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="Las dependencias exactas no coinciden con avisos y declaran lockfile.",
                metricas=metricas,
            ),
            datos,
        )
    if afectadas:
        severidad = SEVERIDADES.get(afectadas[0]["severidad"], Severidad.MEDIA)
        resumen = "Dependencias afectadas por avisos: " + ", ".join(
            f"{a['paquete']}@{a['version']} ({a['aviso']})" for a in afectadas[:8]
        ) + "."
    else:
        severidad = Severidad.BAJA
        resumen = "Dependencias sin lockfile verificable: " + ", ".join(sin_lockfile[:8]) + "."
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="codigo.dependencias",
        clave=[ruta, afectadas, sin_lockfile],
        titulo="Dependencias vulnerables o sin lockfile verificado",
        severidad=severidad,
        unidad="DEP-01",
        hipotesis="El artefacto usa componentes con avisos aplicables o sin versión fijada.",
        observacion=resumen,
        recomendacion="Actualizar a la versión corregida, fijar lockfile y contrastar avisos con el digest desplegado.",
        metadatos={"ruta": ruta, "afectadas": afectadas[:32], "sin_lockfile": sin_lockfile[:32]},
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
