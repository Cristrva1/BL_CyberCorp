"""Lectura local del ejemplo cerrado y sus perfiles declarativos."""
import json
import tomllib
from hashlib import sha256
from pathlib import Path

from agentes.validar_revision import validar

RAIZ = Path(__file__).resolve().parents[1]
AGENTES = RAIZ / "agentes"
EJEMPLO = AGENTES / "ejemplo"
ARCHIVOS = ("informe.json", "snapshot/gateway-config.json",
            "snapshot/logging-config.json", "snapshot/logging-policy.md")
SHA_EJEMPLO = "e114e7fa5c09fb64d9e0880d50e39df5353bcb714abed9b2ebe14ce485194e45"
SHA_PERFILES = "67d307bf6b1937c51241dff1c956c22e50823d6b0f22c9b9f7afd8800c6ca1eb"
PERFILES = (
    "appsec-validacion", "datos-privacidad", "deteccion-blue", "facilitacion-purple",
    "ia-conectores", "identidad-autorizacion", "infra-configuracion", "mapa-superficie",
    "remediacion", "suministro-dependencias", "validacion-independiente",
)
MATERIAL = {"U-01": "DATA-01", "U-02": "CLD-01", "U-03": "DEP-01"}


def leer_kit(base: Path, rutas: tuple[str, ...], firma: str) -> tuple[dict, dict]:
    """Sólo manifiestos internos. Compara texto portable y conserva huellas binarias."""
    contenido, huellas = {}, {}
    conjunto = sha256()
    for nombre in sorted(rutas):
        ruta = base / nombre
        if ruta.resolve(strict=True) != ruta or not ruta.is_file():
            raise ValueError("Ruta del kit fuera del manifiesto")
        # Los ejemplos de esta edición son archivos de texto de pocos KiB.
        with ruta.open("rb") as archivo:
            datos = archivo.read(65537)
        if len(datos) > 65536:
            raise ValueError("Archivo de práctica demasiado grande")
        huellas[ruta.relative_to(RAIZ).as_posix()] = sha256(datos).hexdigest()
        texto = datos.replace(b"\r\n", b"\n")
        conjunto.update(nombre.encode() + b"\0" + texto + b"\0")
        contenido[nombre] = texto.decode("utf-8")
    if conjunto.hexdigest() != firma:
        raise ValueError("El material difiere de la edición de práctica autorizada")
    return contenido, huellas


def _equivalente(nombre: str, codex: str, claude: str) -> bool:
    """El formato Markdown del kit tiene exactamente tres campos en su cabecera."""
    perfil = tomllib.loads(codex)
    inicio, cabecera, cuerpo = claude.split("---\n", 2)
    return (
        not inicio
        and set(perfil) == {"name", "description", "developer_instructions"}
        and perfil["name"] == nombre
        and cabecera.splitlines() == [
            f"name: {nombre}",
            "description: " + json.dumps(perfil["description"], ensure_ascii=False),
            "tools: Read, Grep, Glob",
        ]
        and perfil["developer_instructions"].strip() == cuerpo.strip()
    )


def _perfiles() -> tuple[list, dict]:
    pares = {n: (f"codex/.codex/agents/{n}.toml", f"claude/.claude/agents/{n}.md")
             for n in PERFILES}
    rutas = tuple(r for par in pares.values() for r in par)
    datos, huellas = leer_kit(AGENTES, rutas, SHA_PERFILES)
    perfiles = [
        {"nombre": n, "codex": c, "claude": m,
         "equivalente": _equivalente(n, datos[c], datos[m])}
        for n, (c, m) in pares.items()
    ]
    return perfiles, huellas


def ejecutar() -> dict:
    """Comprueba el contrato original y contrasta los dos casos con la fuente."""
    datos, huellas = leer_kit(EJEMPLO, ARCHIVOS, SHA_EJEMPLO)
    cantidad, cobertura, decisiones = validar(EJEMPLO / "informe.json")
    informe = json.loads(datos["informe.json"])
    perfiles, huellas_perfiles = _perfiles()
    coinciden = sum(p["equivalente"] for p in perfiles)
    despacho = []
    for unidad in informe["unidades"]:
        casos = [h for h in informe["hallazgos"] if h["unidad"] == unidad["id"]]
        rutas = []
        for caso in casos:
            for ref in caso["referencias"]:
                rutas.append(ref["path"])
                lineas = datos["snapshot/" + ref["path"]].splitlines()
                ref["extracto"] = "\n".join(lineas[ref["line_start"] - 1:ref["line_end"]])
        despacho.append({
            **unidad, "material": MATERIAL[unidad["id"]], "rutas": sorted(set(rutas)),
            "mapa": "mapa-superficie", "casos": [h["id"] for h in casos],
            "revisores": sorted({h["revisor"] for h in casos}),
            "remediacion": "remediacion" if any(
                h["estado"] == "confirmado_fuente" for h in casos
            ) else None,
        })

    registro = json.loads(datos["snapshot/logging-config.json"])
    politica = datos["snapshot/logging-policy.md"]
    limite = json.loads(datos["snapshot/gateway-config.json"])["rate_limit_policy"]
    correo = "customer_email"
    sin_mascara = (
        f"{correo} se enmascara" in politica
        and correo in registro["include_request_fields"]
        and correo not in registro["mask_fields"]
    )
    pruebas = []

    def comprobar(unidad, nombre, esperado, observado):
        pruebas.append(dict(unidad=unidad, nombre=nombre, esperado=esperado,
                            observado=observado, ok=esperado == observado))

    comprobar("AI-01", "Perfiles equivalentes y herramientas de lectura de Claude",
              "11 pares", f"{coinciden} pares")
    comprobar("DATA-01", "Contrato del informe y referencias",
              "3 unidades, 1 confirmado, 1 pendiente",
              f"{cantidad} unidades, {decisiones.get('confirmado_fuente', 0)} confirmado, "
              f"{decisiones.get('pendiente', 0)} pendiente")
    comprobar("DATA-01", "H-01 · discrepancia entre política y máscara declarada",
              "Correo incluido sin máscara", "Correo incluido sin máscara" if sin_mascara
              else "Discrepancia ausente")
    comprobar("CLD-01", "H-02 · límite efectivo pendiente", "inherit_from_environment", limite)
    comprobar("DEP-01", "U-03 · conservar exclusión de dependencias", "excluida",
              next(u["estado"] for u in despacho if u["id"] == "U-03"))
    return {
        "resumen": (f"{cantidad} unidades de práctica. Una revisada, una pendiente y una "
                    f"excluida. {coinciden} pares de perfiles equivalentes."),
        "pruebas": pruebas,
        "detalle": {
            "revision": informe["revision"], "cobertura": cobertura, "decisiones": decisiones,
            "despacho": despacho, "hallazgos": informe["hallazgos"], "perfiles": perfiles,
            "sha256": huellas | huellas_perfiles,
            "alcance": "Despacho simulado. La revisión independiente consta en el ejemplo. "
                       "Sin activar agentes ni verificar permisos o comportamiento en ejecución.",
            "retest": "H-01 · Tras corregir la máscara, verificar con datos ficticios que "
                      "request_id permanece y el correo sale enmascarado. Para H-02 solicitar "
                      "al dueño de plataforma la política efectiva antes de decidir.",
        },
    }
