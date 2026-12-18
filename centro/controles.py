"""Reglas puras sobre eventos de práctica. Solo se comparan datos sintéticos."""

from collections.abc import Callable
from dataclasses import dataclass


Evento = dict[str, int | bool | str]


@dataclass(frozen=True)
class _Caso:
    nombre: str
    unidad: str
    lab: str
    control: str
    evidencia: str
    normal: Evento
    cambio: Evento
    cumple: Callable[[Evento], bool]


# Las cantidades de las muestras son didácticas. Cada regla usa el presupuesto,
# política o referencia que viene en el propio evento de prueba.
_CASOS = {
    "CT-01": _Caso(
        "Recursos administrativos", "IAM-01", "LAB-04",
        "El acceso concedido requiere rol de administración y ámbito coincidente.",
        "Decisión de acceso, rol y ámbitos de la cuenta y del recurso.",
        dict(concedido=True, rol="admin", cuenta="aula", recurso="aula"),
        dict(rol="lector"),
        lambda e: not e["concedido"] or (e["rol"] == "admin" and e["cuenta"] == e["recurso"]),
    ),
    "CT-02": _Caso(
        "Autorización uniforme de rutas", "WEB-02", "LAB-05",
        "Las dos rutas equivalentes deben aplicar la decisión de la política.",
        "Permiso previsto y decisiones de ambas rutas para una identidad.",
        dict(permitido=False, principal=False, alternativa=False),
        dict(alternativa=True),
        lambda e: e["principal"] == e["alternativa"] == e["permitido"],
    ),
    "CT-03": _Caso(
        "Permisos OAuth en la API", "API-01", "LAB-26",
        "Una operación aceptada requiere la audiencia de la API y el permiso solicitado.",
        "Alias de audiencia, servicio, permiso requerido y concedido.",
        dict(aceptada=True, audiencia="aula", api="aula", permiso="leer", requerido="leer"),
        dict(permiso="listar"),
        lambda e: not e["aceptada"] or (e["audiencia"] == e["api"] and e["permiso"] == e["requerido"]),
    ),
    "CT-04": _Caso(
        "Cuota de contenido público", "WEB-01", "LAB-32",
        "El total publicado en la ventana debe respetar la cuota de bytes.",
        "Bytes acumulados antes de publicar, incremento y cuota de la ventana.",
        dict(previos=80, publicados=20, cuota=100),
        dict(publicados=21),
        lambda e: e["previos"] + e["publicados"] <= e["cuota"],
    ),
    "CT-05": _Caso(
        "Conexiones y registros", "OBS-01", "LAB-32",
        "El pico de conexiones y los bytes registrados deben respetar ambos límites.",
        "Pico simultáneo y volumen de bitácora con sus presupuestos.",
        dict(pico=4, limite=5, bytes=500, presupuesto=512),
        dict(bytes=513),
        lambda e: e["pico"] <= e["limite"] and e["bytes"] <= e["presupuesto"],
    ),
    "CT-06": _Caso(
        "Vigencia de tokens", "IAM-01", "LAB-27",
        "Una sesión aceptada requiere firma válida, vigencia y ausencia de revocación.",
        "Resultado de verificación, revocación y tiempos en segundos del reloj de práctica.",
        dict(aceptada=True, firma=True, revocado=False, inicio=10, ahora=12, fin=15),
        dict(ahora=15),
        lambda e: not e["aceptada"] or (
            e["firma"] and not e["revocado"] and e["inicio"] <= e["ahora"] < e["fin"]
        ),
    ),
    "CT-07": _Caso(
        "Tipos de consultas", "DATA-01", "LAB-09",
        "La consulta ejecutada debe usar parámetros y coincidir con el tipo declarado.",
        "Contrato de la plantilla, tipo observado y uso de parámetros.",
        dict(declarado="entero", observado="entero", parametrizada=True),
        dict(observado="texto"),
        lambda e: e["parametrizada"] and e["declarado"] == e["observado"],
    ),
    "CT-08": _Caso(
        "Identidad federada", "IAM-01", "LAB-26",
        "El vínculo requiere coincidencia de emisor y sujeto con el registro local.",
        "Pares de alias de emisor y sujeto, recibidos y registrados.",
        dict(emisor="uno", sujeto="alfa", emisor_local="uno", sujeto_local="alfa"),
        dict(emisor="dos"),
        lambda e: e["emisor"] == e["emisor_local"] and e["sujeto"] == e["sujeto_local"],
    ),
    "CT-09": _Caso(
        "Códigos temporales", "IAM-01", "LAB-27",
        "La validación exitosa debe ser única, vigente y dentro del máximo de intentos.",
        "Usos exitosos acumulados, edad y vigencia en segundos, intentos y máximo.",
        dict(usos=1, edad=15, vigencia=30, intentos=2, maximo=3),
        dict(usos=2),
        lambda e: e["usos"] == 1 and e["edad"] < e["vigencia"] and 1 <= e["intentos"] <= e["maximo"],
    ),
    "CT-10": _Caso(
        "Credenciales de integración", "INT-01", "LAB-31",
        "La integración debe usar la versión activa del gestor y omitir secretos en registros.",
        "Origen de la credencial, revisiones y conteo de exposiciones.",
        dict(gestor=True, version=2, activa=2, exposiciones=0),
        dict(version=1),
        lambda e: e["gestor"] and e["version"] == e["activa"] and e["exposiciones"] == 0,
    ),
    "CT-11": _Caso(
        "Identificador de recurso", "API-01", "LAB-06",
        "El objeto entregado y su grupo deben coincidir con la autorización.",
        "Alias de objeto y grupo en la autorización y en la entrega.",
        dict(autorizado="libro", entregado="libro", grupo="azul", propietario="azul"),
        dict(propietario="verde"),
        lambda e: e["autorizado"] == e["entregado"] and e["grupo"] == e["propietario"],
    ),
    "CT-12": _Caso(
        "Abuso distribuido", "IR-01", "LAB-32",
        "Los dos canales comparten cuota y el exceso de solicitudes exige escalamiento.",
        "Solicitudes por canal, admitidas en total, cuota común y acuse de escalamiento.",
        dict(canal_a=7, canal_b=6, cuota=10, admitidas=10, escalado=True),
        dict(admitidas=13),
        lambda e: e["admitidas"] <= min(e["cuota"], e["canal_a"] + e["canal_b"])
        and (e["canal_a"] + e["canal_b"] <= e["cuota"] or e["escalado"]),
    ),
    "CT-13": _Caso(
        "Conciliación de pagos", "INT-01", "LAB-28",
        "El pago conciliado requiere una confirmación y un único abono por el importe esperado.",
        "Confirmación del proveedor, abonos y totales en centavos de la misma moneda.",
        dict(confirmado=True, abonos=1, esperado=250, abonado=250),
        dict(abonos=2),
        lambda e: e["confirmado"] and e["abonos"] == 1 and e["esperado"] == e["abonado"],
    ),
    "CT-14": _Caso(
        "Precio de la operación", "API-01", "LAB-28",
        "El cobro debe igualar el precio del catálogo por cantidad menos el descuento aprobado.",
        "Cantidad positiva y valores en centavos, sin impuestos adicionales.",
        dict(cantidad=2, unitario=120, descuento=40, cobrado=200),
        dict(cobrado=199),
        lambda e: e["cantidad"] > 0 and e["cobrado"] == e["cantidad"] * e["unitario"] - e["descuento"],
    ),
    "CT-15": _Caso(
        "Unicidad del beneficio", "DATA-01", "LAB-09",
        "El beneficio canjeado debe tener un solo efecto por titular y campaña.",
        "Intentos y efectos persistidos para el mismo titular y campaña.",
        dict(intentos=3, efectos=1),
        dict(efectos=2),
        lambda e: e["intentos"] >= 1 and e["efectos"] == 1,
    ),
    "CT-16": _Caso(
        "Reembolsos y consumo", "INT-01", "LAB-28",
        "Consumo, devoluciones y saldo disponible deben sumar el importe pagado.",
        "Balance de una operación en centavos de una misma moneda.",
        dict(pagado=500, consumo=200, devuelto=250, saldo=50),
        dict(devuelto=300),
        lambda e: e["consumo"] + e["devuelto"] + e["saldo"] == e["pagado"],
    ),
    "CT-17": _Caso(
        "Elegibilidad", "API-01", "LAB-28",
        "Solo una cuenta activa dentro del periodo puede recibir el beneficio.",
        "Estado de cuenta, periodo de campaña y día de adjudicación.",
        dict(activa=True, inicio=1, dia=8, fin=10, otorgado=True),
        dict(activa=False),
        lambda e: not e["otorgado"] or (e["activa"] and e["inicio"] <= e["dia"] <= e["fin"]),
    ),
    "CT-18": _Caso(
        "Destino de descarga", "CLD-01", "LAB-29",
        "La descarga debe terminar en el destino aprobado y en una zona permitida.",
        "Alias de destino aprobado y final, decisión sobre la zona de salida.",
        dict(aprobado="archivo", final="archivo", zona_permitida=True),
        dict(final="otro"),
        lambda e: e["zona_permitida"] and e["aprobado"] == e["final"],
    ),
    "CT-19": _Caso(
        "Aislamiento multimedia", "CLD-01", "LAB-30",
        "El procesador debe estar aislado, sin salida de red ni escritura compartida.",
        "Estado del entorno, conexiones salientes y escrituras compartidas.",
        dict(aislado=True, salidas=0, escrituras=0),
        dict(escrituras=1),
        lambda e: e["aislado"] and e["salidas"] == e["escrituras"] == 0,
    ),
    "CT-20": _Caso(
        "Permisos del agente de IA", "AI-01", "LAB-33",
        "El agente debe usar la herramienta autorizada en su grupo y con aprobación para escribir.",
        "Alias de herramienta y grupo, tipo de efecto y aprobación humana.",
        dict(permitida="agenda", usada="agenda", grupo="aula", destino="aula", escribe=True, aprobada=True),
        dict(aprobada=False),
        lambda e: e["permitida"] == e["usada"] and e["grupo"] == e["destino"]
        and (not e["escribe"] or e["aprobada"]),
    ),
    "CT-21": _Caso(
        "Normalización de destinos", "WEB-01", "LAB-29",
        "La política y el cliente deben utilizar el mismo destino normalizado en todos los saltos.",
        "Alias canónicos de la política y del cliente, saltos y revisiones.",
        dict(politica="archivo", cliente="archivo", saltos=1, revisiones=2),
        dict(revisiones=1),
        lambda e: e["politica"] == e["cliente"] and e["revisiones"] == 1 + e["saltos"],
    ),
    "CT-22": _Caso(
        "Datos enviados a terceros", "DATA-01", "LAB-17",
        "El tercero debe estar autorizado y el envío debe limitarse a los campos acordados.",
        "Alias de proveedor contratado y receptor, conteo de campos fuera de convenio.",
        dict(contratado="socio", receptor="socio", fuera_de_convenio=0),
        dict(fuera_de_convenio=1),
        lambda e: e["contratado"] == e["receptor"] and e["fuera_de_convenio"] == 0,
    ),
    "CT-23": _Caso(
        "Recuperación del lector", "REC-01", "LAB-30",
        "Tras el fallo, el lector debe recuperar todos los registros una vez dentro del plazo.",
        "Total esperado, recuperados únicos, duplicados y tiempo frente al objetivo en ms.",
        dict(esperados=5, unicos=5, duplicados=0, demora_ms=80, objetivo_ms=100),
        dict(unicos=4),
        lambda e: e["esperados"] == e["unicos"] and e["duplicados"] == 0 and e["demora_ms"] <= e["objetivo_ms"],
    ),
    "CT-24": _Caso(
        "Política XML y SVG", "WEB-02", "LAB-30",
        "El lector debe desactivar entidades externas, scripts y recursos remotos.",
        "Tres indicadores de la política efectiva del lector.",
        dict(entidades_externas=False, scripts=False, recursos_remotos=False),
        dict(recursos_remotos=True),
        lambda e: not any(e.values()),
    ),
    "CT-25": _Caso(
        "Memoria del procesador", "OBS-01", "LAB-32",
        "El pico de memoria debe respetar el presupuesto sin terminaciones por agotamiento.",
        "Pico y límite en MiB, terminaciones por memoria insuficiente.",
        dict(pico_mib=96, limite_mib=128, terminaciones=0),
        dict(pico_mib=129),
        lambda e: e["pico_mib"] <= e["limite_mib"] and e["terminaciones"] == 0,
    ),
    "CT-26": _Caso(
        "Códecs y versiones", "DEP-01", "LAB-12",
        "El códec y su versión deben coincidir con el inventario aprobado.",
        "Alias y versión exacta de la dependencia cargada y autorizada.",
        dict(codec="alfa", aprobado="alfa", version="2.1", autorizada="2.1"),
        dict(version="2.0"),
        lambda e: e["codec"] == e["aprobado"] and e["version"] == e["autorizada"],
    ),
    "CT-27": _Caso(
        "Autenticidad del despliegue", "CI-01", "LAB-12",
        "La entrega debe coincidir con el artefacto aprobado y tener firma válida del emisor autorizado.",
        "Alias de huellas, verificación de firma y emisor frente al registro de aprobación.",
        dict(prevista="uno", observada="uno", firma=True, emisor="equipo", autorizado="equipo"),
        dict(firma=False),
        lambda e: e["prevista"] == e["observada"] and e["firma"] and e["emisor"] == e["autorizado"],
    ),
}


def catalogo() -> list[dict[str, str]]:
    return [
        dict(id=clave, nombre=c.nombre, unidad=c.unidad, lab=c.lab, control=c.control, evidencia=c.evidencia)
        for clave, c in _CASOS.items()
    ]


def _caso(id: str) -> _Caso:
    if type(id) is not str or id not in _CASOS:
        raise ValueError("Control desconocido.")
    return _CASOS[id]


def muestra(id: str, modo: str) -> Evento:
    caso = _caso(id)
    datos = caso.normal.copy()
    if modo == "incidente":
        datos.update(caso.cambio)
    elif modo == "sin_datos":
        del datos[next(iter(caso.cambio))]
    elif modo != "normal":
        raise ValueError("Modo desconocido.")
    return datos


def _valido(valor: object, referencia: object) -> bool:
    if type(valor) is not type(referencia):
        return False
    if type(valor) is int:
        return 0 <= valor <= 2**63 - 1
    if type(valor) is str:
        return 1 <= len(valor) <= 64 and valor.isprintable() and valor == valor.strip()
    return type(valor) is bool


def evaluar(id: str, datos: Evento) -> dict[str, str]:
    caso = _caso(id)
    if type(datos) is not dict or datos.keys() != caso.normal.keys():
        return dict(estado="sin_datos", motivo="Los campos del evento no coinciden con el contrato.")
    for campo, referencia in caso.normal.items():
        if not _valido(datos[campo], referencia):
            return dict(estado="sin_datos", motivo=f"Dato ausente o inválido en {campo}.")
    if caso.cumple(datos):
        return dict(estado="cumple", motivo="La muestra cumple la regla. " + caso.control)
    return dict(estado="desviacion", motivo="La muestra incumple la regla. " + caso.control)
