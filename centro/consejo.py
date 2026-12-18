"""Colas departamentales de práctica sobre dictámenes ya coordinados."""

from graphlib import TopologicalSorter

from . import equipo, honeycomb


# Las referencias del catálogo asignan las tareas de primera línea. Aquí se
# concreta la segunda lectura de negocio y la supervisión transversal.
_MESAS = tuple(c["id"] for c in equipo.ejercicios())
_SENSORES = tuple(c["id"] for c in honeycomb.catalogo() if c["etapa"] == "simulado")
_FOCOS = {
    "ceo": ("IS-09", "CT-13", "CT-23"),
    "auditor": _MESAS + _SENSORES,
    "white": _MESAS,
    "ciso": ("CT-01", "CT-22", "IS-09"),
    "coo": ("IS-02", "IS-06", "IS-09"),
    "cto": ("CT-19", "CT-25", "CT-27"),
    "cfo": ("CT-13", "CT-14", "CT-16", "IS-02"),
    "legal": ("IS-06", "IS-08", "CT-22"),
    "privacidad": ("CT-22",),
    "riesgo": ("IS-01", "IS-02", "IS-09", "CT-20"),
    "grc": ("CT-10", "CT-27"),
    "lider-evaluacion": ("CT-01", "CT-03", "CT-20"),
    "lider-soc": _SENSORES,
    "direccion-honeycomb": _SENSORES,
    "csirt": ("HC-02", "CT-23"),
    "servicio": ("CT-04", "CT-05", "CT-23"),
    "continuidad": ("CT-23", "IS-07", "IS-09"),
    "comunicaciones": ("IS-09", "IS-08"),
    "mapa-superficie": ("CT-01", "CT-02", "CT-03", "CT-18"),
    "remediacion": ("CT-23", "CT-26", "CT-27", "IS-07"),
    "cloud": ("CT-01", "CT-10", "CT-19"),
    "l1": _SENSORES,
    "l2": ("HC-02", "HC-03", "CT-12"),
    "l3": ("CT-05", "CT-12", "CT-25"),
    "inteligencia": ("HC-01", "CT-12"),
    "soc-red": ("CT-05", "CT-12", "HC-03"),
    "siem": _SENSORES + ("IS-09",),
    "forense": ("IS-09", "CT-27"),
    "senuelos": ("HC-01",),
    "sensores": _SENSORES,
    "correlacion": _SENSORES,
    "geo": _SENSORES,
    "costes": ("HC-03", "CT-04", "CT-25"),
    "contencion": ("HC-02", "HC-03", "CT-12"),
    "investigacion": ("HC-01", "HC-02", "CT-09"),
    "facilitacion-purple": _MESAS,
    "suplente": ("IS-01", "IS-09"),
    "evaluacion": _MESAS,
    "instructor": _MESAS,
    "evaluador": _MESAS,
    "observador": _MESAS,
    "custodio": ("IS-04", "IS-07", "CT-27"),
    "arquitectura": ("CT-02", "CT-18", "CT-20"),
    "desarrollo": ("CT-21", "CT-24", "CT-26"),
    "qa": ("CT-14", "CT-15", "CT-16"),
    "windows": ("IS-04", "CT-26"),
    "linux": ("CT-01", "CT-19", "CT-27"),
    "redes": ("CT-05", "CT-12", "CT-18"),
    "bases": ("CT-07", "CT-11", "CT-15"),
    "nube": ("CT-10", "CT-18", "CT-25"),
    "copias": ("CT-23", "IS-07"),
    "mantenimiento": ("CT-26", "CT-27", "IS-07"),
    "rrhh": ("IS-04", "IS-05", "IS-08"),
    "bajas": ("IS-05", "CT-06"),
    "revisor": ("IS-01", "IS-02", "IS-07"),
    "alumno": _MESAS,
    "crm": ("IS-08", "CT-11"),
    "idp": ("IS-03", "CT-08"),
    "facturacion": ("CT-13", "IS-02"),
    "notificaciones": ("IS-09",),
}
_ACTIVIDAD = {"A0": "observar", "A1": "clasificar", "A2": "proponer", "A3": "coordinar"}


def _validar(tareas):
    """Recalcular las asignaciones y descartar todo texto libre del origen."""
    if type(tareas) is not list or len(tareas) > len(equipo._TURNOS):
        raise ValueError("Lote de coordinación inválido.")
    datos = []
    for fila in tareas:
        if type(fila) is not dict:
            raise ValueError("Se esperaba un dictamen por tarea.")
        datos.append(dict(id=fila.get("id"), estado=fila.get("estado")))
    base = equipo.coordinar(datos, limite=len(equipo._TURNOS))
    casos = {}
    for fila, referencia in zip(tareas, base, strict=True):
        if referencia["id"].startswith("HC-") and referencia["id"] not in _SENSORES:
            raise ValueError("Un sensor propuesto no aporta evidencia al consejo.")
        decision = fila.get("decision")
        if (any(fila.get(c) != referencia[c] for c in ("autor", "revisor", "orden"))
                or decision not in (referencia["decision"], "abstenerse")
                or fila.get("motor") not in ("reglas", "adaptador")):
            raise ValueError("Responsable, orden o decisión incoherente.")
        traza = fila.get("traza")
        if type(traza) is not list or len(traza) not in (0, 2):
            raise ValueError("Traza de coordinación inválida.")
        if decision != "abstenerse":
            if traza != referencia["traza"]:
                raise ValueError("Falta la revisión independiente.")
        elif traza:
            if not referencia["traza"] or traza == referencia["traza"]:
                raise ValueError("Abstención sin respaldo.")
            for paso, turno in zip(traza, referencia["traza"], strict=True):
                if (type(paso) is not dict or paso.keys() != turno.keys()
                        or paso["rol"] != turno["rol"] or paso["turno"] != turno["turno"]
                        or paso["dictamen"] not in ("registrar", "escalar", "abstenerse", "error", "invalida")):
                    raise ValueError("Revisión fallida sin trazabilidad.")
        casos[referencia["id"]] = (referencia["estado"], decision)
    return casos


def _plan():
    perfiles = {p["id"]: p for p in equipo.catalogo()}
    dependencias = {alias: [] for alias in perfiles}
    for alias, perfil in perfiles.items():
        supervisor = perfil["supervisor"]
        if supervisor != "humano":
            dependencias[supervisor].append(alias)
        foco = set(perfil["tareas"]) | set(_FOCOS.get(alias, ()))
        propias = sorted(k for k in foco if not k.startswith("HC-") or k in _SENSORES)
        actividad = _ACTIVIDAD[perfil["nivel"]]
        if not propias or not set(propias) <= equipo._TURNOS.keys() or actividad not in perfil["permisos"]:
            raise ValueError("Perfil sin encargo válido.")
        perfil.update(propias=propias, actividad=actividad)
    return perfiles, dependencias


def _muestra(modelo, perfil, casos):
    alias = perfil["id"]
    supervisor = perfil["supervisor"]
    revisables = [k for k in perfil["propias"] if k in casos and casos[k][1] != "abstenerse"]
    if not revisables:
        return dict(resultado="sin_evidencia", traza=[])
    clave = min(revisables, key=lambda k: (casos[k][0] != "desviacion", k))
    estado, esperado = casos[clave]
    traza = []
    for turno, puesto in (("autor", alias), ("revisor", supervisor)):
        voto = equipo._consulta(modelo, clave, estado, turno, puesto)
        traza.append(dict(turno=turno, rol=puesto, dictamen=voto))
    resultado = "coincide" if all(p["dictamen"] == esperado for p in traza) else "discrepancia"
    return dict(id=clave, estado=estado, resultado=resultado, traza=traza)


def _resumir(casos, propias, hijos):
    refs = set(propias)
    bloqueadas = set()
    for hijo in hijos:
        refs.update(hijo["evidencia"]["refs"])
        bloqueadas.update(hijo["evidencia"]["pendientes"])
    ausentes = refs.difference(casos)
    pendientes = ausentes | bloqueadas | {k for k in refs & casos.keys() if casos[k][1] == "abstenerse"}
    fallos = sorted(k for k in refs & casos.keys() if casos[k][0] == "desviacion")
    return dict(total=len(refs), cubiertas=len(refs - pendientes), fallos=len(fallos),
                abstenciones=len(pendientes), refs=sorted(refs), pendientes=sorted(pendientes),
                desviaciones=fallos, ausentes=sorted(ausentes))


def deliberar(tareas: list[dict], *, modelo: equipo.Modelo | None = None,
              rol: str | None = None) -> list[dict]:
    """Consumir las colas de abajo arriba y elevar resúmenes únicos al supervisor."""
    perfiles, dependencias = _plan()
    if (modelo is None) != (rol is None):
        raise ValueError("Indique juntos el adaptador y el rol.")
    if rol is not None:
        if type(rol) is not str or rol not in perfiles or not callable(modelo):
            raise ValueError("Perfil o modelo desconocido.")
        supervisor = perfiles[rol]["supervisor"]
        if (supervisor == "humano" or supervisor == rol
                or any("proponer" not in perfiles[r]["permisos"] for r in (rol, supervisor))):
            raise ValueError("Se requieren dos perfiles virtuales distintos con permiso de propuesta.")

    casos = _validar(tareas)
    # Materializar el orden antes de invocar el adaptador para descartar ciclos.
    cola = list(TopologicalSorter(dependencias).static_order())
    resueltos = {}
    for orden, alias in enumerate(cola, 1):
        perfil = perfiles[alias]
        hijos = [resueltos[h] for h in dependencias[alias]]
        ev = _resumir(casos, perfil["propias"], hijos)
        muestra = _muestra(modelo, perfil, casos) if alias == rol else None
        if muestra and muestra["resultado"] == "discrepancia":
            if muestra["id"] not in ev["pendientes"]:
                ev["pendientes"].append(muestra["id"])
                ev["pendientes"].sort()
                ev["cubiertas"] -= 1
                ev["abstenciones"] += 1

        estado = "desviacion" if ev["fallos"] else "sin_datos" if ev["pendientes"] else "cumple"
        # La discrepancia no borra el fallo observado. Para escalar basta un
        # desvío con revisión válida, incluso si existen otros casos abiertos.
        confirmadas = set(ev["desviaciones"]).difference(ev["pendientes"])
        if muestra and muestra["resultado"] != "coincide":
            decision, motivo = "abstenerse", "Muestra sin acuerdo verificable."
        elif confirmadas:
            decision, motivo = "escalar", "Hay desviaciones con revisión completa."
        elif ev["pendientes"]:
            decision, motivo = "abstenerse", "Faltan datos o revisión independiente."
        else:
            decision, motivo = "registrar", "Cobertura completa sin desviaciones."
        if perfil["nivel"] == "A0":
            decision, motivo = "abstenerse", "Observación remitida sin facultad de clasificación."
        elif perfil["nivel"] == "A1":
            decision, motivo = "abstenerse", "Clasificación remitida sin facultad de propuesta."

        humana = perfil["supervisor"] == "humano"
        if humana:
            motivo += " Pendiente de revisión humana."
        prioridad = sorted(confirmadas) or ev["pendientes"] or perfil["propias"]
        encargo = dict(objetivo=perfil["funcion"], referencia=prioridad[0],
                       criterio="desviacion" if confirmadas else
                                "pendiente" if ev["pendientes"] else "control")
        traza = [
            dict(paso="recibir", propias=perfil["propias"], dependencias=[
                dict(id=h["id"], estado=h["estado"], decision=h["decision"]) for h in hijos]),
            dict(paso=perfil["actividad"], estado=estado, decision=decision),
            dict(paso="remitir", destino=perfil["supervisor"]),
        ]
        resueltos[alias] = dict(
            id=alias, orden=orden, nombre=perfil["nombre"], area=perfil["area"],
            funcion=perfil["funcion"], supervisor=perfil["supervisor"], nivel=perfil["nivel"],
            actividad=perfil["actividad"], encargo=encargo, dependencias=dependencias[alias], estado=estado,
            decision=decision, motivo=motivo, evidencia=ev, muestra=muestra, traza=traza,
            revision_humana_pendiente=humana,
        )
    return list(resueltos.values())
