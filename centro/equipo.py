"""Organización virtual de mesa. El motor sólo consume estados de ejercicios."""

from typing import Protocol


class Modelo(Protocol):
    """Una consulta aislada, sin historial. El adaptador impone el plazo de respuesta."""

    def __call__(self, solicitud: dict) -> dict: ...


# El supervisor recibe una propuesta. Ningún nivel concede facultades operativas.
_PERMISOS = {
    "A0": ("observar",),
    "A1": ("observar", "clasificar"),
    "A2": ("observar", "clasificar", "proponer"),
    "A3": ("observar", "clasificar", "proponer", "coordinar"),
}
_PLANTILLA = {}


def _grupo(area, supervisor, nivel, puestos):
    for clave, nombre, funcion in puestos:
        if clave in _PLANTILLA:
            raise ValueError("Puesto repetido")
        _PLANTILLA[clave] = dict(id=clave, nombre=nombre, area=area, funcion=funcion,
                                 supervisor=supervisor, nivel=nivel)


_grupo("Dirección", "humano", "A2", [
    ("ceo", "CEO", "Priorizar objetivos de negocio y continuidad"),
    ("auditor", "Auditor independiente", "Contrastar dictámenes con la evidencia"),
    ("white", "White", "Delimitar el ejercicio y proponer su pausa"),
])
_grupo("Dirección", "ceo", "A2", [
    ("ciso", "CISO", "Proponer el tratamiento de riesgos de seguridad"),
    ("coo", "COO", "Estimar el impacto operativo"),
    ("cto", "CTO", "Contrastar decisiones técnicas con el servicio"),
    ("cfo", "CFO", "Revisar pérdidas y límites de gasto"),
    ("legal", "Asesoría legal", "Identificar cuestiones que requieren dictamen jurídico"),
    ("privacidad", "Privacidad", "Revisar minimización, acceso y retención"),
    ("riesgo", "Dueño del riesgo", "Documentar riesgo residual para decisión humana"),
])
_grupo("Gobierno", "ciso", "A2", [
    ("grc", "GRC", "Vincular controles con evidencia y responsables"),
    ("lider-evaluacion", "Líder de evaluación", "Delimitar las unidades revisables"),
    ("lider-soc", "Líder del SOC", "Priorizar señales y revisiones"),
    ("direccion-honeycomb", "Dirección Honeycomb", "Delimitar sensores y presupuesto simulado"),
    ("csirt", "Comandante CSIRT", "Proponer prioridades del incidente"),
])
_grupo("Gobierno", "coo", "A2", [
    ("servicio", "Dueño del servicio", "Contrastar disponibilidad con los objetivos"),
    ("continuidad", "Continuidad", "Evaluar alternativas ante una interrupción"),
    ("comunicaciones", "Comunicaciones", "Proponer destinatarios para revisión humana"),
])
_grupo("Coordinación", "white", "A3", [
    ("coordinador", "Coordinador", "Asignar extractos y reconciliar dictámenes"),
])
_grupo("Revisión defensiva", "lider-evaluacion", "A2", [
    ("mapa-superficie", "Mapa de superficie", "Clasificar componentes declarados"),
    ("identidad-autorizacion", "Identidad y autorización", "Contrastar permisos y vigencia"),
    ("appsec-validacion", "Validación AppSec", "Revisar contratos de entrada y salida"),
    ("datos-privacidad", "Datos y privacidad", "Analizar exposición de campos"),
    ("infra-configuracion", "Infraestructura", "Comparar ajustes con la política"),
    ("suministro-dependencias", "Cadena de suministro", "Examinar procedencia de dependencias"),
    ("ia-conectores", "IA y conectores", "Verificar separación de datos e instrucciones"),
    ("remediacion", "Remediación", "Proponer correcciones y pruebas de reversión"),
    ("evaluacion-red", "Evaluación de red", "Evaluar límites de segmentos ficticios"),
    ("api", "Evaluación de API", "Comprobar contratos entre servicios"),
    ("logica", "Lógica de negocio", "Revisar invariantes del flujo"),
    ("fraude", "Prevención de fraude", "Comprobar separación de funciones"),
    ("cloud", "Evaluación cloud", "Revisar alcance de permisos de nube"),
])
_grupo("Revisión independiente", "auditor", "A2", [
    ("validacion-independiente", "Validación independiente", "Contrastar el caso sin el borrador del autor"),
])
_grupo("Blue", "lider-soc", "A2", [
    ("deteccion-blue", "Detección Blue", "Diseñar criterios de detección"),
    ("l1", "Analista L1", "Clasificar señales iniciales"),
    ("l2", "Analista L2", "Correlacionar casos y fuentes"),
    ("l3", "Analista L3", "Registrar hipótesis de causa raíz"),
    ("inteligencia", "Inteligencia", "Contextualizar indicadores sintéticos"),
    ("endpoint", "Endpoint", "Evaluar telemetría del equipo"),
    ("soc-red", "Red del SOC", "Contrastar señales de red"),
    ("soc-identidad", "Identidad del SOC", "Revisar alertas de accesos"),
    ("siem", "Ingeniería SIEM", "Evaluar reglas y cobertura"),
    ("forense", "Forense", "Reconstruir la cronología de práctica"),
])
_grupo("Honeycomb", "direccion-honeycomb", "A2", [
    ("senuelos", "Señuelos sintéticos", "Revisar etiquetas del inventario ficticio"),
    ("sensores", "Sensores", "Identificar lagunas de observación"),
    ("bots", "Clasificador de bots", "Distinguir categorías de actividad simulada"),
    ("comportamiento", "Analista de comportamiento", "Interpretar secuencias de eventos"),
    ("correlacion", "Correlación", "Agrupar eventos por caso"),
    ("geo", "Análisis geográfico", "Analizar regiones agregadas ficticias"),
    ("costes", "Costes", "Comparar consumo y presupuesto"),
    ("contencion", "Contención", "Proponer límites reversibles"),
    ("investigacion", "Investigación", "Separar hipótesis de evidencia"),
])
_grupo("Mesa", "white", "A2", [
    ("facilitacion-purple", "Facilitación Purple", "Comparar control esperado con resultado"),
    ("suplente", "Suplente White", "Revisar criterios de relevo"),
    ("evaluacion", "Evaluación", "Puntuar cobertura de la mesa"),
    ("instructor", "Instructor", "Preparar objetivos didácticos"),
    ("evaluador", "Evaluador", "Cotejar respuestas con la rúbrica"),
])
_grupo("Mesa", "white", "A0", [
    ("observador", "Observador", "Observar rondas asignadas"),
    ("custodio", "Custodio", "Comprobar integridad del extracto"),
])
_grupo("Respuesta", "csirt", "A2", [
    ("recuperacion", "Recuperación", "Evaluar el retorno seguro del servicio"),
])
_grupo("Ingeniería", "cto", "A2", [
    ("arquitectura", "Arquitectura", "Revisar fronteras de confianza"),
    ("desarrollo", "Desarrollo", "Proponer cambios en código"),
    ("qa", "QA", "Definir regresiones"),
    ("devsecops", "DevSecOps", "Verificar condiciones para una entrega"),
    ("plataforma", "Plataforma", "Analizar capacidad y aislamiento"),
    ("windows", "Windows", "Revisar políticas de estaciones"),
    ("linux", "Linux", "Revisar permisos de servicios"),
    ("redes", "Redes", "Revisar separación de redes"),
    ("bases", "Bases de datos", "Revisar integridad de registros"),
    ("contenedores", "Contenedores", "Examinar límites del entorno de ejecución"),
    ("nube", "Nube", "Proponer ajustes de infraestructura virtual"),
    ("observabilidad", "Observabilidad", "Revisar métricas y trazas"),
    ("copias", "Copias de seguridad", "Contrastar cobertura de respaldos"),
    ("secretos", "Gestión de secretos", "Revisar referencias sin acceder a valores"),
    ("mantenimiento", "Mantenimiento", "Evaluar ventanas de cambios"),
])
_grupo("Usuarios ficticios", "coo", "A1", [
    ("director", "Director", "Distinguir solicitud y autorización"),
    ("gerente", "Gerente", "Comprobar delegaciones"),
    ("supervisor", "Supervisor", "Reconocer excepciones"),
    ("vendedor", "Vendedor", "Clasificar solicitudes comerciales"),
    ("prospecto", "Prospecto", "Representar una consulta inicial"),
    ("cliente", "Cliente", "Identificar el ámbito de sus datos"),
    ("administrador", "Administrador", "Contrastar alcance de privilegios"),
    ("operador", "Operador", "Detectar incidencias del proceso"),
    ("asistente", "Asistente", "Comprobar origen documental"),
    ("contador", "Contador", "Conciliar comprobantes ficticios"),
    ("tesorero", "Tesorero", "Verificar cambios de cuenta"),
    ("pagos", "Pagos", "Comprobar doble autorización"),
    ("rrhh", "RR. HH.", "Clasificar movimientos laborales"),
    ("reclutador", "Reclutador", "Comprobar tratamiento de expedientes"),
    ("empleado", "Empleado", "Identificar vías de soporte"),
    ("altas", "Altas", "Revisar solicitudes de acceso"),
    ("bajas", "Bajas", "Comprobar fin de vigencia"),
    ("soporte", "Soporte técnico", "Verificar recuperación de identidad"),
    ("supervisor-despliegue", "Supervisor de despliegue", "Verificar evidencia de liberación"),
    ("lector", "Lector", "Distinguir acceso y edición"),
    ("revisor", "Revisor", "Verificar separación de funciones"),
    ("alumno", "Alumno", "Clasificar casos de mesa"),
    ("proveedor", "Proveedor", "Representar una relación contractual"),
])
_grupo("Servicios simulados", "servicio", "A0", [
    ("crm", "CRM", "Representar el registro comercial"),
    ("idp", "IdP", "Representar una constatación de identidad"),
    ("facturacion", "Facturación", "Representar un comprobante"),
    ("notificaciones", "Notificaciones", "Representar un acuse sin emitir mensajes"),
    ("ia", "IA simulada", "Representar una respuesta sin autoridad"),
])
_PAREJAS = "abcde"
_grupo("Parejas", "instructor", "A2", [
    (letra + turno, letra.upper() + turno, "Dictaminar su caso o revisar el de otra pareja")
    for letra in _PAREJAS for turno in "12"
])

# Nombre, origen, actor, revisión y dos comprobaciones complementarias.
_MESAS = (
    ("Autoridad", "director", "asistente", "gerente", "Delegación vigente", "Canal independiente"),
    ("Cambio bancario", "proveedor", "tesorero", "pagos", "Titular validado", "Doble autorización"),
    ("Recuperación", "empleado", "soporte", "soc-identidad", "Identidad comprobada", "Sesión anterior revocada"),
    ("Documento", "prospecto", "reclutador", "endpoint", "Origen registrado", "Apertura aislada"),
    ("Permisos", "altas", "administrador", "identidad-autorizacion", "Alcance mínimo", "Caducidad definida"),
    ("Proveedor", "proveedor", "contador", "grc", "Contrato vigente", "Registro conciliado"),
    ("Despliegue", "desarrollo", "supervisor-despliegue", "qa", "Artefacto verificado", "Reversión probada"),
    ("Privacidad", "cliente", "vendedor", "privacidad", "Finalidad definida", "Campos mínimos"),
    ("Escalamiento", "operador", "supervisor", "csirt", "Prioridad asignada", "Acuse registrado"),
    ("Instrucciones de IA", "ia", "lector", "ia-conectores", "Fuente identificada", "Contenido tratado como datos"),
)


def ejercicios() -> list[dict]:
    return [dict(id=f"IS-{i:02}", nombre=nombre, origen=origen, actor=actor, revisor=revisor,
                 control=f"{primero} • {segundo}", criterios=[primero, segundo])
            for i, (nombre, origen, actor, revisor, primero, segundo) in enumerate(_MESAS, 1)]


def simular(modo: str) -> list[dict]:
    """Se inyecta el fallo del segundo requisito o su falta de evidencia."""
    if modo not in ("normal", "incidente", "sin_datos"):
        raise ValueError("Modo de mesa desconocido")
    filas = ejercicios()
    for caso in filas:
        a, b = caso["criterios"]
        evidencia = {a: True, b: {"normal": True, "incidente": False, "sin_datos": None}[modo]}
        if None in evidencia.values():
            estado, motivo = "sin_datos", f"Falta evidencia de «{b}»."
        elif all(evidencia.values()):
            estado, motivo = "cumple", "Se verifican ambos criterios de mesa."
        else:
            estado, motivo = "desviacion", f"Falla el control «{b}»."
        caso.update(estado=estado, motivo=motivo, evidencia=evidencia)
    return filas


def _asignaciones():
    asignados = {}
    controles = (
        "identidad-autorizacion", "appsec-validacion", "api", "plataforma", "observabilidad",
        "identidad-autorizacion", "api", "identidad-autorizacion", "soc-identidad", "secretos",
        "appsec-validacion", "evaluacion-red", "fraude", "logica", "logica", "fraude", "logica",
        "infra-configuracion", "contenedores", "ia-conectores", "appsec-validacion",
        "datos-privacidad", "recuperacion", "appsec-validacion", "plataforma",
        "suministro-dependencias", "devsecops",
    )
    miel = ("sensores", "comportamiento", "bots", "correlacion", "investigacion", "senuelos",
            "contencion", "costes", "geo", "investigacion", "correlacion", "sensores")
    for i, autor in enumerate(controles, 1):
        asignados[f"CT-{i:02}"] = autor, "validacion-independiente"
    for i, autor in enumerate(miel, 1):
        asignados[f"HC-{i:02}"] = autor, "deteccion-blue"
    for i, caso in enumerate(ejercicios()):
        vuelta, pareja = divmod(i, len(_PAREJAS))
        asignados[caso["id"]] = (_PAREJAS[pareja] + str(vuelta + 1),
                                 _PAREJAS[(pareja + 1) % len(_PAREJAS)] + str(2 - vuelta))
    for autor, revisor in asignados.values():
        if autor == revisor or any(_PLANTILLA[p]["nivel"] != "A2" for p in (autor, revisor)):
            raise ValueError("Separación de funciones inválida")
    return asignados


_TURNOS = _asignaciones()
_REGLA = {"cumple": "registrar", "desviacion": "escalar", "sin_datos": "abstenerse"}


def catalogo() -> list[dict]:
    activacion = {clave: [] for clave in _PLANTILLA}
    for tarea, roles in _TURNOS.items():
        for rol in (*roles, "coordinador"):
            activacion[rol].append(tarea)
    for caso in ejercicios():
        for campo in ("origen", "actor", "revisor"):
            activacion[caso[campo]].append(caso["id"])
    return [dict(p, permisos=list(_PERMISOS[p["nivel"]]), tareas=activacion[clave])
            for clave, p in _PLANTILLA.items()]


def _consulta(modelo, clave, estado, turno, rol):
    if modelo is None:
        return _REGLA[estado]
    try:
        salida = modelo(dict(id=clave, estado=estado, rol=rol, turno=turno))
        if (type(salida) is dict and salida.keys() == {"id", "decision"}
                and type(salida["id"]) is str and salida["id"] == clave
                and type(salida["decision"]) is str and salida["decision"] in _REGLA.values()):
            return salida["decision"]
    except Exception:
        # No exponer mensajes del adaptador en la bitácora.
        return "error"
    return "invalida"


def coordinar(tareas: list[dict], *, limite: int, modelo: Modelo | None = None) -> list[dict]:
    """Validar el lote completo antes de la primera consulta. Memoria local por sesión."""
    if type(limite) is not int or not 1 <= limite <= len(_TURNOS):
        raise ValueError("Límite de tareas fuera de rango")
    if type(tareas) is not list or len(tareas) > len(_TURNOS):
        raise ValueError("Lote inválido")
    if modelo is not None and not callable(modelo):
        raise ValueError("Se requiere un adaptador invocable")
    memoria = {}
    for tarea in tareas:
        if (type(tarea) is not dict or tarea.keys() != {"id", "estado"}
                or type(tarea["id"]) is not str or tarea["id"] not in _TURNOS
                or type(tarea["estado"]) is not str or tarea["estado"] not in _REGLA
                or tarea["id"] in memoria):
            raise ValueError("Tarea desconocida, repetida o fuera de contrato")
        memoria[tarea["id"]] = tarea["estado"]

    resultados = []
    for orden, (clave, estado) in enumerate(memoria.items(), 1):
        autor, revisor = _TURNOS[clave]
        traza = []
        decision = "abstenerse"
        if orden > limite:
            motivo = "Límite de tareas alcanzado."
        elif estado == "sin_datos":
            motivo = "Evidencia insuficiente."
        else:
            for turno, rol in (("autor", autor), ("revisor", revisor)):
                voto = _consulta(modelo, clave, estado, turno, rol)
                traza.append(dict(turno=turno, rol=rol, dictamen=voto))
            if all(paso["dictamen"] == _REGLA[estado] for paso in traza):
                decision = _REGLA[estado]
                motivo = "Ambos dictámenes coinciden con la regla."
            else:
                motivo = "Revisión humana pendiente por discrepancia o dictamen incompleto."
        resultados.append(dict(id=clave, estado=estado, orden=orden, autor=autor, revisor=revisor,
                               decision=decision, motivo=motivo, traza=traza,
                               motor="reglas" if modelo is None else "adaptador"))
    return resultados
