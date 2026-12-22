"""Adaptadores `recon.tls` y `recon.osint`: estados `no_aplicable` explícitos en práctica."""
from __future__ import annotations

from ....modelo import Resultado
from ....nucleo.contratos import ContextoEjecucion, Salida


def tls(ctx: ContextoEjecucion) -> Salida:
    esquemas = ctx.activo.ubicacion.get("esquemas")
    lista = [str(e)[:16] for e in esquemas] if isinstance(esquemas, list) else []
    return Salida(
        Resultado(
            estado="no_aplicable",
            resumen="La revisión TLS requiere una herramienta dedicada y no está habilitada en la práctica en loopback.",
            metricas={"esquemas": lista},
        ),
        {"activo": ctx.activo.id, "esquemas": lista, "motivo": "herramienta_no_habilitada"},
    )


def osint(ctx: ContextoEjecucion) -> Salida:
    return Salida(
        Resultado(
            estado="no_aplicable",
            resumen="Las fuentes OSINT externas no están habilitadas en la práctica en loopback.",
            metricas={"red_externa": False},
        ),
        {"activo": ctx.activo.id, "motivo": "sin_fuentes_externas"},
    )
