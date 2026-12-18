"""Reglas del expediente. La única entrada es un comando del operador local."""
import json
import re
import sqlite3
import uuid
from contextlib import closing
from datetime import datetime, timedelta, timezone

from . import auditoria, blue, flujo, purple
from .base import ROOT, artefacto, exigir, hash_obj, leer, serial

ACCIONES = {
    "iniciar": "facilitador analista revisor objetivo", "pausar": "motivo",
    "reanudar": "confirmacion", "flujo": "", "auditoria": "", "ronda": "",
    "clasificar": "respuestas", "caso": "evento severidad hechos decision recuperacion",
    "retest": "", "revision": "dictamen residual", "archivar": "motivo",
}
CLASES = ("registro", "alerta", "revision_manual")
LABS = ("flujo", "auditoria", "purple", "caso", "retest")
ROLES = {"clasificar": "analista", "caso": "analista", "revision": "revisor"}
UNIDADES = [line.strip("|").split("|")[:3] for line in
            (ROOT / "Material-de-Arranque.md").read_text("utf-8").splitlines()
            if re.match(r"^\| [A-Z]+-\d+ ", line)]
UNIDADES = [(i.strip(), c.strip()) for i, _, c in UNIDADES]
RESPONSABLES = {"WEB": "Portal", "API": "Aplicación", "DATA": "Privacidad", "IAM": "Identidad",
                 "INT": "Integraciones", "CLD": "Plataforma", "CI": "Entrega", "DEP": "Suministro",
                 "OBS": "Blue", "REC": "Continuidad", "IR": "Comandante", "AI": "Conectores"}


def ahora():
    return datetime.now(timezone.utc)


def validar(accion, datos):
    exigir(isinstance(accion, str) and accion in ACCIONES and type(datos) is dict
           and set(datos) == set(ACCIONES[accion].split()), "Acción o campos incorrectos.")
    for k, v in datos.items():
        if k == "respuestas":
            exigir(type(v) is dict and all(x in CLASES for x in v.values()), "Clasificación inválida.")
        else:
            exigir(isinstance(v, str) and 1 <= len(v.strip()) <= 480 and v.isprintable(),
                   f"Revisa el campo {k}. Usa una línea de hasta 480 caracteres.")
    if accion == "iniciar":
        roles = [datos[k] for k in ("facilitador", "analista", "revisor")]
        exigir(all(re.fullmatch("[A-Za-z][A-Za-z0-9_-]{1,29}", r) for r in roles)
               and len(set(r.lower() for r in roles)) == 3, "Usa tres alias ficticios distintos.")


def acta(cfg, grupo, datos, fecha, digest):
    return dict(**datos, id=uuid.uuid4().hex, espacio=grupo, artefacto=digest,
                inicio=fecha.isoformat(), fin=(fecha + timedelta(hours=cfg.ventana_horas)).isoformat(),
                aprobador="Patrocinio de curso (simulado)", suplente="White suplente · canal de aula",
                ambiente="Local · práctica supervisada", activos="Portal, panel, CRM y snapshot ficticios",
                identidades="Roles del kit y perfiles declarativos. Datos sintéticos del curso.",
                metodos="Pruebas locales, lectura de copia, mesa, recuperación aislada",
                terceros="Ninguno. Excluidos sistemas externos y producción.",
                custodia="White · SQLite local y exportación manual. Revisar conservación al cierre.",
                parada="Pausar ante datos reales, alcance dudoso o pérdida de señales. Verificar estabilidad.",
                cierre="Dueño de riesgo ficticio y revisor. Sin aceptación institucional.")


def retest():
    materiales = auditoria.ejecutar()["detalle"]
    original = json.loads((ROOT / "agentes/ejemplo/snapshot/logging-config.json").read_text("utf-8"))
    copia = {**original, "mask_fields": ["customer_email"]}
    ejemplo = {"request_id": "REQ-01", "customer_email": "prueba@example.invalid", "extra": "omitido"}

    def emitir(config):
        return {k: "***" if k in config["mask_fields"] else ejemplo[k]
                for k in config["include_request_fields"]}

    antes, despues = emitir(original), emitir(copia)
    controles = [("Reproducir H-01", True, antes.get("customer_email") == ejemplo["customer_email"]),
                 ("Enmascarar en la copia", "***", despues.get("customer_email")),
                 ("Conservar correlación", "REQ-01", despues.get("request_id")),
                 ("Omitir otro campo", False, "extra" in despues)]
    return {"resumen": "H-01 · Máscara ensayada sobre una copia en memoria. H-02 sigue pendiente.",
            "pruebas": [dict(unidad="DATA-01", nombre=n, esperado=str(a), observado=str(b), ok=a == b)
                        for n, a, b in controles],
            "detalle": {"fuente": materiales["revision"], "original": hash_obj(original),
                        "revision": hash_obj(copia), "cambio": copia, "salida": despues,
                        "reversion": "Descartar la copia. El snapshot conserva la configuración inicial."}}


def traza_blue(detalle):
    secuencia = [("alta", "creado"), ("panel", "permitido"), ("panel", "denegado"),
                 ("crm", "incierto"), ("crm", "confirmado")]
    origen = detalle["correlacion"]
    pendientes = secuencia.copy()
    for evento in detalle["auditoria"]:
        if (pendientes and evento["correlacion"] == origen and
                (evento["accion"], evento["resultado"]) == pendientes[0]):
            pendientes.pop(0)
    return dict(correlacion=origen, completa=not pendientes, faltan=[list(p) for p in pendientes],
                regla="OBS-LEAD-01 · alta, lectura, denegación, acuse incierto y confirmación")


def cobertura(s):
    rows = []
    for unidad, control in UNIDADES:
        lab = {"IAM-01": "purple", "OBS-01": "purple", "IR-01": "caso"}.get(unidad, "flujo")
        pruebas = [p for p in s["informes"].get(lab, {}).get("pruebas", []) if p["unidad"] == unidad]
        motivo, estado = "Falta ejecutar la práctica.", "pendiente"
        refs = [s["refs"][lab]] if lab in s["refs"] else []
        if pruebas:
            correctas = sum(p["ok"] for p in pruebas)
            motivo = f"{correctas}/{len(pruebas)} comprobaciones locales."
            estado = "demostrada" if correctas == len(pruebas) else "parcial"
            if unidad == "OBS-01":
                refs.extend(s["refs"][k] for k in ("flujo", "caso") if k in s["refs"])
                if not any(i["evento"] == "E-01" and i.get("ticket") for i in s["cola"]) or not s["informes"].get("flujo", {}).get(
                        "detalle", {}).get("blue", {}).get("completa"):
                    estado, motivo = "parcial", motivo + " Falta el caso o la traza completa del lead."
            if unidad == "DATA-01":
                refs.extend(s["refs"][k] for k in ("auditoria", "retest", "revision") if k in s["refs"])
                if (s.get("revision") or {}).get("dictamen") != "aceptar":
                    estado, motivo = "parcial", "Falta contrastar la máscara H-01 y revisar el retest."
        rows.append(dict(id=unidad, control=control, estado=estado, motivo=motivo, laboratorio=lab,
                         responsable=RESPONSABLES[unidad.split("-")[0]], evidencia=", ".join(f"v{x}" for x in refs)))
    return rows


def estado(eventos):
    s = dict(fase="borrador", informes={}, refs={}, ronda=0, respuestas={}, senales=None,
             version=eventos[-1]["version"] if eventos else 0, acta=None, bitacora=[], cola=[])
    for e in eventos:
        a, d, r = e["accion"], e["datos"], e["resultado"]
        if a == "iniciar":
            s.update(fase="activo", informes={}, refs={}, ronda=0, respuestas={}, senales=None,
                     acta=r, revision=None, bitacora=[], inicio_ronda=None, triage_segundos=None, cola=[], entregas=[])
        elif a in ("pausar", "reanudar", "archivar"):
            s["fase"] = {"pausar": "pausa", "reanudar": "activo", "archivar": "archivado"}[a]
        elif a == "ronda":
            s["entregas"].append([e["utc"], r])
            s["ronda"] += 1
            s["senales"] = r
            if s["ronda"] == 1:
                s["inicio_ronda"] = e["utc"]
        elif a == "clasificar":
            s["respuestas"].update(d["respuestas"])
            s["senales"] = None
            if s["ronda"] == 1:
                s["triage_segundos"] = round((datetime.fromisoformat(e["utc"]) -
                                              datetime.fromisoformat(s["inicio_ronda"])).total_seconds(), 3)
            if r:
                for item in r["detalle"]["clasificaciones"]:
                    if item["observado"] != "registro":
                        s["cola"].append(dict(evento=item["event_id"], regla="DET-IAM-01",
                                             clasificacion=item["observado"], decision=item["respuesta"],
                                             responsable=s["acta"]["analista"], estado="pendiente"))
        elif a == "caso":
            for item in s["cola"]:
                if item["evento"] == d["evento"]:
                    item.update(estado=d["decision"], ticket=r["detalle"]["ticket"])
        elif a == "revision":
            s["revision"] = d
            s["refs"]["revision"] = e["version"]
        if a in LABS or (a == "clasificar" and r):
            lab = "purple" if a == "clasificar" else a
            s["informes"][lab] = r
            s["refs"][lab] = e["version"]
            if a == "retest":
                s["revision"] = None
                s["refs"].pop("revision", None)
        s["bitacora"].append({k: e[k] for k in ("version", "utc", "actor", "accion", "sha256", "datos")})
    s["cobertura"] = cobertura(s)
    s["expedientes"] = sum(e["accion"] == "iniciar" for e in eventos)
    s["resumen"] = resumen(s)
    return s


def resumen(s):
    informes = s["informes"]
    verificadas = sum(r["estado"] == "demostrada" for r in s["cobertura"])
    pruebas = [p for r in informes.values() for p in r["pruebas"]]
    faltantes = [r["id"] for r in s["cobertura"] if r["estado"] != "demostrada"]
    pendientes = [x["evento"] for x in s["cola"] if x["estado"] == "pendiente"]
    acciones = []
    if faltantes:
        acciones.append("Completar o repetir controles con evidencia pendiente o parcial.")
    if pendientes:
        acciones.append("Consultar al dueño de identidad por " + ", ".join(pendientes) + ".")
    if "auditoria" in informes:
        acciones.append("H-02 · Solicitar la política efectiva de plataforma.")
        if (s.get("revision") or {}).get("dictamen") != "aceptar":
            acciones.append("H-01 · Ensayar y revisar la máscara en una copia.")
    return {"unidades": f"{verificadas}/{len(s['cobertura'])}",
            "pruebas_correctas": f"{sum(p['ok'] for p in pruebas)}/{len(pruebas)}" if pruebas else None,
            "controles_por_completar": faltantes, "acciones": acciones,
            "alcance": "Práctica local. No acredita producción, firma humana ni aceptación del riesgo."}


def decidir(cfg, grupo, s, accion, d, fecha, digest):
    validar(accion, d)
    fase, informes = s["fase"], s["informes"]
    if accion == "iniciar":
        exigir(fase in ("borrador", "archivado"), "Hay una práctica abierta.")
        return acta(cfg, grupo, d, fecha, digest)
    exigir(fase in ("activo", "pausa"), "Primero abre un acta de práctica.")
    if accion == "archivar":
        return {}
    if accion == "pausar":
        exigir(fase == "activo", "La sesión ya está pausada.")
        return {}
    exigir(s["acta"]["artefacto"] == digest, "Cambió la versión. Archiva y abre otra práctica.")
    exigir(fecha < datetime.fromisoformat(s["acta"]["fin"]), "Ventana vencida. Archiva y abre otra práctica.")
    if accion == "reanudar":
        exigir(fase == "pausa" and d["confirmacion"] == "estable", "White debe confirmar estabilidad.")
        return {}
    exigir(fase == "activo", "White ha pausado la práctica.")
    if accion in ("flujo", "auditoria"):
        exigir(accion not in informes, "La prueba ya consta en este expediente.")
        if accion == "auditoria":
            return auditoria.ejecutar()
        informe = flujo.ejecutar(grupo)
        informe["detalle"]["blue"] = traza_blue(informe["detalle"])
        return informe
    if accion == "ronda":
        exigir(not s["senales"] and s["ronda"] < 3, "Revisa la ronda actual.")
        return purple.ronda(s["ronda"] + 1)
    if accion == "clasificar":
        exigir(s["senales"], "No hay una ronda abierta.")
        ids = {e["event_id"] for e in s["senales"]["eventos"]} - s["respuestas"].keys()
        exigir(ids == d["respuestas"].keys(), "Clasifica exactamente los eventos nuevos de esta ronda.")
        respuestas = s["respuestas"] | d["respuestas"]
        if s["ronda"] < 3:
            return {}
        return blue.completar(purple.ejecutar(respuestas), s["entregas"], respuestas)
    if accion == "caso":
        exigir("purple" in informes and "caso" not in informes, "Completa primero la mesa.")
        exigir(d["evento"] in {i["evento"] for i in s["cola"]} and d["severidad"] in ("SEV1", "SEV2", "SEV3"),
               "Evento o severidad inválida.")
        exigir(d["decision"] in ("escalar", "esperar") and d["recuperacion"] in ("verificada", "pendiente"),
               "Decisión inválida.")
        pares = [("Priorizar la señal sin ticket", "E-01", d["evento"]),
                 ("Elevar al comandante", "escalar", d["decision"]),
                 ("Permisos y auditoría corroborados en mesa", "verificada", d["recuperacion"])]
        return {"resumen": "Caso de práctica registrado. Comunicación y decisiones simuladas.",
                "pruebas": [dict(unidad="IR-01", nombre=n, esperado=a, observado=b, ok=a == b)
                            for n, a, b in pares],
                "detalle": {**d, "ticket": "IR-" + s["acta"]["id"][:8],
                            "responsable": s["acta"]["analista"], "proxima_revision": s["acta"]["fin"],
                            "evidencia": s["refs"]["purple"], "autoridad": "Comandante de mesa",
                            "segundos_desde_primera_senal": (fecha - datetime.fromisoformat(s["inicio_ronda"])).total_seconds()}}
    if accion == "retest":
        exigir("auditoria" in informes and ("retest" not in informes or
               (s["revision"] or {}).get("dictamen") == "devolver"), "Revisa el estado de H-01.")
        return retest()
    exigir("retest" in informes and not s["revision"] and d["dictamen"] in ("aceptar", "devolver"),
           "Hace falta un retest sin dictamen.")
    exigir(d["dictamen"] != "aceptar" or all(p["ok"] for p in informes["retest"]["pruebas"]),
           "Hay regresiones abiertas.")
    return {}


class Aula:
    def __init__(self, cfg):
        self.cfg = cfg
        self.digest = artefacto()

    def eventos(self, grupo):
        with closing(sqlite3.connect(self.cfg.db)) as db:
            return leer(db, self.cfg, grupo)

    def ejecutar(self, grupo, version, accion, datos):
        with closing(sqlite3.connect(self.cfg.db)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            eventos = leer(db, self.cfg, grupo)
            exigir(type(version) is int and version == len(eventos), "Versión desactualizada. Recarga antes de continuar.")
            s = estado(eventos)
            t = ahora()
            exigir(artefacto() == self.digest, "Se modificó el kit. Reinicia el servidor.")
            resultado = decidir(self.cfg, grupo, s, accion, datos, t, self.digest)
            autoridad = resultado if accion == "iniciar" else s["acta"]
            e = dict(sede=self.cfg.sede, espacio=grupo, version=version + 1, accion=accion,
                     utc=t.isoformat(), actor=autoridad[ROLES.get(accion, "facilitador")],
                     expediente=autoridad["id"], datos=datos, resultado=resultado,
                     anterior=eventos[-1]["sha256"] if eventos else None)
            e["sha256"] = hash_obj(e)
            db.execute("INSERT INTO eventos VALUES(?,?,?)", (grupo, version + 1, serial(e)))
            return estado(eventos + [e])
