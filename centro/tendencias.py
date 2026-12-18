"""Comparación en memoria de cortes verificados por el diario del centro."""
from collections import defaultdict
from datetime import datetime, timedelta


_HORA = timedelta(hours=1)


def _comparar(cortes, campo, serie):
    nombres = sorted({k for corte in cortes for k in corte["red"][campo]})
    return {
        nombre: [corte["red"][campo].get(nombre, 0) if punto["cobertura"] == "completa" else None
                 for corte, punto in zip(cortes, serie)]
        for nombre in nombres
    }


def _coincidencias(cortes, serie, lagunas, origen):
    # Una familia repetida durante diez horas del mismo lote solo aporta un corte.
    grupos = defaultdict(dict)
    for corte in cortes:
        for grupo in corte["red"]["grupos"]:
            if grupo["revisar"]:
                por_corte = grupos[grupo["familia"], grupo["region"]]
                n = corte["n"]
                por_corte[n] = por_corte.get(n, True) and grupo["confianza"] == "media"
    resultado = []
    for (familia, region), apariciones in sorted(grupos.items()):
        if len(apariciones) < 2:
            continue
        numeros = list(apariciones)
        motivos = []
        if origen == "simulacion":
            motivos.append("Guiones sintéticos repetibles.")
        elif origen == "loopback":
            motivos.append("Práctica local en una sola PC.")
        if region == "desconocida":
            motivos.append("Región sin determinar.")
        if not all(apariciones.values()):
            motivos.append("Algún grupo carece de corroboración suficiente entre sensores.")
        if any(numeros[0] < hueco["n"] <= numeros[-1] for hueco in lagunas):
            motivos.append("Hay lagunas entre las observaciones.")
        if any(p["n"] in apariciones and p["estado"] == "pausa" for p in serie):
            motivos.append("Al menos un corte requiere pausa.")
        resultado.append(dict(familia=familia, region=region, cortes=len(numeros), numeros=numeros,
                              confianza="baja" if motivos else "media",
                              motivo=" ".join(motivos) or
                              "Coincidencia regional repetida y corroborada por varios sensores."))
    return resultado


def resumen(cortes: list[dict]) -> dict:
    """Usa el orden del diario. Las acciones de gestión pueden intercalar números."""
    serie, lagunas = [], []
    claves = set()
    sede = cortes[0]["sede"] if cortes else None
    origen = cortes[0]["origen"] if cortes else None
    fin_anterior = None
    for corte in cortes:
        n, clave, red = corte["n"], corte["clave"], corte["red"]
        if corte["sede"] != sede or corte["origen"] != origen or origen not in (
                "simulacion", "loopback", "agregados"):
            raise ValueError("Se requiere una única sede y un único origen conocido.")
        if type(n) is not int or n < 1 or (serie and n <= serie[-1]["n"]) or clave in claves:
            raise ValueError("Cortes repetidos o fuera de orden.")
        claves.add(clave)
        if red["estado"] == "sin_datos":
            cobertura = "ausente"
        elif any(sensor["estado"] != "ok" for sensor in red["sensores"]):
            cobertura = "parcial"
        else:
            cobertura = "completa"
        if cobertura != "completa":
            lagunas.append(dict(n=n, motivo=cobertura, horas=None))

        # Las fechas del guion son fijas y los ensayos locales pueden compartir hora.
        inicio_utc = fin_utc = None
        if origen == "agregados" and red["horas_esperadas"]:
            fin = datetime.fromisoformat(corte["fin_ventana"])
            inicio = fin - (red["horas_esperadas"] - 1) * _HORA
            inicio_utc = inicio.isoformat().replace("+00:00", "Z")
            fin_utc = corte["fin_ventana"]
            if fin_anterior:
                faltan = (inicio - fin_anterior) // _HORA - 1
                if faltan < 0:
                    raise ValueError("Ventanas importadas solapadas o fuera de orden.")
                if faltan:
                    lagunas.append(dict(n=n, motivo="entre_ventanas", horas=faltan))
            fin_anterior = fin

        completa = cobertura == "completa"
        observado = cobertura != "ausente"
        serie.append(dict(clave=clave, n=n, estado=red["estado"], cobertura=cobertura,
                          total=red["total"] if completa else None,
                          coste=red["coste"] if completa else None, limite=red["limite"],
                          observado=red["total"] if observado else None,
                          coste_observado=red["coste"] if observado else None,
                          inicio_utc=inicio_utc, fin_utc=fin_utc,
                          horas=red["horas_esperadas"] if observado else None))

    return dict(sede=sede, origen=origen, serie=serie, lagunas=lagunas,
                familias=_comparar(cortes, "familias", serie),
                regiones=_comparar(cortes, "regiones", serie),
                coincidencias=_coincidencias(cortes, serie, lagunas, origen),
                excedidos=[p["n"] for p in serie if p["coste_observado"] is not None
                           and p["coste_observado"] > p["limite"]],
                alcance="Recurrencia por corte. Sin atribución ni confirmación de campañas.")
