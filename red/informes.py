"""Informes Red verificables en JSON canónico y HTML autocontenido."""
from __future__ import annotations

import json
import re
from collections import Counter
from html import escape
from pathlib import Path
from typing import Any, Sequence

from cyber.base import hash_obj, serial

from .alcance import Config, instante
from .evidencia import CORRELACION, redactar
from .nucleo.contratos import ResultadoTurno


def _utc_texto(valor: Any = None) -> str:
    return instante(valor).strftime("%Y-%m-%dT%H:%M:%SZ")


def construir_informe(
    *,
    cfg: Config,
    correlacion: str,
    turnos: Sequence[ResultadoTurno],
    manifiesto: dict[str, Any] | None = None,
    utc: Any = None,
    nota: str | None = None,
) -> dict[str, Any]:
    """Construye un informe con huella SHA-256 sobre el cuerpo canónico."""
    if not isinstance(turnos, (list, tuple)) or not all(isinstance(t, ResultadoTurno) for t in turnos):
        raise ValueError("Los turnos del informe deben ser ResultadoTurno.")
    if not isinstance(correlacion, str) or not CORRELACION.fullmatch(correlacion):
        raise ValueError("Correlación de informe inválida.")
    serializados = [turno.a_dict() for turno in turnos]
    estados = Counter(turno.resultado.estado for turno in turnos)
    evidencias = [ref for turno in turnos for ref in turno.evidencia]
    resumen = {
        "resultados": len(turnos),
        "permitidos": sum(1 for turno in turnos if turno.permitido),
        "hallazgos": sum(len(turno.resultado.hallazgos) for turno in turnos),
        "evidencias": len(evidencias),
        "estados": dict(sorted(estados.items())),
    }
    if nota is None:
        solo_laboratorio = all(
            turno.solicitud.activo in cfg.activos
            and cfg.activos[turno.solicitud.activo].entorno.value == "laboratorio"
            for turno in turnos
        )
        nota = (
            "Ejecución de práctica en laboratorio; no acredita producción."
            if solo_laboratorio
            else "La huella acredita coherencia; la custodia externa acredita procedencia."
        )
    cuerpo = {
        "version": 1,
        "tipo": "informe_red",
        "sede": cfg.sede,
        "acta": cfg.acta,
        "responsable": cfg.responsable,
        "modo": cfg.modo.value,
        "correlacion": correlacion,
        "utc": _utc_texto(utc),
        "nota": nota,
        "resumen": resumen,
        "resultados": serializados,
        "manifiesto": redactar(manifiesto) if manifiesto is not None else {},
    }
    return cuerpo | {"huella": hash_obj(cuerpo)}


def verificar_informe(informe: dict[str, Any]) -> bool:
    """Recalcula la huella del informe y detecta cualquier alteración."""
    if not isinstance(informe, dict) or not isinstance(informe.get("huella"), str):
        return False
    cuerpo = {clave: valor for clave, valor in informe.items() if clave != "huella"}
    try:
        return hash_obj(cuerpo) == informe["huella"]
    except (TypeError, ValueError):
        return False


def _tabla(columnas: Sequence[str], filas: Sequence[Sequence[Any]]) -> str:
    encabezado = "".join(f"<th>{escape(col)}</th>" for col in columnas)
    cuerpo = "".join(
        "<tr>" + "".join(f"<td>{escape(str(celda))}</td>" for celda in fila) + "</tr>"
        for fila in filas
    )
    return (
        '<div class="tabla"><table><thead><tr>'
        f"{encabezado}</tr></thead><tbody>{cuerpo}</tbody></table></div>"
    )


def html_informe(informe: dict[str, Any]) -> str:
    """Genera un HTML autocontenido con el JSON del informe embebido y escapado."""
    if not verificar_informe(informe):
        raise ValueError("No se genera HTML de un informe con huella inválida.")
    resumen = informe.get("resumen", {})
    filas_resultados = []
    filas_hallazgos = []
    for turno in informe.get("resultados", []):
        solicitud = turno.get("solicitud", {})
        resultado = turno.get("resultado", {})
        filas_resultados.append([
            solicitud.get("activo", ""),
            solicitud.get("capacidad", ""),
            "sí" if turno.get("permitido") else "no",
            resultado.get("estado", ""),
            len(resultado.get("hallazgos", [])),
            turno.get("correlacion", ""),
        ])
        for hallazgo in resultado.get("hallazgos", []):
            filas_hallazgos.append([
                hallazgo.get("id", ""),
                hallazgo.get("activo", ""),
                hallazgo.get("unidad", ""),
                hallazgo.get("severidad", ""),
                hallazgo.get("estado", ""),
                hallazgo.get("titulo", ""),
                hallazgo.get("observacion", ""),
                ", ".join(hallazgo.get("evidencia", [])),
            ])
    tarjetas = "".join(
        f'<div class="dato"><span>{escape(str(k))}</span><strong>{escape(str(v))}</strong></div>'
        for k, v in sorted(resumen.items()) if k != "estados"
    )
    estados = ", ".join(f"{k}: {v}" for k, v in sorted((resumen.get("estados") or {}).items()))
    manifiesto = informe.get("manifiesto") or {}
    datos_json = json.dumps(
        informe, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).replace("<", "\\u003c")
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Informe Red · {escape(str(informe.get('correlacion', '')))}</title>
<style>
body {{ font-family: system-ui, sans-serif; margin: 2rem; color: #1f2937; background: #f8fafc; }}
main {{ max-width: 1100px; margin: 0 auto; background: #fff; padding: 2rem; border-radius: 12px; }}
h1, h2 {{ margin-top: 0; }}
.huella {{ font-family: monospace; word-break: break-all; background: #f1f5f9; padding: .75rem; border-radius: 8px; }}
.tarjetas {{ display: flex; flex-wrap: wrap; gap: .75rem; margin: 1rem 0; }}
.dato {{ background: #eef2ff; padding: .75rem 1rem; border-radius: 8px; min-width: 8rem; }}
.dato span {{ display: block; font-size: .8rem; color: #475569; }}
.dato strong {{ font-size: 1.3rem; }}
.tabla {{ overflow-x: auto; margin: 1rem 0; }}
table {{ border-collapse: collapse; width: 100%; font-size: .9rem; }}
th, td {{ border: 1px solid #cbd5e1; padding: .5rem; text-align: left; vertical-align: top; }}
th {{ background: #f1f5f9; }}
.nota {{ background: #fffbeb; border-left: 4px solid #f59e0b; padding: .75rem 1rem; }}
</style>
</head>
<body>
<main>
<h1>Informe CyberCorp Red</h1>
<p class="nota">{escape(str(informe.get('nota', '')))}</p>
<p><strong>Correlación:</strong> {escape(str(informe.get('correlacion', '')))} ·
<strong>Sede:</strong> {escape(str(informe.get('sede', '')))} ·
<strong>Modo:</strong> {escape(str(informe.get('modo', '')))} ·
<strong>Acta:</strong> {escape(str(informe.get('acta', '')))} ·
<strong>UTC:</strong> {escape(str(informe.get('utc', '')))}</p>
<p><strong>Huella SHA-256:</strong></p>
<p class="huella">{escape(str(informe.get('huella', '')))}</p>
<h2>Resumen</h2>
<div class="tarjetas">{tarjetas}</div>
<p><strong>Estados:</strong> {escape(estados)}</p>
<h2>Resultados</h2>
{_tabla(["Activo", "Capacidad", "Permitido", "Estado", "Hallazgos", "Correlación"], filas_resultados)}
<h2>Hallazgos candidatos</h2>
{_tabla(["ID", "Activo", "Unidad", "Severidad", "Estado", "Título", "Observación", "Evidencia"], filas_hallazgos)}
<h2>Manifiesto de evidencia</h2>
<p><strong>Huella del manifiesto:</strong> <span class="huella">{escape(str(manifiesto.get('huella', '')))}</span></p>
<p><strong>Evidencias referenciadas:</strong> {len(manifiesto.get('evidencias', []))}</p>
<script id="informe-datos" type="application/json">{datos_json}</script>
</main>
</body>
</html>
"""


def guardar_informe(informe: dict[str, Any], directorio: Path, nombre: str = "informe") -> tuple[Path, Path]:
    """Guarda JSON y HTML sin sobrescribir informes existentes."""
    if not verificar_informe(informe):
        raise ValueError("No se guarda un informe con huella inválida.")
    if not isinstance(nombre, str) or not re.fullmatch(r"[a-z0-9_-]{1,32}", nombre):
        raise ValueError("Nombre de informe inválido.")
    destino = Path(directorio)
    ruta_json = destino / f"{nombre}.json"
    ruta_html = destino / f"{nombre}.html"
    if ruta_json.exists() or ruta_html.exists():
        raise FileExistsError("El informe ya existe en el destino.")
    destino.mkdir(parents=True, exist_ok=True)
    html = html_informe(informe)
    with ruta_json.open("x", encoding="utf-8", newline="\n") as archivo:
        archivo.write(serial(informe) + "\n")
    with ruta_html.open("x", encoding="utf-8", newline="\n") as archivo:
        archivo.write(html)
    return ruta_json, ruta_html


def _extraer_informe(texto: str, html: bool) -> dict[str, Any]:
    if html:
        coincidencia = re.search(
            r'<script id="informe-datos" type="application/json">(.*?)</script>',
            texto, re.DOTALL,
        )
        if not coincidencia:
            raise ValueError("El HTML no contiene el informe embebido.")
        datos = json.loads(coincidencia.group(1))
    else:
        datos = json.loads(texto)
    if not isinstance(datos, dict):
        raise ValueError("El informe debe ser un objeto JSON.")
    return datos


def cargar_informe(ruta: Path) -> dict[str, Any]:
    """Carga un informe JSON o extrae el JSON embebido de un HTML generado."""
    archivo = Path(ruta)
    return _extraer_informe(archivo.read_text("utf-8"), archivo.suffix.lower() in (".html", ".htm"))


def verificar_archivo_informe(ruta: Path) -> bool:
    """Verifica la huella del JSON y, en HTML, que el documento coincida con el informe."""
    try:
        archivo = Path(ruta)
        html = archivo.suffix.lower() in (".html", ".htm")
        texto = archivo.read_text("utf-8")
        datos = _extraer_informe(texto, html)
        if not verificar_informe(datos):
            return False
        return texto == html_informe(datos) if html else True
    except (OSError, ValueError, json.JSONDecodeError, UnicodeDecodeError):
        return False
