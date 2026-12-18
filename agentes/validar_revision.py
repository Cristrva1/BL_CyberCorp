"""Valida la coherencia y referencias de un informe de revisión de fuente."""
import argparse
import json
import re
from collections import Counter
from pathlib import Path, PurePosixPath

ESTADOS_UNIDAD = {"revisada", "pendiente", "excluida"}
ESTADOS_HALLAZGO = {"confirmado_fuente", "pendiente", "descartado"}
SEVERIDADES = {"informativa", "baja", "media", "alta", "critica"}


def exigir(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


def texto(valor):
    return isinstance(valor, str) and bool(valor.strip())


def indice_por_id(registros, campo):
    exigir(isinstance(registros, list), f"{campo} debe ser una lista")
    indice = {}
    for registro in registros:
        exigir(isinstance(registro, dict), f"Registro inválido en {campo}")
        identificador = registro.get("id")
        exigir(texto(identificador), f"Falta un ID válido en {campo}")
        exigir(identificador not in indice, f"ID duplicado en {campo}: {identificador}")
        indice[identificador] = registro
    return indice


def resolver_archivos(rutas, snapshot):
    exigir(isinstance(rutas, list) and bool(rutas), "Falta la lista de rutas permitidas")
    archivos = {}
    for ruta in rutas:
        exigir(isinstance(ruta, str) and re.fullmatch(r"[^\\:\x00-\x1f]+", ruta), f"Ruta inválida: {ruta}")
        relativa = PurePosixPath(ruta)
        exigir(
            not relativa.is_absolute() and str(relativa) == ruta and ".." not in relativa.parts,
            f"Ruta no permitida: {ruta}",
        )
        exigir(ruta not in archivos, f"Ruta repetida: {ruta}")
        destino = (snapshot / Path(*relativa.parts)).resolve(strict=True)
        exigir(destino.is_relative_to(snapshot) and destino.is_file(), f"Fuera del snapshot: {ruta}")
        archivos[ruta] = len(destino.read_text(encoding="utf-8").splitlines())
    return archivos


def validar(ruta_informe):
    informe = json.loads(ruta_informe.read_text(encoding="utf-8"))
    exigir(isinstance(informe, dict) and texto(informe.get("revision")), "Falta la revisión de referencia")
    carpeta = ruta_informe.resolve().parent
    esperada = carpeta / "snapshot"
    snapshot = esperada.resolve(strict=True)
    exigir(snapshot == esperada and snapshot.is_dir(), "El snapshot debe estar junto al informe")
    archivos = resolver_archivos(informe.get("allowed_paths"), snapshot)
    unidades = indice_por_id(informe.get("unidades"), "unidades")
    exigir(bool(unidades), "Faltan las unidades de revisión")
    for identificador, unidad in unidades.items():
        estado = unidad.get("estado")
        exigir(estado in ESTADOS_UNIDAD and texto(unidad.get("perfil")), f"Unidad inválida: {identificador}")
        if estado != "revisada":
            exigir(texto(unidad.get("motivo")), f"La unidad {identificador} requiere motivo")

    hallazgos = indice_por_id(informe.get("hallazgos"), "hallazgos")
    for identificador, hallazgo in hallazgos.items():
        estado = hallazgo.get("estado")
        exigir(estado in ESTADOS_HALLAZGO, f"Estado inválido: {identificador}")
        unidad = unidades.get(hallazgo.get("unidad"))
        exigir(unidad is not None and unidad["estado"] != "excluida", f"Unidad inválida: {identificador}")
        for campo in ("titulo", "autor", "motivo"):
            exigir(texto(hallazgo.get(campo)), f"Falta {campo}: {identificador}")
        referencias = hallazgo.get("referencias")
        exigir(isinstance(referencias, list), f"Faltan referencias: {identificador}")
        for referencia in referencias:
            exigir(isinstance(referencia, dict), f"Referencia inválida: {identificador}")
            archivo = referencia.get("path")
            inicio, fin = referencia.get("line_start"), referencia.get("line_end")
            exigir(isinstance(archivo, str) and archivo in archivos, f"Archivo no autorizado: {archivo}")
            exigir(
                type(inicio) is int and type(fin) is int and 1 <= inicio <= fin <= archivos[archivo],
                f"Rango inválido: {identificador}, {archivo}",
            )
        if estado == "confirmado_fuente":
            exigir(unidad["estado"] == "revisada" and bool(referencias), f"Sin evidencia revisada: {identificador}")
            for campo in ("revisor", "correccion", "propietario"):
                exigir(texto(hallazgo.get(campo)), f"Falta {campo}: {identificador}")
            exigir(
                hallazgo["revisor"].strip().casefold() != hallazgo["autor"].strip().casefold(),
                f"Falta revisión independiente: {identificador}",
            )
            exigir(hallazgo.get("severidad") in SEVERIDADES, f"Severidad inválida: {identificador}")
        else:
            exigir(hallazgo.get("severidad") is None, f"Severidad reservada a confirmados: {identificador}")

    cobertura = Counter(unidad["estado"] for unidad in unidades.values())
    decisiones = Counter(hallazgo["estado"] for hallazgo in hallazgos.values())
    return len(unidades), dict(cobertura), dict(decisiones)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("informe", type=Path)
    ruta = parser.parse_args().informe
    try:
        cantidad, cobertura, decisiones = validar(ruta)
    except (ValueError, OSError, TypeError) as error:
        parser.exit(1, f"Informe inválido: {error}\n")
    print(f"OK: {cantidad} unidades. Cobertura: {cobertura}. Hallazgos: {decisiones}.")


if __name__ == "__main__":
    main()
