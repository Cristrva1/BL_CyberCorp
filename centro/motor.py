"""Coordinación, expedientes y bitácora local de solo anexado."""
from contextlib import closing, contextmanager
from dataclasses import asdict
from datetime import datetime, timezone
import json
import sqlite3

from cyber.base import exigir, hash_obj, serial
from . import controles, equipo, honeycomb, laboratorios, consejo, tendencias
from .config import ALIAS, MODOS, revision
from .modelo import Local


def preparar(cfg, escenario, eventos=None, consulta=None, rol=None):
    simulacion = cfg.modo == "simulacion"
    exigir(not rol or (simulacion and not consulta), "El consejo IA requiere una simulación independiente.")
    exigir((simulacion and escenario in MODOS and eventos is None) or
           (not simulacion and escenario == {"loopback":"local","agregados":"importado"}.get(cfg.modo)
            and isinstance(eventos, list) and not consulta),
           "El origen no corresponde a la configuración.")
    tecnicos, mesas = [], []
    if simulacion:
        eventos = honeycomb.muestra(escenario)
        for caso in controles.catalogo():
            datos = controles.muestra(caso["id"], escenario)
            tecnicos.append(dict(caso, muestra=datos, **controles.evaluar(caso["id"], datos)))
        mesas = equipo.simular(escenario)
    red = honeycomb.analizar(eventos, limite=cfg.presupuesto)
    tareas = [dict(id=c["id"], estado=c["estado"]) for c in tecnicos + mesas]
    anomalias = {s for g in red["grupos"] if g["revisar"] for s in g["sensores"]}
    for s in red["sensores"]:
        estado = ("sin_datos" if s["estado"] != "ok" or red["estado"] == "pausa" else
                  "desviacion" if s["id"] in anomalias else "cumple")
        tareas.append(dict(id=s["id"], estado=estado))
    consultas = []
    if consulta is not None:
        ids = [t["id"] for t in tareas]
        exigir(consulta in ids and ids.index(consulta) < cfg.limite_tareas,
               "Tarea fuera del alcance o del presupuesto.")
    asignaciones = equipo.coordinar(tareas, limite=cfg.limite_tareas)
    if consulta is not None:
        i = ids.index(consulta)
        modelo = Local(cfg)
        voto = equipo.coordinar([tareas[i]], limite=1, modelo=modelo)[0]
        asignaciones[i] = dict(voto, orden=i+1)
        consultas = modelo.traza
    labs = laboratorios.ejecutar(cfg.sede, escenario, tecnicos, mesas, red, asignaciones) if simulacion else []
    asesor = Local(cfg) if rol is not None else None
    organigrama = consejo.deliberar(asignaciones, modelo=asesor, rol=rol)
    if asesor:
        consultas = asesor.traza
    return dict(escenario=escenario, origen=cfg.modo, controles=tecnicos, mesas=mesas, red=red,
                consejo=organigrama,
                fin_ventana=max((e["hora"] for e in eventos), default=None),
                tareas=asignaciones, laboratorios=labs, inferencias=consultas, entrada=hash_obj(eventos))


@contextmanager
def diario(cfg):
    cfg.destino.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(cfg.base, timeout=cfg.timeout_segundos)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        if not db.execute("SELECT 1 FROM sqlite_master LIMIT 1").fetchone():
            db.execute("CREATE TABLE sede(nombre TEXT, origen TEXT)")
            db.execute("INSERT INTO sede VALUES (?,?)", (cfg.sede, cfg.modo))
            db.execute("""CREATE TABLE registro(n INTEGER PRIMARY KEY, clave TEXT UNIQUE,
                         cuerpo TEXT NOT NULL, huella TEXT NOT NULL)""")
            db.execute("PRAGMA user_version=1")
        exigir(db.execute("PRAGMA user_version").fetchone() == (1,) and
               db.execute("SELECT * FROM sede").fetchall() == [(cfg.sede, cfg.modo)],
               "Versión, sede u origen incompatible.")
        yield db


def historial(db, cfg):
    anterior = None
    for i, (n, clave, cuerpo, huella) in enumerate(db.execute("SELECT * FROM registro ORDER BY n"), 1):
        fila = json.loads(cuerpo)
        exigir(n == i == fila["n"] and clave == fila["clave"] and fila["sede"] == cfg.sede
               and fila["origen"] == cfg.modo and fila["anterior"] == anterior
               and hash_obj(fila) == huella, "Bitácora alterada.")
        anterior = huella
        yield dict(fila, sha256=huella)


def casos(previos, tareas, n):
    pendientes = {k: dict(v) for k,v in previos.items()}
    for t in tareas:
        clave = t["id"]
        caso = pendientes.get(clave)
        if t["estado"] != "cumple" or t["decision"] == "abstenerse":
            previo = caso if caso and caso["estado"] != "cerrado" else {}
            pendientes[clave] = dict(id=clave, inicio=previo.get("inicio", n), ultimo=n,
                autor=t["autor"], revisor=t["revisor"], estado="abierto",
                causa="desviacion" if "desviacion" in (previo.get("causa"), t["estado"])
                      else "sin_datos" if t["estado"] == "sin_datos" else "discrepancia")
        elif caso and caso["estado"] != "cerrado":
            caso.update(estado="para_revision", ultimo=n)
    return pendientes


def ejecutar(cfg, clave, escenario, *, eventos=None, consulta=None, operador=None, referencia=None, rol=None):
    exigir(ALIAS.fullmatch(clave), "Identificador de corte inválido.")
    accion = escenario in ("pausar", "reanudar", "cerrar")
    if accion:
        exigir(operador and ALIAS.fullmatch(operador) and referencia and ALIAS.fullmatch(referencia),
               "Se requiere operador y referencia con alias de práctica.")
    parametros = asdict(cfg)
    parametros.pop("datos")
    version = revision()
    peticion = hash_obj([parametros, escenario, eventos, consulta, operador, referencia, rol, version])
    with diario(cfg) as db:
        previo = None
        repetido = None
        fin = None
        for previo in historial(db, cfg):
            if previo["clave"] == clave:
                exigir(previo["peticion"] == peticion, "Clave ya usada con otras condiciones.")
                repetido = previo
            fin = previo.get("fin_ventana") or fin
        if repetido:
            return repetido
        previo = previo or {}
        n = previo.get("n", 0) + 1
        pausado = previo.get("pausado", False)
        cola = previo.get("casos", {})
        if accion:
            exigir((escenario == "reanudar") == pausado, "Transición de pausa inválida.")
            if escenario == "cerrar":
                actual = cola.get(consulta)
                exigir(actual and actual["estado"] == "para_revision" and
                       operador not in (actual["autor"], actual["revisor"]),
                       "Se requiere retest y una revisión humana independiente.")
                actual.update(estado="cerrado", operador=operador, referencia=referencia, ultimo=n)
            pausado = escenario == "pausar"
            resultado = dict(escenario=escenario, operador=operador, referencia=referencia, objetivo=consulta)
        else:
            exigir(not pausado, "Corte suspendido. Se requiere reanudación explícita.")
            resultado = preparar(cfg, escenario, eventos, consulta, rol)
            if cfg.modo == "agregados" and fin and eventos:
                exigir(min(e["hora"] for e in eventos) > fin, "Ventana repetida, solapada o anterior.")
            cola = casos(cola, resultado["tareas"], n)
            pausado = resultado["red"]["estado"] == "pausa"
        exigir(revision() == version, "Cambió la versión durante el corte.")
        fila = dict(resultado, sede=cfg.sede, origen=cfg.modo, n=n, clave=clave, casos=cola,
                    pausado=pausado, peticion=peticion, anterior=previo.get("sha256"),
                    revision=version, utc=datetime.now(timezone.utc).isoformat())
        huella = hash_obj(fila)
        db.execute("INSERT INTO registro VALUES (?,?,?,?)", (n, clave, serial(fila), huella))
        return dict(fila, sha256=huella)


def recuperar(cfg):
    with diario(cfg) as db:
        cortes, ultimo = [], None
        for ultimo in historial(db, cfg):
            if "red" in ultimo:
                cortes.append(ultimo)
                cortes = cortes[-12:]
        exigir(cortes, "Faltan cortes de análisis.")
        return dict(cortes=cortes, ultimo=ultimo, perfiles=equipo.catalogo(), sensores=honeycomb.catalogo(),
                    tendencias=tendencias.resumen(cortes))
