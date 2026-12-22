"""Ciclos atómicos, supervisión de fuentes y seguimiento de desviaciones."""
from contextlib import closing, contextmanager
from datetime import datetime, timezone
import json
import sqlite3
import time

from cyber import auditoria, flujo, purple
from cyber.base import artefacto, exigir, hash_obj, serial
from .politica import ALIAS, evaluar, recibir, revision, simular

VERSION = 1
HISTORIAL = 24
ESTADOS = ("cumple", "desviacion", "sin_datos")


def reloj():
    return int(time.time())


def utc(t):
    return datetime.fromtimestamp(t, timezone.utc).isoformat(timespec="seconds")


@contextmanager
def transaccion(cfg, escritura=False):
    cfg.ruta.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(cfg.base, timeout=cfg.limites["timeout_segundos"])) as db, db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN IMMEDIATE" if escritura else "BEGIN")
        if not db.execute("SELECT 1 FROM sqlite_master LIMIT 1").fetchone():
            exigir(escritura, "Primero inicializa la sede.")
            db.execute("CREATE TABLE contexto (sede TEXT, modo TEXT, inventario TEXT)")
            db.execute("INSERT INTO contexto VALUES (?,?,?)", (cfg.sede, cfg.modo, hash_obj(cfg.activos)))
            db.execute("""CREATE TABLE diario (
                id INTEGER PRIMARY KEY, tipo TEXT NOT NULL, utc INTEGER NOT NULL,
                turno INTEGER UNIQUE, cuerpo TEXT NOT NULL, sha TEXT NOT NULL)""")
            db.execute(f"PRAGMA user_version={VERSION}")
        exigir(db.execute("PRAGMA user_version").fetchone()[0] == VERSION and
               tuple(db.execute("SELECT * FROM contexto").fetchone()) ==
               (cfg.sede, cfg.modo, hash_obj(cfg.activos)),
               "Esquema o inventario diferente. Conserva el historial y utiliza un destino nuevo.")
        yield db


def inicio(cfg):
    with transaccion(cfg, True) as db:
        exigir(db.execute("PRAGMA integrity_check").fetchone()[0] == "ok", "Error de integridad.")
        previo, n = None, 0
        for n, row in enumerate(db.execute("SELECT * FROM diario ORDER BY id"), 1):
            obj = comprobar(row)
            exigir(row["id"] == n and obj["anterior"] == previo and
                   obj["sede"] == cfg.sede and obj["modo"] == cfg.modo, "Secuencia inconsistente.")
            previo = row["sha"]
        return {"registros": n, "ultimo": previo}


def comprobar(row):
    obj = json.loads(row["cuerpo"])
    exigir(hash_obj(obj) == row["sha"] and all(obj[k] == row[k] for k in ("id", "tipo", "utc", "turno")),
           "Registro alterado.")
    return obj


def ultimo(db, tipos):
    q = ",".join("?" for _ in tipos)
    row = db.execute(f"SELECT * FROM diario WHERE tipo IN ({q}) ORDER BY id DESC LIMIT 1", tipos).fetchone()
    return comprobar(row) if row else None


def guardar(db, cfg, tipo, ahora, datos, turno=None):
    previo = db.execute("SELECT * FROM diario ORDER BY id DESC LIMIT 1").fetchone()
    if previo:
        comprobar(previo)
        exigir(ahora >= previo["utc"], "Reloj anterior a la última operación.")
    obj = dict(id=previo["id"]+1 if previo else 1, sede=cfg.sede, modo=cfg.modo, utc=ahora,
               tipo=tipo, turno=turno, politica=cfg.huella, version=revision(),
               anterior=previo["sha"] if previo else None, datos=datos)
    db.execute("INSERT INTO diario VALUES(?,?,?,?,?,?)",
               (obj["id"], tipo, ahora, turno, serial(obj), hash_obj(obj)))
    return obj


def pausado(db):
    control = ultimo(db, ["pausa", "reanudar"])
    return bool(control and control["tipo"] == "pausa")


def control(cfg, accion, operador, referencia):
    exigir(accion in ("pausa", "reanudar") and all(ALIAS.fullmatch(x) for x in (operador, referencia)),
           "Usa alias de operador y referencia, sin contenido sensible.")
    with transaccion(cfg, True) as db:
        exigir(pausado(db) == (accion == "reanudar"), "El estado solicitado ya estaba aplicado.")
        return guardar(db, cfg, accion, reloj(), dict(operador=operador, referencia=referencia))


def laboratorio(sede):
    # Nunca se aceptan órdenes, objetivos ni paquetes ejecutables de entrada.
    digest = artefacto()
    resultados = {"portal": flujo.ejecutar(sede), "identidad": purple.ejecutar({}),
                  "auditoria": auditoria.ejecutar()}
    filas = []
    for nombre, r in resultados.items():
        pruebas = r["pruebas"]
        fallos = [x["nombre"] for x in pruebas if not x["ok"]]
        filas.append(dict(laboratorio=nombre, total=len(pruebas), fallos=fallos,
                          correctas=len(pruebas)-len(fallos), sha256=hash_obj(r)))
    return dict(artefacto=digest, pruebas=filas,
                recuperacion=resultados["portal"]["detalle"]["recuperacion"],
                detecciones=resultados["identidad"]["detalle"]["recuento"])


def fuente(cfg, activo, ahora, escenario, anterior):
    perfil = cfg.activos[activo]
    valida = False
    marca = anterior.get("marca")
    huella = anterior.get("huella")
    try:
        if cfg.modo == "simulacion":
            obj = simular(cfg, activo, ahora, escenario)
            if escenario == "silencio":
                raise ValueError("Fuente sin señal.")
        else:
            obj = recibir(cfg, activo, ahora)
        digest = hash_obj(obj)
        if cfg.modo == "evidencia" and marca is not None:
            exigir(obj["utc"] > marca or (obj["utc"] == marca and digest == huella),
                   "Retroceso o conflicto de fuente.")
        filas = evaluar(cfg, obj)
        valida = any(fila["estado"] != "sin_datos" for fila in filas)
        marca, huella = obj["utc"], digest
        motivo = "parcial" if any(x["estado"] == "sin_datos" for x in filas) else "vigente"
        if not valida:
            motivo = "sin señal"
    except (OSError, ValueError, RecursionError, OverflowError):
        # No conservar valores crudos, rutas, ni mensajes derivados de los archivos de entrada.
        motivo = "sin señal" if escenario == "silencio" else "ausente, vencida o rechazada"
        filas = evaluar(cfg, {"perfil": perfil, "metricas": {}})
    return dict(activo=activo, perfil=perfil, valida=valida, motivo=motivo, marca=marca,
                huella=huella, controles=filas)


def actualizar(previos, fuentes, ahora, misma_politica):
    casos = dict(previos)
    cambios = []
    for activo, info in fuentes.items():
        for fila in info["controles"]:
            clave = activo + "/" + fila["codigo"]
            estado = fila["estado"]
            previo = casos.get(clave)
            if estado == "cumple":
                if previo and not misma_politica:
                    previo.update(estado="abierto", ultima=ahora, evidencia=None)
                    cambios.append([clave, "revalidar_politica"])
                elif previo and info["marca"] > previo["ultima"]:
                    if previo["estado"] != "para_revision":
                        cambios.append([clave, "para_revision"])
                    previo.update(estado="para_revision", evidencia=info["huella"])
                continue
            if estado == "sin_datos" and previo and previo["causa"] == "desviacion":
                if previo["estado"] == "para_revision":
                    previo.update(estado="abierto", evidencia=None)
                    cambios.append([clave, "reabierto"])
                continue
            if not previo or previo["estado"] != "abierto" or previo["causa"] != estado:
                cambios.append([clave, "abierto" if not previo else "reabierto"])
            casos[clave] = dict(estado="abierto", causa=estado, prioridad=fila["prioridad"],
                                inicio=previo["inicio"] if previo else ahora,
                                ultima=info["marca"] if info["valida"] else ahora,
                                evidencia=info["huella"] if info["valida"] else None,
                                accion=fila["accion"] if estado == "desviacion" else "Restablecer evidencia válida.")
    return casos, cambios


def ejecutar(cfg, escenario=None, programado=False):
    exigir((cfg.modo == "evidencia" and escenario is None) or
           (cfg.modo == "simulacion" and escenario in ("incidente", "normal", "silencio")),
           "Escenario no permitido para este modo.")
    with transaccion(cfg, True) as db:
        ahora = reloj()
        exigir(cfg.hasta is None or ahora < cfg.hasta, "Ventana de evidencia vencida.")
        exigir(not pausado(db), "Supervisión pausada.")
        periodo = cfg.limites["intervalo_segundos"]
        turno = ahora // periodo if programado else None
        if programado and db.execute("SELECT 1 FROM diario WHERE turno=?", (turno,)).fetchone():
            return None
        previo = ultimo(db, ["ciclo", "revision"])
        anterior = previo["datos"] if previo else {}
        origen = anterior.get("fuentes", {})
        fuentes = {k: fuente(cfg, k, ahora, escenario, origen.get(k, {})) for k in cfg.activos}
        misma = bool(previo and previo["politica"] == cfg.huella and previo["version"] == revision())
        casos, cambios = actualizar(anterior.get("casos", {}), fuentes, ahora, misma)
        filas = [r for f in fuentes.values() for r in f["controles"]]
        resumen = {k: sum(r["estado"] == k for r in filas) for k in ESTADOS}
        ensayo = laboratorio(cfg.sede) if cfg.modo == "simulacion" else None
        datos = dict(escenario=escenario, fuentes=fuentes, casos=casos, cambios=cambios,
                     resumen=resumen, laboratorio=ensayo, evaluado=ahora)
        exigir(cfg.hasta is None or reloj() < cfg.hasta, "Ventana de evidencia vencida.")
        return guardar(db, cfg, "ciclo", ahora, datos, turno)


def revisar(cfg, clave, operador, referencia):
    exigir(all(ALIAS.fullmatch(x) for x in (operador, referencia)), "Alias de revisión inválido.")
    with transaccion(cfg, True) as db:
        ahora = reloj()
        previo = ultimo(db, ["ciclo", "revision"])
        exigir(previo and not pausado(db) and previo["politica"] == cfg.huella and
               previo["version"] == revision() and (cfg.hasta is None or ahora < cfg.hasta),
               "Se requiere un ciclo vigente con la misma política.")
        datos = previo["datos"]
        caso = datos["casos"].get(clave)
        exigir(caso and caso["estado"] == "para_revision", "El caso requiere un retest conforme.")
        activo = clave.split("/")[0]
        f = datos["fuentes"][activo]
        exigir(f["valida"] and f["huella"] == caso["evidencia"] and
               0 <= ahora-f["marca"] <= cfg.limites["vigencia_segundos"], "Evidencia sin vigencia.")
        if cfg.modo == "evidencia":
            exigir(hash_obj(recibir(cfg, activo, ahora)) == f["huella"], "Hay evidencia nueva. Repite el ciclo.")
        del datos["casos"][clave]
        datos.update(cambios=[[clave, "cerrado"]], revision=dict(caso=clave, operador=operador,
                                                              referencia=referencia, huella=f["huella"]))
        return guardar(db, cfg, "revision", ahora, datos)


def informe(cfg):
    with transaccion(cfg) as db:
        ahora = reloj()
        previo = ultimo(db, ["ciclo", "revision"])
        historial = []
        for row in db.execute("SELECT * FROM diario ORDER BY id DESC LIMIT ?", (HISTORIAL,)):
            item = comprobar(row)
            historial.append(dict(id=item["id"], tipo=item["tipo"], utc=item["utc"],
                                  cambios=item["datos"].get("cambios", []),
                                  resumen=item["datos"].get("resumen"), sha256=row["sha"]))
        datos = previo["datos"] if previo else {}
        vencido = bool(cfg.hasta is not None and ahora >= cfg.hasta)
        caducas = [k for k, f in datos.get("fuentes", {}).items() if not f["valida"] or
                   not 0 <= ahora-f["marca"] <= cfg.limites["vigencia_segundos"]]
        distinto = bool(previo and (previo["politica"] != cfg.huella or previo["version"] != revision()))
        cuerpo = dict(sede=cfg.sede, modo=cfg.modo, pausa=pausado(db), vencido=vencido,
                      no_vigentes=caducas, cambio_version=distinto, historial=historial,
                      evaluacion=datos, politica=cfg.huella, version=revision(), consulta=ahora,
                      evaluacion_id=previo["id"] if previo else None)
        return cuerpo | {"sha256": hash_obj(cuerpo)}
