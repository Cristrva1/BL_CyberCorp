"""Adaptador `identidad.mfa`: revisa cobertura MFA, métodos y política de sesión."""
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
    usuarios = exportacion.get("usuarios")
    mfa = exportacion.get("mfa")
    if (not isinstance(usuarios, list) or not usuarios
            or not all(isinstance(u, dict) and isinstance(u.get("id"), str)
                       and isinstance(u.get("mfa"), bool) for u in usuarios)
            or not isinstance(mfa, dict)
            or type(mfa.get("cobertura")) is not int
            or not 0 <= mfa["cobertura"] <= 100
            or not isinstance(mfa.get("metodos"), list)
            or not all(isinstance(m, str) for m in mfa["metodos"])
            or not isinstance(mfa.get("politica_sesion"), str)):
        return Salida(
            Resultado(
                estado="sin_datos",
                resumen="La exportación de identidad no declara MFA revisable.",
                metricas={"peticiones": 1},
            ),
            base | {"error": "mfa_invalido"},
        )
    sin_mfa = [u["id"][:32] for u in usuarios if not u["mfa"]]
    problemas: list[str] = []
    if sin_mfa:
        problemas.append("usuarios sin MFA: " + ", ".join(sin_mfa))
    if mfa["cobertura"] < 100:
        problemas.append(f"cobertura MFA incompleta ({mfa['cobertura']}%)")
    if mfa["politica_sesion"].strip().lower() != "corta":
        problemas.append("política de sesión no restringida")
    datos = base | {
        "cobertura": mfa["cobertura"],
        "metodos": [m[:32] for m in mfa["metodos"]][:16],
        "sin_mfa": sin_mfa,
        "problemas": problemas,
    }
    metricas = {"usuarios": len(usuarios), "sin_mfa": len(sin_mfa),
                "problemas": len(problemas), "peticiones": 1}
    if not problemas:
        return Salida(
            Resultado(
                estado="sin_hallazgo",
                resumen="La cobertura MFA es completa y la política de sesión es restringida.",
                metricas=metricas,
            ),
            datos,
        )
    hallazgo = hallazgo_practica(
        ctx,
        capacidad="identidad.mfa",
        clave=[ruta, problemas],
        titulo="Cobertura MFA o política de sesión insuficiente",
        severidad=Severidad.ALTA,
        unidad="IAM-01",
        hipotesis="Cuentas autorizadas pueden operar sin segundo factor o con sesiones demasiado largas.",
        observacion="Problemas de MFA: " + "; ".join(problemas) + ".",
        recomendacion="Exigir MFA a todas las cuentas, revisar métodos permitidos y acotar la duración de sesión.",
        metadatos={"ruta": ruta, "problemas": problemas},
    )
    return Salida(
        Resultado(
            estado="hallazgo",
            resumen="Problemas de MFA: " + "; ".join(problemas) + ".",
            hallazgos=(hallazgo,),
            metricas=metricas,
        ),
        datos,
    )
