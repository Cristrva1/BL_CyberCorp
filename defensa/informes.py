"""Informes autocontenidos de solo lectura. No incluyen entradas ni claves."""
from html import escape
import json
from pathlib import Path

from cyber.base import exigir, hash_obj, serial
from .motor import utc


def tabla(columnas, filas):
    th = "".join(f"<th>{escape(col)}</th>" for col in columnas)
    body = "".join("<tr>" + "".join(f"<td>{escape(str(c))}</td>" for c in f) + "</tr>" for f in filas)
    return f'<div class="table"><table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def vigente(inf):
    return bool(inf["evaluacion"] and not (inf["pausa"] or inf["vencido"] or
                                           inf["no_vigentes"] or inf["cambio_version"]))


def conforme(inf):
    d = inf["evaluacion"]
    return (vigente(inf) and not d["casos"] and not d["resumen"]["sin_datos"] and
            not d["resumen"]["desviacion"] and not any(
                f["fallos"] for f in (d["laboratorio"] or {}).get("pruebas", [])))


def pagina(inf):
    datos = inf["evaluacion"]
    exigir(datos, "Falta un ciclo de evaluación.")
    estilo = (Path(__file__).parent / "informe.css").read_text("utf-8-sig")
    sim = inf["modo"] == "simulacion"
    etiqueta = "SIMULACIÓN · SIN CONEXIÓN A ACTIVOS" if sim else "EVIDENCIA LOCAL · USO RESTRINGIDO"
    titulo = "Controles en revisión" if not conforme(inf) else "Controles conformes al corte"
    k = datos["resumen"]
    cifras = [(k["cumple"], "Conformes"), (k["desviacion"], "Desviaciones"),
              (k["sin_datos"], "Sin datos"), (len(datos["casos"]), "Casos sin cerrar")]
    cards = "".join(f"<div><b>{n}</b>{nombre}</div>" for n, nombre in cifras)
    activos, controles = [], []
    for nombre, f in datos["fuentes"].items():
        estado = f["motivo"] if nombre not in inf["no_vigentes"] else "Sin evidencia vigente"
        nv = sum(c["estado"] == "cumple" for c in f["controles"])
        activos.append((nombre, f["perfil"], estado, utc(f["marca"]) if f["marca"] is not None else "—",
                        f"{nv}/{len(f['controles'])}"))
        for c in f["controles"]:
            controles.append((nombre, c["codigo"], c["campo"], c["valor"] if c["valor"] is not None else "—",
                              f'{c["operador"]} {c["limite"]}', c["estado"].replace("_", " ")))
    prioridad = {"critica": 0, "alta": 1, "media": 2}
    casos = sorted(datos["casos"].items(), key=lambda x: prioridad[x[1]["prioridad"]])
    alertas = [(i, c["prioridad"], c["causa"].replace("_", " "), c["estado"].replace("_", " "),
                utc(c["inicio"]), c["accion"]) for i, c in casos]
    timeline = [(r["id"], utc(r["utc"]), r["tipo"], len(r["cambios"]), r["sha256"][:16])
                for r in inf["historial"]]
    guia = ("Datos generados para comprobar las reglas. Los resultados no describen equipos reales." if sim
            else "Corte basado en exportaciones firmadas. Contrasta la versión y vigencia antes de decidir.")
    avisos = [texto for flag, texto in [
        (inf["pausa"], "Pausa activa."), (inf["vencido"], "Ventana vencida."),
        (inf["no_vigentes"], "Hay fuentes no vigentes."),
        (inf["cambio_version"], "Cambió la política o la versión. Repite la evaluación.")
    ] if flag]
    if avisos:
        guia = "Solo histórico. " + " ".join(avisos) + " " + guia
    extra = ""
    if datos["laboratorio"]:
        extra = "<h2>Pruebas de laboratorio</h2>" + tabla(["Módulo", "Correctas", "Total", "Fallos"],
            [(f["laboratorio"], f["correctas"], f["total"], len(f["fallos"]))
             for f in datos["laboratorio"]["pruebas"]])
    return f'''<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none';style-src 'unsafe-inline'">
<title>CyberCorp · Informe de defensa</title><style>{estilo}</style></head><body>
<header><strong>CyberCorp / Defensa</strong><span>{etiqueta}</span></header>
<main><p class="meta">{escape(inf["sede"])} &nbsp; / &nbsp; CICLO {inf["evaluacion_id"]} &nbsp; / &nbsp; {utc(datos["evaluado"])}</p>
<h1>{titulo}</h1><p>{guia}</p><section>{cards}</section>
<h2>Cola de atención</h2>
{tabla(["Activo y control", "Prioridad", "Causa", "Estado", "Desde", "Próximo paso"], alertas) if alertas else "<p>Sin casos registrados en este corte.</p>"}
<h2>Fuentes</h2>{tabla(["Alias", "Perfil", "Evidencia", "Última válida UTC", "Conformes al corte"], activos)}
{extra}<h2>Detalle del último ciclo</h2>
{tabla(["Activo", "Control", "Métrica", "Observado", "Objetivo", "Resultado"], controles)}
<h2>Bitácora reciente</h2>{tabla(["ID", "UTC", "Operación", "Cambios", "SHA-256 parcial"], timeline)}
<footer>SHA-256 del informe JSON · {inf["sha256"]}</footer></main></body></html>'''


def exportar(info, destino):
    html = pagina(info)
    destino.mkdir(parents=True, exist_ok=False)
    (destino / "informe.json").write_bytes((serial(info) + "\n").encode())
    (destino / "informe.html").write_bytes(html.encode())


def verificar(path):
    info = json.loads(path.read_bytes())
    digest = info.pop("sha256")
    exigir(digest == hash_obj(info), "La huella del informe no coincide.")
    return digest
