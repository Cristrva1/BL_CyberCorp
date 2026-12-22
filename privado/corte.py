"""Puente manual. Sin servidor, credenciales en disco plano ni salida de métricas."""
import hmac
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import sqlite3
import tomllib
from contextlib import closing

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from cyber.base import exigir, serial
from defensa import motor
from defensa.informes import exportar, verificar
from defensa.politica import cargar, evaluar, unico

VERSION_API = "2026-03-10"
REPO = r"[a-zA-Z0-9_-]+/[a-zA-Z0-9_.-]+"


def leer_conexion(d):
    con = json.loads((d / "conexion.privado.json").read_bytes(), object_pairs_hook=unico)
    exigir(set(con) == {"python", "pwsh", "gh", "docker", "origen", "destino", "sha", "timeout", "imagen", "grupo"},
           "Contrato de conexión incorrecto.")
    for clave in ("python", "gh", "pwsh", "docker"):
        ruta = Path(con[clave])
        exigir(ruta.is_absolute() and ruta.is_file() and not str(ruta).startswith("\\\\"), "Ejecutable local requerido.")
    for clave in ("origen", "destino"):
        repo = con[clave]
        exigir(set(repo) == {"nombre", "id"} and re.fullmatch(REPO, repo["nombre"])
               and repo["nombre"].split("/")[1] not in (".", "..")
               and type(repo["id"]) is int and repo["id"] > 0, "Repositorio inválido.")
    exigir(con["origen"]["id"] != con["destino"]["id"] and re.fullmatch("[0-9a-f]{40}", con["sha"])
           and type(con["timeout"]) is int and 1 <= con["timeout"] <= 60
           and type(con["grupo"]) is int and con["grupo"] > 0
           and re.fullmatch(r"ghcr\.io/actions/actions-runner@sha256:[0-9a-f]{64}", con["imagen"]),
           "Configuración no válida.")
    return con


def proceso(con, args, entrada=b""):
    entorno = {k: v for k, v in os.environ.items() if k.upper() in {
        "PATH", "SYSTEMROOT", "WINDIR", "APPDATA", "LOCALAPPDATA", "USERPROFILE", "TEMP", "TMP",
        "PROGRAMDATA", "PROGRAMFILES", "PATHEXT", "HOMEDRIVE", "HOMEPATH", "SYSTEMDRIVE"}}
    entorno.update(GH_PROMPT_DISABLED="1", GH_NO_UPDATE_NOTIFIER="1", GH_NO_TELEMETRY="1")
    r = subprocess.run(args, input=entrada, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                       timeout=con["timeout"], env=entorno, check=True)
    exigir(len(r.stdout) <= 65536, "Respuesta inesperada.")
    return r.stdout.strip()


def api(con, ruta, consulta=None, cuerpo=None, paginas=False):
    args = [con["gh"], "api", "--hostname", "github.com", "-H", "X-GitHub-Api-Version: " + VERSION_API, ruta]
    if paginas:
        args.append("--paginate")
    if consulta:
        args.extend(["--jq", consulta])
    if cuerpo is not None:
        args.extend(["--method", "POST", "--input", "-"])
    return proceso(con, args, b"" if cuerpo is None else serial(cuerpo).encode())


def comprobar_repo(con, clave):
    repo = con[clave]
    ruta = "repos/" + repo["nombre"]
    meta = json.loads(api(con, ruta, "{id,full_name,visibility,default_branch,archived}"))
    exigir(meta["id"] == repo["id"] and meta["full_name"] == repo["nombre"]
           and not meta["archived"], "Destino incorrecto.")
    if clave == "destino":
        exigir(meta["visibility"] == "private" and meta["default_branch"] == "main", "Destino no privado.")
        exigir(api(con, ruta + "/branches/main", "select(.protected == true) | .commit.sha").decode()
               == con["sha"], "Revisión diferente.")
        exigir(api(con, ruta + "/actions/permissions", ".allowed_actions") == b"local_only", "Revisar permisos.")
        exigir(api(con, ruta + "/collaborators?per_page=2", "length") == b"1", "Revisar acceso.")
    return ruta


def dependabot(con):
    ruta = comprobar_repo(con, "origen")
    api(con, ruta + "/vulnerability-alerts")
    lineas = api(con, ruta + "/dependabot/alerts?state=open&severity=critical&per_page=100",
                 'if type=="array" then length else error("formato") end', paginas=True).splitlines()
    exigir(lineas and all(x.isdigit() and int(x) <= 100 for x in lineas), "Conteo no válido.")
    return {"avisos_criticos_abiertos": sum(map(int, lineas))}


def equipo(con):
    datos = proceso(con, [con["pwsh"], "-NoProfile", "-NonInteractive", "-File", str(RAIZ / "privado/equipo.ps1")])
    return json.loads(datos, object_pairs_hook=unico)


def publicar(cfg, alias, metricas, marca):
    obj = dict(sede=cfg.sede, activo=alias, perfil=cfg.activos[alias], utc=marca, metricas=metricas)
    evaluar(cfg, obj)
    obj["firma"] = hmac.digest(cfg.clave, serial(obj).encode(), "sha256").hex()
    contenido = serial(obj).encode()
    exigir(len(contenido) <= cfg.limites["max_bytes"], "Excede límite.")
    carpeta = cfg.ruta / "entradas"
    carpeta.mkdir(exist_ok=True)
    exigir(carpeta.resolve() == carpeta, "Directorio desviado.")
    with tempfile.NamedTemporaryFile(dir=carpeta, delete=False) as tmp:
        tmp.write(contenido)
    Path(tmp.name).replace(carpeta / (alias + ".json"))


def recolectar(cfg, con):
    lectores = {"endpoint": equipo, "nube": dependabot}
    exigir(cfg.modo == "evidencia" and set(cfg.activos.values()) <= lectores.keys()
           and len(cfg.activos) == len(set(cfg.activos.values())) and motor.reloj() < cfg.hasta,
           "Alcance incorrecto.")
    motor.inicio(cfg)
    # El bloqueo cubre también la transferencia de archivos al ciclo y su exportación.
    with closing(sqlite3.connect(cfg.ruta / "colector.sqlite3", timeout=0)) as bloqueo:
        bloqueo.execute("BEGIN EXCLUSIVE")
        return ciclo(cfg, con, lectores)


def ciclo(cfg, con, lectores):
    registro, digest = registrar(cfg, lambda alias, perfil: (lectores[perfil](con), motor.reloj()))
    sello = hmac.digest(cfg.clave, ("acuse-v1|" + digest).encode(), "sha256").hex()
    return f"v1|{con['destino']['id']}|{con['sha']}|{registro['utc']}|{sello}"


def registrar(cfg, leer):
    """Ejecutar bajo el bloqueo del colector. La fuente conserva su hora original."""
    with motor.transaccion(cfg, True) as db:
        exigir(not motor.pausado(db), "Pausa.")
        turno = motor.reloj() // cfg.limites["intervalo_segundos"]
        exigir(not db.execute("SELECT 1 FROM diario WHERE turno=?", (turno,)).fetchone(), "Corte ya registrado.")
        for alias, perfil in cfg.activos.items():
            try:
                datos, marca = leer(alias, perfil)
                exigir(type(marca) is int and 0 <= motor.reloj()-marca <= cfg.limites["vigencia_segundos"],
                       "Marca de lectura incorrecta.")
                evaluar(cfg, {"perfil": perfil, "metricas": datos})
            except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError):
                datos, marca = {}, motor.reloj()  # Invalidar incluso si la señal anterior aún no vencía.
            publicar(cfg, alias, datos, marca)
    registro = motor.ejecutar(cfg, programado=True)
    exigir(registro is not None, "Turno duplicado.")
    info = motor.informe(cfg)
    exigir(info["evaluacion_id"] == registro["id"] and not info["pausa"] and not info["vencido"], "Corte cambió.")
    destino = cfg.ruta / "reportes" / str(registro["id"])
    exigir(destino.resolve() == destino, "Destino desviado.")
    exportar(info, destino)
    digest = verificar(destino / "informe.json")
    exigir(digest == info["sha256"], "Informe diferente.")
    return registro, digest


def politica(d, clave):
    path = d / "evidencia.privado.toml"
    var = tomllib.loads(path.read_text("utf-8-sig"))["clave_env"]
    exigir(re.fullmatch(r"CYBERCORP_[A-Z0-9_]{1,64}", var) and var not in os.environ, "Clave ambigua.")
    os.environ[var] = clave
    try:
        cfg = cargar(path)
    finally:
        del os.environ[var]
    exigir(cfg.ruta == d / "datos", "Destino fuera de custodia.")
    return cfg


if __name__ == "__main__":
    try:
        directorio = Path(sys.argv[1]).resolve(strict=True)
        exigir(not directorio.is_relative_to(RAIZ), "Usar otro directorio.")
        conexion = leer_conexion(directorio)
        entrada = sys.stdin.buffer.readline(1024).decode("ascii").strip()
        if sys.argv[2] == "evaluar":
            print(recolectar(politica(directorio, entrada), conexion))
        elif sys.argv[2] == "enviar":
            from privado.entrega import enviar
            print(enviar(directorio, conexion, entrada))
        else:
            raise ValueError()
    except Exception:
        raise SystemExit("Operación privada incompleta.") from None
