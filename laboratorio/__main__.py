"""Entornos desechables con imágenes locales fijadas y sin montajes del host."""
import argparse
import json
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import time
import tomllib

from cyber.base import exigir, hash_obj, serial, sha
from defensa.politica import unico

BASE = Path(__file__).resolve().parent
PYTHON = "python@sha256:9ef1a599f863231c3d91e941389bfdc4a2d6070557243d54df1a4e57015b960e"
POSTGRES = "postgres@sha256:b0f9560a2de083e2cc7382e75f808c7381a32852a7ec49117deedb300e552b24"
REDIS = "redis@sha256:858f009f9709ce576febc734aa78b8f6d624b82571f9ddb6bda4377c833b3499"
PRUEBAS = {
    "aplicacion.py": (PYTHON,
        "65534:65534", "python", ["-I", "-B", "-S", "-"],
        "http aislamiento revocacion cookie brecha reingesta duplicado conflicto firma"),
    "postgres.sh": (POSTGRES,
        "postgres", "sh", ["-se"],
        "rls observador escritura_denegada copia_alterada_rechazada restauracion permisos_restaurados"),
    "sondas.py": (PYTHON, "65534:65534", "python", ["-I", "-B", "-S", "-"],
        "disponibilidad tiempo_acotado credencial cuota tamano duplicidad_json persistencia_alerta retest"),
    "redis.sh": (REDIS, "65534:65534", "sh", ["-se"],
        "alcance_redis escritura_redis unicidad caducidad reinicio_aof acl_reinicio"),
    "recuperacion.sh": (POSTGRES, "postgres", "sh", ["-se"],
        "copia_fisica manifiesto arranque_alterno integridad_filas limite_recuperado rol_recuperado"),
}


def cargar(path):
    c = tomllib.loads(path.read_text("utf-8-sig"))
    limites = {"timeout_segundos": (10, 180), "memoria_mib": (320, 1024), "cpu": (1, 2), "procesos": (48, 128)}
    exigir(set(c) == limites.keys() | {"contexto"} and c["contexto"] in ("default", "desktop-linux")
           and all(type(c[k]) is int and a <= c[k] <= b for k, (a, b) in limites.items()), "Configuración inválida.")
    return c


def ejecutar(c, cli, archivo):
    imagen, usuario, programa, args, pruebas = PRUEBAS[archivo]
    nombre = "cybercorp-lab-"+secrets.token_hex(12)
    cmd = [*cli, "run", "--name", nombre, "--rm", "--pull=never", "-i", "--network", "none",
           "--read-only", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
           "--user", usuario, "--tmpfs", "/tmp:rw,noexec,nosuid,nodev,size=32m",
           "--memory", f"{c['memoria_mib']}m", "--cpus", str(c["cpu"]), "--pids-limit", str(c["procesos"])]
    if imagen == POSTGRES:
        cmd += ["--tmpfs", "/var/lib/postgresql/data:rw,noexec,nosuid,nodev,size=192m,uid=70,gid=70,mode=0700"]
    if imagen == REDIS:
        cmd += ["--tmpfs", "/data:rw,noexec,nosuid,nodev,size=32m,uid=65534,gid=65534,mode=0700"]
    cmd += ["--entrypoint", programa, imagen, *args]
    inicio = time.monotonic()
    try:
        r = subprocess.run(cmd, input=(BASE/archivo).read_bytes()+b"\n", timeout=c["timeout_segundos"],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True)
    except subprocess.TimeoutExpired:
        # Solo se retira el contenedor con nombre aleatorio de esta ejecución.
        subprocess.run([*cli, "rm", "-f", nombre], timeout=15, capture_output=True)
        raise
    exigir(len(r.stdout) <= 4096, "Exceso de salida.")
    obj = json.loads(r.stdout, object_pairs_hook=unico)
    exigir(type(obj) is dict and set(obj) == set(pruebas.split()) and all(v is True for v in obj.values()),
           "Verificación incompleta.")
    return dict(imagen=imagen, comprobaciones=obj, milisegundos=round((time.monotonic()-inicio)*1000))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("salida", type=Path)
    p.add_argument("--config", type=Path, default=BASE.parent/"config/laboratorio.toml")
    args = p.parse_args()
    c = cargar(args.config)
    exe = shutil.which("docker")
    exigir(exe and not args.salida.exists() and args.salida.parent.is_dir(), "Comprueba Docker y la ruta nueva.")
    cli = [exe, "--context", c["contexto"]]
    host = subprocess.check_output([*cli, "context", "inspect", c["contexto"], "--format",
                                    "{{.Endpoints.docker.Host}}"], timeout=10, stderr=subprocess.DEVNULL).strip()
    exigir(re.fullmatch(rb"npipe:/{2,4}\./pipe/[\w-]+|unix:///[\w/.-]+", host), "Solo Docker local.")
    revision = hash_obj({k: sha(BASE/k) for k in [*PRUEBAS, "__main__.py"]})
    resultado = dict(modo="sintetico", utc=int(time.time()), version=revision, politica=hash_obj(c),
                     ejercicios={k: ejecutar(c, cli, k) for k in PRUEBAS})
    resultado["sha256"] = hash_obj(resultado)
    with args.salida.open("x", encoding="utf8") as f:
        f.write(serial(resultado)+"\n")
    print("Laboratorios verificados ·", resultado["sha256"])


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.SubprocessError):
        raise SystemExit("Laboratorio incompleto. Revisar motor local, imágenes, límites y salida nueva.") from None
