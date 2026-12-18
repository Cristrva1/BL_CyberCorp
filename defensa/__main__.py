"""CyberCorp · simulación de controles y evaluación local de exportaciones."""
import argparse
import sqlite3
from pathlib import Path

from .ci import prueba
from .informes import conforme, exportar, verificar
from .motor import control, ejecutar, informe, inicio, revisar
from .politica import DEFAULT, cargar


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT)
    sub = parser.add_subparsers(dest="accion", required=True)
    sub.add_parser("ci").add_argument("destino", type=Path)
    sub.add_parser("verificar").add_argument("archivo", type=Path)
    sub.add_parser("integridad")
    sub.add_parser("informe").add_argument("destino", type=Path)
    run = sub.add_parser("evaluar")
    run.add_argument("--escenario", choices=("incidente", "normal", "silencio"))
    run.add_argument("--programado", action="store_true")
    run.add_argument("--salida", type=Path)
    for nombre in ("pausa", "reanudar", "cerrar"):
        p = sub.add_parser(nombre)
        p.add_argument("--operador", required=True)
        p.add_argument("--referencia", required=True)
        if nombre == "cerrar":
            p.add_argument("caso")
    args = parser.parse_args()
    if args.accion == "ci":
        resultados = prueba(args.destino)
        print(f"OK · {len(resultados)} ciclos sintéticos en dos sedes.")
        return 0
    if args.accion == "verificar":
        print("SHA-256", verificar(args.archivo))
        return 0
    cfg = cargar(args.config)
    verificacion = inicio(cfg)
    if args.accion == "integridad":
        print(verificacion)
        return 0
    if args.accion in ("pausa", "reanudar"):
        control(cfg, args.accion, args.operador, args.referencia)
        print("Estado registrado.")
        return 0
    if args.accion == "cerrar":
        revisar(cfg, args.caso, args.operador, args.referencia)
        print("Decisión registrada.")
        return 0
    if args.accion == "evaluar":
        resultado = ejecutar(cfg, args.escenario, args.programado)
        if resultado is None:
            print("Turno ya registrado. Se conserva el resultado previo.")
        salida = args.salida
    else:
        salida = args.destino
    info = informe(cfg)
    if salida:
        exportar(info, salida)
    if not info["evaluacion"]:
        raise ValueError("Sin ciclo registrado.")
    print("Control conforme." if conforme(info) else "Hay controles, casos o fuentes por revisar.")
    return 0 if conforme(info) else 2


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, sqlite3.Error, TypeError, KeyError, OverflowError, RecursionError):
        # Los mensajes de analizadores y del sistema pueden contener rutas o texto privado.
        raise SystemExit("No se completó la operación. Revisa configuración, ventana, pausa, integridad y destino.") from None
