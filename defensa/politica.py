"""Contrato cerrado de métricas agregadas. Sin endpoints, comandos ni identificadores personales."""
import hashlib
import hmac
import json
import os
import re
import tomllib
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from cyber.base import ROOT, exigir, hash_obj, serial, sha

DEFAULT = ROOT / "config/defensa.toml"
ALIAS = re.compile(r"[a-z][a-z0-9_-]{0,31}")
LIMITES = {
    "puerto": (1024, 65535), "intervalo_segundos": (30, 86400),
    "vigencia_segundos": (60, 604800), "max_bytes": (1024, 1048576),
    "timeout_segundos": (1, 30), "certificado_min_dias": (1, 365),
    "respaldo_max_horas": (1, 720), "restauracion_max_dias": (1, 365),
    "parches_max_dias": (1, 365), "max_denegaciones": (1, 1000000),
}
# Código, prioridad, condición de cumplimiento, objetivo o clave de la política y recomendación.
REGLAS = {
    "web": {
        "certificado_dias": ("WEB-01", "alta", ">=", "certificado_min_dias", "Revisar vigencia y renovación del certificado."),
        "cookies_protegidas": ("WEB-02", "alta", "=", True, "Confirmar atributos de sesión en el contrato del portal."),
        "errores_permiso_qa": ("API-01", "critica", "=", 0, "Revisar el resultado de QA de permisos por cliente."),
        "denegaciones_hora": ("OBS-01", "media", "<=", "max_denegaciones", "Contrastar el volumen de rechazos con la actividad esperada."),
    },
    "iam": {
        "privilegiadas_sin_mfa": ("IAM-01", "critica", "=", 0, "Revisar la cobertura de MFA con el dueño de identidad."),
        "altas_sin_aprobacion": ("IAM-02", "critica", "=", 0, "Conciliar altas privilegiadas con autorizaciones vigentes."),
        "bajas_pendientes": ("IAM-03", "alta", "=", 0, "Contrastar el registro de bajas con la autorización vigente."),
    },
    "datos": {
        "respaldo_horas": ("REC-01", "alta", "<=", "respaldo_max_horas", "Verificar el último respaldo válido y su custodia."),
        "restauracion_dias": ("REC-02", "alta", "<=", "restauracion_max_dias", "Programar una restauración aislada con control de integridad."),
        "cifrado": ("DATA-01", "alta", "=", True, "Confirmar el estado de cifrado con el responsable de datos."),
    },
    "endpoint": {
        "proteccion_activa": ("END-01", "alta", "=", True, "Confirmar salud del agente de protección."),
        "parches_dias": ("END-02", "alta", "<=", "parches_max_dias", "Revisar el calendario de mantenimiento."),
        "equipos_sin_senal": ("END-03", "media", "=", 0, "Verificar el inventario y la última recepción por equipo."),
    },
    "nube": {
        "auditoria_activa": ("CLD-01", "alta", "=", True, "Revisar la continuidad del registro de auditoría."),
        "recursos_publicos_no_aprobados": ("CLD-02", "critica", "=", 0, "Cotejar la exportación con las excepciones aprobadas."),
        "avisos_criticos_abiertos": ("DEP-01", "alta", "=", 0, "Revisar avisos ya emitidos para la versión inventariada."),
    }
}
# Solo evidencia. Los cinco perfiles originales mantienen sus reglas y simulaciones.
LECTURA = {
    "motor_local": {
        "motor_responde": ("SRV-01", "alta", "=", True, "Verificar el servicio local sin iniciarlo."),
        "contenedores_no_saludables": ("SRV-02", "media", "=", 0, "Revisar las sondas de salud de los contenedores en ejecución."),
        "sin_sonda": ("SRV-03", "media", "=", 0, "Confirmar qué cargas requieren sonda y documentar excepciones."),
    },
    "integracion": {
        "ultimo_push_correcto": ("APP-01", "alta", "=", True, "Revisar el último resultado de integración de la rama autorizada."),
    },
    "diario": {
        "integridad_sqlite": ("BD-01", "alta", "=", True, "Preservar el original y comprobar una copia aislada."),
        "cadena_valida": ("BD-02", "alta", "=", True, "Contrastar secuencia y huellas con la custodia independiente."),
    },
    "cuentas_locales": {
        "activas_caducadas": ("ID-01", "alta", "=", 0, "Revisar cuentas habilitadas cuya vigencia ya terminó."),
        "invitado_habilitado": ("ID-02", "media", "=", False, "Revisar la autorización de la cuenta local de invitado."),
    },
    "plataforma": {
        "inventario_recibido": ("PLT-01", "media", "=", True, "Revisar acceso de lectura al inventario del proveedor."),
    },
    "postgres": {
        "consulta_confirmada": ("PG-01", "alta", "=", True, "Validar acceso de lectura a estadísticas de PostgreSQL."),
    },
    "telemetria": {
        "consulta_logs": ("LOG-01", "media", "=", True, "Validar acceso al servicio de registros."),
        "ventana_con_eventos": ("LOG-02", "media", "=", True, "Contrastar la ventana vacía con actividad prevista y retención. No inferir caída."),
    },
}
SIMULADOS = {"web": {"certificado_dias": 3, "denegaciones_hora": 1000001},
             "iam": {"altas_sin_aprobacion": 1}, "datos": {"respaldo_horas": 721},
             "endpoint": {"equipos_sin_senal": 2}, "nube": {"auditoria_activa": False}}


@dataclass(frozen=True)
class Config:
    sede: str
    modo: str
    ruta: Path
    activos: dict
    limites: dict
    huella: str
    clave: bytes = field(repr=False)
    hasta: int | None = None

    def __post_init__(self):
        # Windows puede entregar TEMP con alias 8.3. Fijar la raíz de confianza
        # una sola vez, incluso si un ensayo sustituye la ruta con replace().
        object.__setattr__(self, "ruta", self.ruta.resolve())

    @property
    def base(self):
        return self.ruta / f"{self.sede}-{self.modo}.sqlite3"


def revision():
    archivos = sorted((ROOT / "defensa").glob("*.py")) + sorted((ROOT / "defensa").glob("*.css"))
    return hash_obj({p.name: sha(p) for p in archivos})


def cargar(path=DEFAULT):
    raw = tomllib.loads(path.read_text("utf-8-sig"))
    modo = raw.get("modo")
    exigir(modo in ("simulacion", "evidencia"), "Modo no permitido.")
    extra = {"clave_env", "hasta_utc"} if modo == "evidencia" else set()
    exigir(set(raw) == set(LIMITES) | {"sede", "datos", "activos", "modo"} | extra,
           "Configuración incompleta o desconocida.")
    for k, (low, high) in LIMITES.items():
        exigir(type(raw[k]) is int and low <= raw[k] <= high, f"Revisa {k}.")
    exigir(raw["vigencia_segundos"] >= raw["intervalo_segundos"], "La vigencia debe cubrir el intervalo.")
    activos = raw["activos"]
    exigir(isinstance(activos, dict) and 1 <= len(activos) <= 64, "Inventario inválido.")
    for key in [raw["sede"], *activos]:
        exigir(isinstance(key, str) and ALIAS.fullmatch(key), "Usa alias locales de hasta 32 caracteres.")
    perfiles = REGLAS | LECTURA if modo == "evidencia" else REGLAS
    exigir(all(isinstance(t, str) and t in perfiles for t in activos.values()), "Perfil desconocido.")
    destino = raw["datos"]
    exigir(isinstance(destino, str) and destino.strip() and not destino.startswith(("//", "\\\\")),
           "Se requiere una ruta local.")
    ruta = (path.resolve().parent / destino).resolve()
    clave, hasta = b"", None
    if modo == "evidencia":
        exigir(not ruta.is_relative_to(ROOT) or ruta.is_relative_to((ROOT / ".local").resolve()),
               "Guarda la evidencia fuera del código.")
        exigir(isinstance(raw["clave_env"], str) and re.fullmatch("CYBERCORP_[A-Z0-9_]{1,64}", raw["clave_env"]),
               "Indica una variable CYBERCORP_ para la clave.")
        valor = os.getenv(raw["clave_env"], "")
        exigir(re.fullmatch("[0-9a-fA-F]{64}", valor), "Falta una clave de evidencia de 32 bytes en hexadecimal.")
        clave = bytes.fromhex(valor)
        exigir(isinstance(raw["hasta_utc"], str) and raw["hasta_utc"].endswith("Z"), "Falta vencimiento UTC.")
        hasta = int(datetime.strptime(raw["hasta_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp())
    return Config(raw["sede"], modo, ruta, activos, {k: raw[k] for k in LIMITES}, hash_obj(raw), clave, hasta)


def unico(pares):
    obj = dict(pares)
    exigir(len(obj) == len(pares), "Clave repetida.")
    return obj


def recibir(cfg, activo, ahora):
    entrada = cfg.ruta / "entradas"
    archivo = entrada / f"{activo}.json"
    exigir(archivo.is_file() and archivo.resolve(strict=True) == archivo, "Fuente ausente o fuera de ruta.")
    with archivo.open("rb") as f:
        datos = f.read(cfg.limites["max_bytes"] + 1)
    exigir(len(datos) <= cfg.limites["max_bytes"], "Fuente demasiado grande.")
    obj = json.loads(datos.decode("utf-8"), object_pairs_hook=unico)
    exigir(type(obj) is dict and set(obj) == {"sede", "activo", "perfil", "utc", "metricas", "firma"},
           "Contrato de fuente inválido.")
    firma = obj.pop("firma")
    exigir(isinstance(firma, str) and re.fullmatch("[0-9a-f]{64}", firma)
           and hmac.compare_digest(firma, hmac.new(cfg.clave, serial(obj).encode(), hashlib.sha256).hexdigest()),
           "Firma inválida.")
    exigir(obj["sede"] == cfg.sede and obj["activo"] == activo and obj["perfil"] == cfg.activos[activo],
           "Evidencia de otro contexto.")
    exigir(type(obj["utc"]) is int and 0 <= ahora - obj["utc"] <= cfg.limites["vigencia_segundos"],
           "Evidencia vencida o futura.")
    return obj


def simular(cfg, activo, ahora, escenario):
    perfil = cfg.activos[activo]
    valores = {}
    for campo, (_, _, op, meta, _) in REGLAS[perfil].items():
        valores[campo] = cfg.limites[meta] if op == ">=" else (0 if isinstance(meta, str) else meta)
    if escenario == "incidente":
        valores.update(SIMULADOS[perfil])
    return dict(sede=cfg.sede, activo=activo, perfil=perfil, utc=ahora, metricas=valores)


def evaluar(cfg, obj):
    resultados = []
    reglas = (REGLAS | LECTURA if cfg.modo == "evidencia" else REGLAS)[obj["perfil"]]
    valores = obj["metricas"]
    exigir(type(valores) is dict and valores.keys() <= reglas.keys(), "Métricas desconocidas.")
    for campo, (codigo, prioridad, op, meta, consejo) in reglas.items():
        valor = valores.get(campo)
        limite = cfg.limites[meta] if type(meta) is str else meta
        estado = "sin_datos"
        if valor is not None:
            exigir(type(valor) is type(limite) and 0 <= valor <= 10**9, "Valor inválido.")
            ok = {"=": valor == limite, "<=": valor <= limite, ">=": valor >= limite}[op]
            estado = "cumple" if ok else "desviacion"
        resultados.append(dict(codigo=codigo, campo=campo, prioridad=prioridad, estado=estado,
                               valor=valor, operador=op, limite=limite, accion=consejo))
    return resultados
