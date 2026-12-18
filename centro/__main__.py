"""CLI local. Solo el selector expreso --ia habilita el adaptador de loopback."""
import argparse
from dataclasses import replace
from pathlib import Path
import sqlite3

from cyber.base import ROOT, exigir
from .config import DEFAULT, MODOS, cargar, leer_json
from .informe import exportar, verificar
from .motor import ejecutar
from .sensor import observar
from .respaldo import respaldar, restaurar


def prueba(destino):
    destino.mkdir(parents=True, exist_ok=False)
    for path in (DEFAULT, ROOT / "config/centro-ensayo.toml"):
        cfg = replace(cargar(path), datos=destino)
        exigir(cfg.modo == "simulacion", "CI restringida a datos de práctica.")
        for modo, esperado in (("incidente","desviacion"), ("sin_datos","sin_datos"), ("normal","cumple")):
            fila = ejecutar(cfg, modo, modo)
            exigir(len(fila["laboratorios"]) == 36 and len(fila["tareas"]) == 40 and
                   len(fila["consejo"]) == 113 and not fila["inferencias"] and
                   not any(lab["estado"] != "cumple" for lab in fila["laboratorios"][:3]) and
                   len(fila["controles"]) == 27 and len(fila["mesas"]) == 10 and
                   all(c["estado"] == esperado for c in fila["controles"] + fila["mesas"]),
                   "Cobertura o resultado inesperado.")
            exigir(fila["pausado"] == (modo == "incidente" and cfg.presupuesto < 96),
                   "Pausa de presupuesto inesperada.")
            if fila["pausado"]:
                ejecutar(cfg, "acuse", "reanudar", operador="white", referencia="acta-fixture")
        exigir(len(fila["casos"]) == 40 and all(c["estado"] == "para_revision"
               for c in fila["casos"].values()), "El retest debe conservar la cola para revisión.")
        panel = exportar(cfg)
        print(cfg.sede, verificar(panel.with_name("informe.json")), panel)


def main():
    p = argparse.ArgumentParser(description="Centro de práctica CyberCorp")
    p.add_argument("--config", type=Path, default=DEFAULT)
    sub = p.add_subparsers(dest="orden", required=True)
    sim = sub.add_parser("simular")
    sim.add_argument("escenario", choices=MODOS)
    sim.add_argument("clave")
    modelo = sim.add_mutually_exclusive_group()
    modelo.add_argument("--ia", metavar="TAREA", help="Una tarea sintética con dos votos del modelo local")
    modelo.add_argument("--consejo", metavar="ROL", help="Consulta un perfil y su supervisor virtual")
    imp = sub.add_parser("importar")
    imp.add_argument("archivo", type=Path)
    imp.add_argument("clave")
    local = sub.add_parser("observar")
    local.add_argument("clave")
    for arg in ("puerto", "segundos", "maximo"):
        local.add_argument("--" + arg, type=int, required=True)
    for nombre in ("pausar", "reanudar", "cerrar"):
        accion = sub.add_parser(nombre)
        accion.add_argument("clave")
        if nombre == "cerrar":
            accion.add_argument("tarea")
        accion.add_argument("operador")
        accion.add_argument("referencia")
    sub.add_parser("panel")
    sub.add_parser("respaldar").add_argument("archivo", type=Path)
    rec = sub.add_parser("restaurar")
    rec.add_argument("archivo", type=Path)
    rec.add_argument("sha256")
    sub.add_parser("ci").add_argument("destino", type=Path)
    sub.add_parser("verificar").add_argument("archivo", type=Path)
    args = p.parse_args()
    if args.orden == "ci":
        return prueba(args.destino)
    if args.orden == "verificar":
        print(verificar(args.archivo))
        return
    cfg = cargar(args.config)
    if args.orden == "respaldar":
        print(respaldar(cfg, args.archivo))
        return
    if args.orden == "restaurar":
        print(restaurar(cfg, args.archivo, args.sha256))
        return
    if args.orden == "simular":
        r = ejecutar(cfg, args.clave, args.escenario, consulta=args.ia, rol=args.consejo)
    elif args.orden == "observar":
        from .config import ALIAS
        exigir(cfg.modo == "loopback" and ALIAS.fullmatch(args.clave), "Configuración o clave inválida.")
        from .motor import diario, historial
        with diario(cfg) as db:
            previo = None
            for previo in historial(db, cfg):
                exigir(previo["clave"] != args.clave, "La ventana local ya se registró.")
            exigir(not previo or not previo["pausado"], "Sede en pausa.")
        lote = observar(cfg, args.puerto, args.segundos, args.maximo)
        r = ejecutar(cfg, args.clave, "local", eventos=lote)
    elif args.orden == "importar":
        exigir(cfg.modo == "agregados" and args.archivo.is_file(), "Se requiere un lote de agregados local.")
        with args.archivo.open("rb") as stream:
            eventos = leer_json(stream, cfg.max_bytes)
        r = ejecutar(cfg, args.clave, "importado", eventos=eventos)
    elif args.orden == "panel":
        print(exportar(cfg))
        return
    else:
        r = ejecutar(cfg, args.clave, args.orden, consulta=getattr(args, "tarea", None),
                     operador=args.operador, referencia=args.referencia)
    print(r["clave"], r["sha256"], "pausado" if r["pausado"] else "activo")
    if "red" in r:
        print(exportar(cfg))
        if getattr(args, "ia", None):
            voto = next(t for t in r["tareas"] if t["id"] == args.ia)
            print(voto["id"], voto["decision"], voto["motivo"])
        if getattr(args, "consejo", None):
            voto = next(t for t in r["consejo"] if t["id"] == args.consejo)
            print(voto["id"], voto["decision"], voto["motivo"])
    elif r["n"] > 1:
        try:
            print(exportar(cfg))
        except ValueError as exc:
            if str(exc) != "Faltan cortes de análisis.":
                raise


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, sqlite3.Error, TypeError, KeyError, RecursionError, OverflowError) as exc:
        if type(exc) is ValueError and len(str(exc)) < 140:
            print("Revisión requerida.", str(exc))
        else:
            print("Revisión requerida. Comprueba la entrada, la configuración y el diario.")
        raise SystemExit(1) from None
