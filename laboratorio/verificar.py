"""Validar el informe contra scripts locales e imágenes previstas. Sin ejecutar Docker."""
from argparse import ArgumentParser
from datetime import datetime, timezone
import json
from pathlib import Path

from cyber.base import exigir, hash_obj, sha
from defensa.informes import tabla
from defensa.politica import unico
from .__main__ import BASE, PRUEBAS, cargar

# La versión anterior solo ejecutaba dos ejercicios. No atribuirle las pruebas nuevas.
VERSION_INICIAL = "eea01244c0241c84246b41c24e7fee4e45810d1a27895062e8a054845aaccd9c"
TITULOS = {
    "aplicacion.py": "Portal HTTP y registro de eventos",
    "postgres.sh": "PostgreSQL y recuperación lógica",
    "sondas.py": "Disponibilidad y pérdida de telemetría",
    "redis.sh": "Redis, permisos y persistencia",
    "recuperacion.sh": "Recuperación física de PostgreSQL",
}

CRITERIOS = {
    "http": "El cliente recibe los códigos y cuerpos previstos para los seis accesos.",
    "aislamiento": "Cada sede lee su recurso. El acceso cruzado devuelve 403 sin cuerpo.",
    "revocacion": "Una sesión retirada devuelve 401 y no emite cookie.",
    "cookie": "La respuesta autorizada declara Secure, HttpOnly, SameSite estricto y no-store.",
    "brecha": "El receptor detecta el salto en la secuencia de seis eventos.",
    "reingesta": "La llegada tardía recompone la secuencia y los totales por estado.",
    "duplicado": "El mismo evento llega dos veces y cuenta una sola vez.",
    "conflicto": "Un identificador repetido con otro resultado se separa para revisión.",
    "firma": "El receptor rechaza un mensaje alterado que conserva la firma original.",
    "rls": "Dos roles consultan la misma tabla y obtienen solo las filas de su sede.",
    "observador": "El rol de observación lee estadísticas y obtiene cero filas operativas.",
    "escritura_denegada": "PostgreSQL deniega la escritura del observador y el alta cruzada con SQLSTATE 42501.",
    "copia_alterada_rechazada": "La verificación de SHA-256 detecta un byte añadido al respaldo.",
    "restauracion": "La copia íntegra recupera las filas ordenadas con la misma huella en otra base.",
    "permisos_restaurados": "Tras restaurar se repiten las lecturas y denegaciones con los roles del mismo clúster.",
    "disponibilidad": "La aplicación responde y su sonda de disponibilidad informa 503.",
    "tiempo_acotado": "La sonda abandona la respuesta lenta al vencer su plazo.",
    "credencial": "Un rechazo 401 se clasifica como pérdida de acceso.",
    "cuota": "El monitor distingue un límite 429 de un fallo del servicio.",
    "tamano": "Se rechaza una respuesta que rebasa el límite de bytes.",
    "duplicidad_json": "Dos valores para la misma clave invalidan la respuesta.",
    "persistencia_alerta": "Dos fallos consecutivos abren el caso. Un 401 posterior lo mantiene abierto.",
    "retest": "Dos lecturas conformes dejan el caso para revisión humana.",
    "alcance_redis": "El observador solo lee la clave de su sede.",
    "escritura_redis": "El servidor rechaza la escritura del observador y preserva el valor.",
    "unicidad": "Una operación condicional repetida conserva el registro original.",
    "caducidad": "Una clave temporal deja de estar disponible al vencer.",
    "reinicio_aof": "El registro de operaciones de Redis recupera ambos valores sin revivir la clave vencida.",
    "acl_reinicio": "Al reiniciar se repiten las denegaciones de escritura y lectura cruzada.",
    "copia_fisica": "Se completa una copia física con el registro de escritura anticipada de PostgreSQL.",
    "manifiesto": "pg_verifybackup rechaza el archivo modificado y después acepta la copia íntegra.",
    "arranque_alterno": "Se detiene el primario sintético y se arranca desde el directorio recuperado.",
    "integridad_filas": "Las cien filas restauradas coinciden con el contenido ordenado anterior a la copia.",
    "limite_recuperado": "La transacción 101, posterior al respaldo, queda fuera del punto recuperado.",
    "rol_recuperado": "El rol restaurado lee la tabla y sigue sin poder borrar filas.",
}


def validar(path, config):
    exigir(path.stat().st_size <= 16384, "Exceso de tamaño.")
    informe = json.loads(path.read_bytes(), object_pairs_hook=unico)
    exigir(type(informe) is dict and set(informe) == {"sha256", "modo", "utc", "politica", "version", "ejercicios"}
           and type(informe["ejercicios"]) is dict, "Formato incorrecto.")
    sello = informe.pop("sha256")
    previa = informe["version"] == VERSION_INICIAL
    esperados = {"aplicacion.py","postgres.sh"} if previa else set(PRUEBAS)
    exigir(hash_obj(informe) == sello and informe["modo"] == "sintetico" and type(informe["utc"]) is int
           and 0 < informe["utc"] <= 253402300799
           and informe["politica"] == hash_obj(cargar(config))
           and (previa or informe["version"] == hash_obj({k: sha(BASE/k) for k in [*PRUEBAS, "__main__.py"]}))
           and informe["ejercicios"].keys() == esperados, "Versión, configuración o huella diferente.")
    for archivo in esperados:
        imagen, _, _, _, pruebas = PRUEBAS[archivo]
        bloque = informe["ejercicios"][archivo]
        exigir(type(bloque) is dict and set(bloque)=={"imagen","milisegundos","comprobaciones"}
               and type(bloque["comprobaciones"]) is dict, "Bloque desconocido.")
        checks = bloque["comprobaciones"]
        exigir(bloque["imagen"] == imagen and type(bloque["milisegundos"]) is int and bloque["milisegundos"] >= 0
               and set(checks) == set(pruebas.split()) and all(v is True for v in checks.values()),
               "Resultado incorrecto.")
    return informe | {"sha256": sello}


def pagina(obj):
    estilo = (BASE.parent/"defensa/informe.css").read_text("utf-8-sig")
    fecha = datetime.fromtimestamp(obj["utc"], timezone.utc).strftime("%Y-%m-%d · %H:%M UTC")
    secciones = []
    cantidad = sum(len(b["comprobaciones"]) for b in obj["ejercicios"].values())
    for archivo, nombre in TITULOS.items():
        if archivo not in obj["ejercicios"]:
            continue
        bloque = obj["ejercicios"][archivo]
        filas = [(i, CRITERIOS[k], "Verificado") for i, k in enumerate(PRUEBAS[archivo][-1].split(), 1)]
        secciones.append(f'<h2>{nombre}</h2><p>{bloque["milisegundos"]} ms de ejecución completa</p>'
                         + tabla(["N.º", "Criterio de aceptación", "Resultado"], filas)
                         + f'<p class="meta">{bloque["imagen"]}</p>')
    return f'''<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none';style-src 'unsafe-inline'">
<title>CyberCorp · Evidencia de laboratorio</title><style>{estilo}p{{overflow-wrap:anywhere}}</style></head>
<body><header><strong>CyberCorp / Laboratorios</strong><span>DATOS SINTÉTICOS</span></header>
<main><p class="meta">{fecha}</p><h1>{cantidad} comprobaciones superadas</h1>
<p>{len(secciones)} contenedores desechables sin red externa. Estos resultados solo acreditan la práctica aislada.</p>
{''.join(secciones)}<h2>Trazabilidad</h2>
<p>Versión de los scripts · {obj["version"]}</p><p>Política · {obj["politica"]}</p>
<p>SHA-256 del contenido del informe · {obj["sha256"]}</p></main></body></html>'''


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("informe", type=Path)
    p.add_argument("--config", type=Path, default=BASE.parent/"config/laboratorio.toml")
    p.add_argument("--html", type=Path)
    args = p.parse_args()
    obj = validar(args.informe, args.config)
    if args.html:
        with args.html.open("x", encoding="utf8") as f:
            f.write(pagina(obj))
    print(obj["sha256"])
