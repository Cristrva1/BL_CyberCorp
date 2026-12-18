"""Aceptación de CI sin entradas externas y con casos negativos obligatorios."""
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from time import sleep

from cyber.base import ROOT, exigir, serial
from .informes import exportar, verificar
from .motor import ejecutar, informe, inicio
from .politica import DEFAULT, cargar


def prueba(destino):
    resultados = []
    destino.mkdir(parents=True, exist_ok=False)
    with TemporaryDirectory() as temporal:
        for path, total, alertas in ((DEFAULT, 16, 6), (ROOT / "config/defensa-ensayo.toml", 10, 4)):
            cfg = cargar(path)
            exigir(cfg.modo == "simulacion", "CI pública requiere simulación.")
            cfg = replace(cfg, ruta=Path(temporal) / cfg.sede)
            inicio(cfg)
            lotes = []
            for escenario in ("incidente", "silencio", "normal"):
                if escenario == "normal":
                    sleep(1.05)  # el retest debe tener una marca posterior al silencio
                ejecutar(cfg, escenario)
                inf = informe(cfg)
                d = inf["evaluacion"]
                k = d["resumen"]
                esperado = {"incidente": (total-alertas, alertas, 0), "silencio": (0, 0, total),
                            "normal": (total, 0, 0)}[escenario]
                exigir((k["cumple"], k["desviacion"], k["sin_datos"]) == esperado,
                       "Desviación de la referencia de controles.")
                if escenario == "incidente":
                    exigir(len(d["casos"]) == alertas, "La cola no conserva todos los hallazgos.")
                if escenario == "normal":
                    exigir(len(d["casos"]) == total and
                           all(c["estado"] == "para_revision" for c in d["casos"].values()),
                           "Un retest cerró automáticamente o perdió un caso.")
                checks = d["laboratorio"]["pruebas"]
                exigir([f["total"] for f in checks] == [53, 14, 5] and not any(f["fallos"] for f in checks),
                       "Regresión del laboratorio o cambio de cobertura.")
                out = destino / cfg.sede / escenario
                exportar(inf, out)
                verificar(out / "informe.json")
                lotes.append((cfg.sede, escenario, *esperado, len(d["casos"])))
            exigir(inicio(cfg)["registros"] == 3, "El diario no conserva tres ciclos.")
            resultados.extend(lotes)
    lineas = ["## CyberCorp · verificación defensiva", "",
              "Datos sintéticos. Se esperaba detectar desviaciones, pérdida de señal y recuperación.",
              "Cada ciclo incluye 72 comprobaciones de laboratorio. La recuperación queda pendiente de revisión.", "",
              "| Sede | Escenario | Conformes | Desviaciones | Sin datos | Casos sin cerrar |",
              "|---|---|---:|---:|---:|---:|"]
    lineas.extend("| " + " | ".join(map(str, r)) + " |" for r in resultados)
    (destino / "resumen.md").write_bytes(("\n".join(lineas)+"\n").encode())
    return resultados
