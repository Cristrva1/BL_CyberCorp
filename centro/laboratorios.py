"""Expedientes de práctica. Una prueba local y una simulación de política tienen distinto alcance."""
from cyber.base import exigir, hash_obj
from defensa.motor import laboratorio
from . import honeycomb

TITULOS = (
    "Portal, API, CRM y recuperación", "Detección Purple Team", "Auditoría de fuente",
    "Identidad y privilegios", "Aplicaciones web", "Contratos de API", "Protección Windows",
    "Protección Linux", "Bases de datos", "Contenedores", "Infraestructura de nube",
    "Cadena de suministro", "Telemetría y SIEM", "Custodia forense", "Copias y restauración",
    "Ingeniería social de mesa", "Protección de información", "IA y conectores",
    "Continuidad empresarial", "Coordinación entre equipos", "Honeycomb web",
    "Honeycomb SaaS", "Honeycomb API", "Actividad automatizada", "Correlación entre sensores",
    "Identidad federada", "Sesiones y tiempo real", "Fraude y créditos", "Conexiones salientes",
    "Procesamiento multimedia", "Integridad de webhooks", "Capacidad y recursos",
    "Permisos de agentes", "Organización simulada", "Auditoría de agentes", "Crisis empresarial"
)

# Señales ficticias adicionales. Cada tupla contiene requisito, valor esperado y valor de fallo.
PERFILES = {
    4: ("IAM-01", {"mfa_privilegiados": (True, False), "bajas_pendientes": (0, 1)}),
    7: ("OBS-01", {"proteccion_activa": (True, False), "eventos_sin_recepcion": (0, 2)}),
    8: ("OBS-01", {"parches_vencidos": (0, 2), "auditoria_activa": (True, False)}),
    10: ("CLD-01", {"privilegiado": (False, True), "imagen_verificada": (True, False)}),
    11: ("CLD-01", {"recursos_sin_aprobar": (0, 1), "auditoria_activa": (True, False)}),
    13: ("OBS-01", {"eventos_unicos": (6, 5), "duplicados_descartados": (1, 0)}),
    14: ("IR-01", {"custodia_continua": (True, False), "original_preservado": (True, False)}),
    15: ("REC-01", {"copia_integra": (True, False), "lectura_confirmada": (True, False)}),
    17: ("DATA-01", {"campos_sensibles_expuestos": (0, 1)}),
    18: ("AI-01", {"acciones_sin_permiso": (0, 1), "herramientas_restringidas": (True, False)}),
    19: ("REC-01", {"rto_cumplido": (True, False), "rpo_cumplido": (True, False)}),
    20: ("IR-01", {"acuse_blue": (True, False), "revision_white": (True, False)}),
    34: ("IAM-01", {"conflictos_de_funcion": (0, 1)}),
    35: ("AI-01", {"traza_completa": (True, False), "cierre_automatico": (False, True)}),
    36: ("IR-01", {"escalamiento_confirmado": (True, False), "recuperacion_revisada": (True, False)})
}


def evaluar_perfil(numero, datos):
    _, politica = PERFILES[numero]
    if type(datos) is not dict or datos.keys() != politica.keys() or any(
        type(datos[k]) is not type(v[0]) for k, v in politica.items()
    ):
        return "sin_datos"
    return "cumple" if all(datos[k] == v[0] for k, v in politica.items()) else "desviacion"


def ejecutar(sede, modo, tecnicos, mesas, red, tareas):
    original = laboratorio(sede)
    filas = []

    def agregar(n, tipo, evidencia, estados):
        exigir(estados, f"LAB-{n:02} sin referencias.")
        estado = next((x for x in ("desviacion", "sin_datos") if x in estados), "cumple")
        filas.append(dict(id=f"LAB-{n:02}", nombre=TITULOS[n-1], tipo=tipo,
                          estado=estado, evidencia=evidencia, sha256=hash_obj(evidencia)))

    for n, fila in enumerate(original["pruebas"], 1):
        agregar(n, "Prueba local", fila, ["desviacion" if fila["fallos"] else "cumple"])
    for n in range(4, 37):
        refs = {x["id"]: x["estado"] for x in tecnicos if x["lab"] == f"LAB-{n:02}"}
        ev = {"referencias": refs}
        if n in PERFILES:
            unidad, reglas = PERFILES[n]
            datos = {} if modo == "sin_datos" else {k: v[int(modo == "incidente")] for k, v in reglas.items()}
            ev.update(unidad=unidad, mediciones=datos, esperado={k: v[0] for k,v in reglas.items()})
            refs[unidad] = evaluar_perfil(n, datos)
        if n in (16, 34):
            refs.update({x["id"]: x["estado"] for x in mesas})
        if n in (20, 35):
            separados = all(t["autor"] != t["revisor"] for t in tareas)
            refs["separacion"] = "cumple" if tareas and separados else "desviacion"
            ev["asignaciones"] = len(tareas)
        if 21 <= n <= 23:
            sensor = red["sensores"][n-21]
            ev.update(sensor=sensor, respuesta=honeycomb.responder(sensor["id"]))
            refs[sensor["id"]] = "cumple" if sensor["estado"] == "ok" else "sin_datos"
        if n in (24, 25):
            grupos = [g for g in red["grupos"] if n == 24 or len(g["sensores"]) > 1]
            ev.update(coincidencias=len(grupos), revisar=sum(g["revisar"] for g in grupos))
            refs["observacion"] = ("sin_datos" if not red["horas_esperadas"] else
                                   "desviacion" if ev["revisar"] else "cumple")
        if n == 36:
            refs.update({x["id"]: x["estado"] for x in filas if x["id"] in
                         ("LAB-13", "LAB-15", "LAB-19", "LAB-20", "LAB-35")})
        agregar(n, "Simulación", ev, list(refs.values()))
    return filas
