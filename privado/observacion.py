"""Corte manual sin despacho. Solo lecturas locales y GET de la integración autorizada."""
from contextlib import closing
from datetime import datetime
from pathlib import Path
import json
import re
import sqlite3
import sys
import time
import tomllib

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from cyber.base import exigir, hash_obj, serial
from defensa import motor
from defensa.politica import unico
from privado import corte

LOCALES = {"equipo": "endpoint", "cuentas": "cuentas_locales", "motor": "motor_local",
           "diario": "diario", "aplicacion": "integracion", "dependencias": "nube"}
REMOTOS = {"alojamiento": "plataforma", "vps": "plataforma",
           "proyectos": "plataforma", "estadisticas": "postgres", "bitacora": "telemetria"}


def diario(path, sede, timeout, max_bytes):
    # Evitar la creación de archivos compartidos de un diario WAL.
    exigir(path.is_file() and path.resolve() == path and
           not any(Path(str(path)+s).exists() for s in ("-wal", "-shm", "-journal")), "Base en uso.")
    fin = time.monotonic() + timeout
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro", uri=True, timeout=timeout)) as db:
        db.row_factory = sqlite3.Row
        db.set_progress_handler(lambda: int(time.monotonic() > fin), 1000)
        db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, max_bytes)
        db.execute("PRAGMA query_only=ON")
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("BEGIN")
        exigir(db.execute("PRAGMA journal_mode").fetchone()[0] != "wal" and
               db.execute("PRAGMA user_version").fetchone()[0] == motor.VERSION and
               tuple(db.execute("SELECT sede,modo FROM contexto").fetchone()) == (sede, "evidencia"),
               "Base ajena.")
        if db.execute("PRAGMA quick_check(1)").fetchone()[0] != "ok":
            return {"integridad_sqlite": False}
        anterior, n = None, 0
        try:
            for n, fila in enumerate(db.execute("SELECT * FROM diario ORDER BY id"), 1):
                if time.monotonic() > fin:
                    raise TimeoutError()
                obj = motor.comprobar(fila)
                if (obj["id"], obj["anterior"], obj["sede"], obj["modo"]) != (n, anterior, sede, "evidencia"):
                    return {"integridad_sqlite": True, "cadena_valida": False}
                anterior = fila["sha"]
        except (ValueError, KeyError, TypeError, RecursionError):
            return {"integridad_sqlite": True, "cadena_valida": False}
        return {"integridad_sqlite": True, "cadena_valida": True if n else None}


def contenedores(con, contexto):
    cli = [con["docker"], "--context", contexto]
    host = corte.proceso(con, cli + ["context", "inspect", contexto, "--format", "{{.Endpoints.docker.Host}}"])
    exigir(re.fullmatch(rb"npipe:/{2,4}\./pipe/[a-zA-Z0-9_-]+", host), "Solo motor local.")
    estados = corte.proceso(con, cli + ["ps", "--format", "{{.HealthStatus}}"]).splitlines()
    exigir(set(estados) <= {b"none", b"starting", b"healthy", b"unhealthy"}, "Sonda no reconocida.")
    total = estados.count(b"unhealthy")
    return {"motor_responde": True, "sin_sonda": estados.count(b"none") if estados else None,
            "contenedores_no_saludables":
            total if total or (b"healthy" in estados and b"starting" not in estados) else None}


def integracion(con, workflow, rama):
    ruta = corte.comprobar_repo(con, "origen")
    respuesta = corte.api(con, f"{ruta}/actions/workflows/{workflow}/runs?branch={rama}&event=push&per_page=1",
                          ".workflow_runs[0] | {status,conclusion,repo:.repository.id,head_branch,event,head_sha}")
    run = json.loads(respuesta, object_pairs_hook=unico)
    exigir(run["repo"] == con["origen"]["id"] and run["head_branch"] == rama and run["event"] == "push"
           and run["status"] == "completed" and run["conclusion"] in ("success", "failure", "timed_out")
           and re.fullmatch("[0-9a-f]{40}", run["head_sha"])
           and corte.api(con, ruta+"/branches/"+rama, ".commit.sha").decode() == run["head_sha"],
           "Sin resultado de la revisión vigente.")
    return {"ultimo_push_correcto": run["conclusion"] == "success"}


def preparar(d, piloto, cfg):
    exigir(d.is_absolute() and piloto.is_absolute() and not d.is_relative_to(piloto)
           and not piloto.is_relative_to(d) and not d.is_relative_to(RAIZ)
           and cfg.modo == "evidencia" and cfg.ruta == d/"datos"
           and cfg.activos == LOCALES | REMOTOS, "Alcance incorrecto.")
    con = corte.leer_conexion(piloto)
    origen = tomllib.loads((piloto/"evidencia.privado.toml").read_text("utf-8-sig"))
    contrato = json.loads((d/"origen.privado.json").read_bytes(), object_pairs_hook=unico)
    exigir(cfg.hasta <= datetime.fromisoformat(origen["hasta_utc"]).timestamp()
           and set(contrato) == {"rama", "workflow", "contexto", "huella"}
           and re.fullmatch(r"[\w-]{1,64}", contrato["rama"], re.ASCII)
           and re.fullmatch(r"[\w-]{1,64}\.ya?ml", contrato["workflow"], re.ASCII)
           and contrato["contexto"] in ("default", "desktop-linux")
           and re.fullmatch("[a-z][a-z0-9_-]{0,31}", origen["sede"])
           and origen["datos"] == "datos" and origen["modo"] == "evidencia"
           and contrato["huella"] == hash_obj([str(piloto), con["origen"], origen["sede"],
                                               contrato["rama"], contrato["workflow"], contrato["contexto"]]),
           "Origen distinto.")
    base = piloto/"datos"/(origen["sede"]+"-evidencia.sqlite3")
    exigir(base.is_file() and base.resolve() == base and
           not any(Path(str(base)+s).exists() for s in ("-wal", "-shm", "-journal")), "Diario de referencia ausente.")
    with closing(sqlite3.connect(base.as_uri()+"?mode=ro", uri=True, timeout=cfg.limites["timeout_segundos"])) as db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA query_only=ON")
        db.execute("PRAGMA trusted_schema=OFF")
        exigir(not motor.pausado(db), "Piloto pausado.")
    return {
        "equipo": lambda: corte.equipo(con),
        "cuentas": lambda: json.loads(corte.proceso(con, [con["pwsh"], "-NoProfile", "-NonInteractive",
                          "-File", str(RAIZ/"privado/cuentas.ps1")]), object_pairs_hook=unico),
        "motor": lambda: contenedores(con, contrato["contexto"]),
        "aplicacion": lambda: integracion(con, contrato["workflow"], contrato["rama"]),
        "dependencias": lambda: corte.dependabot(con),
        "diario": lambda: diario(base, origen["sede"], cfg.limites["timeout_segundos"], cfg.limites["max_bytes"]),
    }


def vincular(d, piloto, cfg, rama, workflow, contexto):
    exigir(not d.is_relative_to(RAIZ) and not d.is_relative_to(piloto)
           and not piloto.is_relative_to(d) and cfg.hasta > motor.reloj(), "Destino no permitido.")
    origen = tomllib.loads((piloto/"evidencia.privado.toml").read_text("utf-8-sig"))
    con = corte.leer_conexion(piloto)
    contrato = dict(rama=rama, workflow=workflow, contexto=contexto,
                    huella=hash_obj([str(piloto), con["origen"], origen["sede"], rama, workflow, contexto]))
    with (d/"origen.privado.json").open("x", encoding="utf8") as f:
        f.write(serial(contrato))
    preparar(d, piloto, cfg)


def observar(cfg, lectores, externo):
    exigir(cfg.modo == "evidencia" and cfg.hasta > motor.reloj() and set(lectores) == LOCALES.keys()
           and cfg.activos == LOCALES | REMOTOS and type(externo) is dict
           and externo.keys() <= REMOTOS.keys(), "Alcance incorrecto.")
    def leer(alias, perfil):
        if alias in REMOTOS:
            paquete = externo[alias]
            exigir(set(paquete) == {"sede", "utc", "metricas"} and paquete["sede"] == cfg.sede,
                   "Exportación ajena.")
            return paquete["metricas"], paquete["utc"]
        try:
            return lectores[alias](), motor.reloj()
        except (sqlite3.Error, RecursionError, OverflowError) as exc:
            raise ValueError("Fuente no disponible.") from exc

    motor.inicio(cfg)
    with closing(sqlite3.connect(cfg.ruta/"colector.sqlite3", timeout=0)) as bloqueo:
        bloqueo.execute("BEGIN EXCLUSIVE")
        registro, digest = corte.registrar(cfg, leer)
        exigir(motor.inicio(cfg)["registros"] == registro["id"], "Corte inconsistente.")
        return dict(ciclo=registro["id"], sha256=digest, resumen=registro["datos"]["resumen"])


def main():
    d, piloto = (Path(p).resolve(strict=True) for p in sys.argv[1:3])
    clave = sys.stdin.buffer.readline(128).decode("ascii").strip()
    cfg = corte.politica(d, clave)
    if len(sys.argv) == 6:
        vincular(d, piloto, cfg, *sys.argv[3:])
        return
    lectores = preparar(d, piloto, cfg)
    raw = sys.stdin.buffer.read(4097)
    exigir(len(raw) <= 4096, "Exceso de entrada.")
    externo = json.loads(raw or b"{}", object_pairs_hook=unico)
    print(serial(observar(cfg, lectores, externo)))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        raise SystemExit("Corte incompleto. Revisar alcance, intervalo, permisos y diario.") from None
