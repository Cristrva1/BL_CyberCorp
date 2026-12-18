"""Honeycomb de práctica. Respuestas inertes y análisis local de agregados por hora."""
from collections import Counter, defaultdict
from datetime import datetime, timedelta
import re


_PERFILES = (
    ("Portal web", "Comparar visitas y recursos ausentes."),
    ("SaaS", "Revisar rechazos de acceso por hora."),
    ("API", "Revisar actividad y límites de consumo."),
    ("Comercio", "Medir disponibilidad del catálogo ficticio."),
    ("CRM", "Revisar denegaciones de consulta."),
    ("Documental", "Medir consultas a recursos ausentes."),
    ("Identidad", "Contrastar accesos denegados entre ventanas."),
    ("Multimedia", "Observar variación del volumen de solicitudes."),
    ("Desarrolladores", "Revisar disponibilidad de documentación."),
    ("IA", "Contrastar señales de cuota y presupuesto."),
    ("Integraciones", "Observar continuidad de los agregados."),
    ("Administración", "Contrastar rechazos con otros sensores."),
)
_RESPUESTAS = {
    "HC-01": (200, "Portal de práctica", "Contenido estático de muestra."),
    "HC-02": (403, "SaaS de práctica", "Espacio de demostración cerrado."),
    "HC-03": (200, "API de práctica", "Colección vacía."),
}
_REVISION = ("acceso_denegado", "recurso_ausente", "limite_alcanzado")
_DOMINIOS = {
    "sensor": tuple(_RESPUESTAS),
    "familia": ("visita", "sin_actividad", *_REVISION),
    "region": ("america", "europa", "asia", "africa", "oceania", "desconocida"),
    "salud": ("ok", "degradada", "caida"),
}
_CAMPOS = frozenset((*_DOMINIOS, "hora", "cantidad"))
_HORA = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T(?:[01][0-9]|2[0-3]):00:00Z")
_UNA_HORA = timedelta(hours=1)
MAX_FILAS = 4096
MAX_HORAS = 168
MAX_CANTIDAD = 1_000_000
MAX_LIMITE = 1_000_000_000
UNIDADES_POR_SOLICITUD = 1


def catalogo() -> list[dict]:
    fichas = []
    for numero, (nombre, objetivo) in enumerate(_PERFILES, 1):
        codigo = f"HC-{numero:02}"
        etapa = "simulado" if codigo in _RESPUESTAS else "propuesto"
        fichas.append(dict(id=codigo, nombre=nombre, etapa=etapa, objetivo=objetivo))
    return fichas


def responder(sensor: str) -> dict:
    """Devuelve una copia de la respuesta fija. Solo acepta el código del sensor."""
    if type(sensor) is not str or sensor not in _RESPUESTAS:
        raise ValueError("Se requiere un sensor simulado.")
    estado, titulo, mensaje = _RESPUESTAS[sensor]
    return dict(id=sensor, codigo=estado, titulo=titulo, mensaje=mensaje)


def muestra(modo: str) -> list[dict]:
    if modo == "sin_datos":
        return []
    if modo not in ("normal", "incidente"):
        raise ValueError("Escenario Honeycomb desconocido.")
    hora = "2025-01-01T12:00:00Z"
    filas = [dict(sensor=sensor, hora=hora, familia="visita", region="desconocida",
                  cantidad=2, salud="ok") for sensor in _RESPUESTAS]
    if modo == "incidente":
        filas.extend(dict(sensor=sensor, hora=hora, familia="acceso_denegado", region="america",
                          cantidad=30, salud="ok") for sensor in _RESPUESTAS)
    return filas


def _validar(fila: dict) -> datetime:
    if type(fila) is not dict or fila.keys() != _CAMPOS:
        raise ValueError("Campos de agregado inválidos.")
    for campo, opciones in _DOMINIOS.items():
        if type(fila[campo]) is not str or fila[campo] not in opciones:
            raise ValueError(f"Valor de {campo} fuera de catálogo.")
    hora = fila["hora"]
    if type(hora) is not str or not _HORA.fullmatch(hora):
        raise ValueError("Se requiere una hora UTC exacta.")
    try:
        instante = datetime.fromisoformat(hora)
    except ValueError:
        raise ValueError("Hora UTC inválida.") from None
    n = fila["cantidad"]
    if type(n) is not int or not 0 <= n <= MAX_CANTIDAD:
        raise ValueError("Cantidad de solicitudes inválida.")
    if (n == 0) != (fila["familia"] == "sin_actividad"):
        raise ValueError("Una lectura vacía requiere sin_actividad y cantidad cero.")
    if (not n and fila["region"] != "desconocida") or (n and fila["salud"] == "caida"):
        raise ValueError("Lectura incompatible con actividad o salud.")
    return instante


def _grupos(celdas: dict, salud: dict) -> list[dict]:
    grupos = []
    for (hora, familia, region), conteos in sorted(celdas.items()):
        coinciden = len(conteos) > 1 and region != "desconocida"
        sanos = all(salud[sensor, hora] == "ok" for sensor in conteos)
        grupos.append(dict(hora=hora, familia=familia, region=region,
                           sensores=sorted(conteos), total=sum(conteos.values()),
                           confianza="media" if coinciden and sanos else "baja",
                           revisar=familia in _REVISION))
    return grupos


def analizar(eventos: list[dict], *, limite: int) -> dict:
    """Analiza un solo lote ya saneado. Rechaza el lote completo ante ambigüedad."""
    if type(limite) is not int or not 1 <= limite <= MAX_LIMITE:
        raise ValueError("Límite de coste simulado inválido.")
    if type(eventos) is not list or len(eventos) > MAX_FILAS:
        raise ValueError("Lista de agregados inválida o demasiado extensa.")
    horas = set()
    salud = {}
    vacias = set()
    celdas = defaultdict(dict)
    cantidades, familias, regiones = Counter(), Counter(), Counter()
    for fila in eventos:
        horas.add(_validar(fila))
        sensor, hora, n = fila["sensor"], fila["hora"], fila["cantidad"]
        familia, region = fila["familia"], fila["region"]
        clave = sensor, hora
        if clave in salud and (clave in vacias or n == 0 or salud[clave] != fila["salud"]):
            raise ValueError("Lecturas repetidas o incompatibles para el sensor y la hora.")
        salud[clave] = fila["salud"]
        if n == 0:
            vacias.add(clave)
            continue
        conteos = celdas[hora, familia, region]
        if sensor in conteos:
            raise ValueError("Agregado duplicado.")
        conteos[sensor] = n
        cantidades[sensor] += n
        familias[familia] += n
        regiones[region] += n

    esperadas = 1 + (max(horas) - min(horas)) // _UNA_HORA if horas else 0
    if esperadas > MAX_HORAS:
        raise ValueError("Ventana de agregados demasiado larga.")
    sensores = []
    for sensor in _RESPUESTAS:
        lecturas = [valor for (codigo, _), valor in salud.items() if codigo == sensor]
        if "caida" in lecturas:
            estado = "caida"
        elif "degradada" in lecturas:
            estado = "degradada"
        elif not lecturas or len(lecturas) != esperadas:
            estado = "sin_datos"
        else:
            estado = "ok"
        sensores.append(dict(id=sensor, total=cantidades[sensor], estado=estado,
                             horas_recibidas=len(lecturas)))

    total = cantidades.total()
    coste = total * UNIDADES_POR_SOLICITUD
    motivos = []
    if not eventos:
        motivos.append("sin_datos")
    elif any(s["estado"] != "ok" for s in sensores):
        motivos.append("cobertura_incompleta")
    if coste > limite:
        motivos.append("presupuesto_excedido")
    if not eventos:
        estado = "sin_datos"
    elif motivos:
        estado = "pausa"
    elif any(familias[f] for f in _REVISION):
        estado = "alerta"
        motivos.append("familia_en_revision")
    else:
        estado = "normal"
    return dict(estado=estado, total=total, sensores=sensores, grupos=_grupos(celdas, salud),
                familias=dict(sorted(familias.items())), regiones=dict(sorted(regiones.items())),
                alcance="Coincidencias de agregados. Sin atribución ni confirmación de ataques.",
                horas_esperadas=esperadas, coste=coste, limite=limite, motivos=motivos)
