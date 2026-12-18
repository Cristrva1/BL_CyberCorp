"""Activación explícita. Nunca registrar una configuración JIT en el host o en argumentos."""
import json
import re
import secrets
import subprocess
import time

from cyber.base import exigir
from privado.corte import api, comprobar_repo, proceso


def docker_local(con):
    host = proceso(con, [con["docker"], "context", "inspect", "--format", "{{.Endpoints.docker.Host}}"]).decode()
    exigir(re.fullmatch(r"npipe:////\./pipe/[A-Za-z0-9_.-]+", host), "Se requiere un motor local.")
    return [con["docker"], "--host", host]


def ejecutar_aislado(con, ruta, run):
    # Solo dar servicio al trabajo del commit revisado y sin otras solicitudes pendientes.
    for estado in ("queued", "in_progress", "waiting"):
        pendientes = json.loads(api(con, ruta + "/actions/runs?status=" + estado, "[.workflow_runs[].id]"))
        exigir(all(x == run for x in pendientes), "Hay otros trabajos.")
    meta = json.loads(api(con, f"{ruta}/actions/runs/{run}", "{head_sha,path,event,run_attempt,head_branch}"))
    exigir(meta == dict(head_sha=con["sha"], path=".github/workflows/acuse.yml", event="workflow_dispatch",
                        run_attempt=1, head_branch="main"), "Ejecución diferente.")
    docker = docker_local(con)
    nombre = "corte-" + secrets.token_hex(8)
    jit = json.loads(api(con, ruta + "/actions/runners/generate-jitconfig", "{runner:.runner.id,encoded_jit_config}",
                         cuerpo=dict(name=nombre, runner_group_id=con["grupo"], labels=["self-hosted", "cybercorp-efimero"],
                                     work_folder="_work")))
    args = [*docker, "run", "--rm", "-i", "--name", nombre, "--pull=never", "--cap-drop=ALL",
            "--security-opt=no-new-privileges", "--memory=1g", "--cpus=1", "--pids-limit=160",
            "--log-driver=none", con["imagen"], "bash", "-ec",
            "read -r ACTIONS_RUNNER_INPUT_JITCONFIG; export ACTIONS_RUNNER_INPUT_JITCONFIG; "
            "exec timeout 160 ./run.sh"]
    try:
        subprocess.run(args, input=(jit["encoded_jit_config"] + "\n").encode("ascii"),
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, timeout=190)
    finally:
        # Si el proceso fue interrumpido, retirar solo el registro efímero creado aquí.
        subprocess.run([*docker, "rm", "-f", nombre], stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, timeout=con["timeout"])
        runners = json.loads(api(con, ruta + "/actions/runners", "[.runners[].id]"))
        if jit["runner"] in runners:
            proceso(con, [con["gh"], "api", "--hostname", "github.com", "-X", "DELETE",
                          ruta + "/actions/runners/" + str(jit["runner"])])
    for _ in range(6):
        estado = api(con, f"{ruta}/actions/runs/{run}", '.conclusion // "pending"')
        if estado != b"pending":
            return estado
        time.sleep(2)
    raise ValueError("Resultado aún incierto.")


def enviar(d, con, entrada):
    version, repo, sha, corte, sello, firma = entrada.split("|")
    exigir(version == "v1" and repo == str(con["destino"]["id"]) and sha == con["sha"]
           and re.fullmatch("[0-9]{10}", corte) and 0 <= time.time() - int(corte) < 300
           and re.fullmatch("[a-f0-9]{64}", sello) and re.fullmatch("[A-Za-z0-9+/]{512}", firma),
           "Acuse incorrecto.")
    ruta = comprobar_repo(con, "destino")
    proceso(con, [*docker_local(con), "image", "inspect", "--format", "{{.Id}}", con["imagen"]])
    solicitud = dict(ref="main", inputs=dict(corte=corte, sello=sello, firma=firma))
    archivo = d / ("envio-" + corte + ".privado.json")
    # Una entrega sin confirmación nunca se reintenta automáticamente.
    with archivo.open("x", encoding="ascii") as f:
        json.dump({"sello": sello, "sha": sha, "estado": "pendiente"}, f)
    respuesta = api(con, ruta + "/actions/workflows/acuse.yml/dispatches", ".workflow_run_id", solicitud)
    exigir(respuesta.isdigit(), "Verificar el despacho.")
    run = int(respuesta)
    def registrar(estado):
        temporal = archivo.with_suffix(".tmp")
        temporal.write_text(json.dumps(dict(sello=sello, sha=sha, run=run, estado=estado)), "ascii")
        temporal.replace(archivo)
    registrar("despachado")
    resultado = ejecutar_aislado(con, ruta, run)
    registrar(resultado.decode("ascii"))
    exigir(resultado == b"success", "Verifica el trabajo.")
    return run
