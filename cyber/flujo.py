"""Práctica de leads sin red. Ninguna entrada selecciona archivos o servicios."""

import hashlib
import json
import re
import secrets
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter


# Política de la práctica. El reloj de sesiones y retención se expresa en segundos.
SESION_S = 900
RETENCION_S = 30 * 86400
RTO_S = 30
RPO_S = 60
VIGENCIA_MIN_DIAS = 15
LIMITE_TOOL = 1
LEAD = "lead-1"
CORREO = "contacto@example.invalid"
CAMPOS = frozenset({"correo", "consiente"})
IDENTIFICADOR = re.compile(r"[a-zA-Z0-9_-]{1,32}")
CORREO_FICTICIO = re.compile(r"[a-z0-9_-]{1,32}@example\.invalid")


def _sha(datos: bytes) -> str:
    return hashlib.sha256(datos).hexdigest()


def _prueba(pruebas, unidad, nombre, esperado, observado):
    pruebas.append({
        "unidad": unidad, "nombre": nombre,
        "esperado": str(esperado), "observado": str(observado),
        "ok": type(esperado) is type(observado) and esperado == observado,
    })


class CRM:
    """Receptor de práctica con recibo vinculado a espacio, clave y contenido."""

    def __init__(self, espacio):
        self.espacio = espacio
        self.disponible = True
        self.perder_acuse = False
        self.recibos = {}
        self.envios = 0

    def recibir(self, espacio, clave, correo):
        if espacio != self.espacio:
            raise PermissionError
        if not self.disponible:
            raise ConnectionRefusedError
        self.envios += 1
        recibo = self.recibos.setdefault(clave, _sha(correo.encode()))
        if self.perder_acuse:
            raise TimeoutError
        return recibo

    def consultar(self, espacio, clave):
        if espacio != self.espacio:
            raise PermissionError
        if not self.disponible:
            raise TimeoutError
        return self.recibos.get(clave)


class Portal:
    """API local. El servidor conserva la identidad, la vigencia y el rol."""

    def __init__(self, db, espacio):
        self.db = db
        self.espacio = espacio
        self.sesiones = {}
        self.ahora = 0

    def inicializar(self):
        self.db.executescript("""
            CREATE TABLE leads (
                espacio TEXT, clave TEXT, correo TEXT, alta INTEGER, estado TEXT,
                PRIMARY KEY(espacio, clave)
            );
            CREATE TABLE auditoria (
                correlacion TEXT, rol TEXT, accion TEXT, resultado TEXT
            );
        """)

    def emitir(self, espacio, rol):
        """Simula al emisor de identidad de confianza, fuera de la API de usuario."""
        token = secrets.token_hex(16)
        self.sesiones[token] = (espacio, rol, self.ahora + SESION_S)
        return token

    def _rol(self, token):
        espacio, rol, fin = self.sesiones.get(token, (None, None, 0))
        if self.ahora >= fin or espacio != self.espacio:
            return "sin_acceso"
        return rol

    def _evento(self, clave, rol, accion, resultado):
        self.db.execute("INSERT INTO auditoria VALUES (?, ?, ?, ?)",
                        (f"{self.espacio}:{clave}", rol, accion, resultado))
        return resultado

    def _fila(self, clave):
        return self.db.execute(
            "SELECT correo, estado FROM leads WHERE espacio=? AND clave=?",
            (self.espacio, clave),
        ).fetchone()

    def alta(self, clave, datos):
        if (not isinstance(clave, str) or not IDENTIFICADOR.fullmatch(clave)
                or not isinstance(datos, dict) or datos.keys() != CAMPOS
                or datos["consiente"] is not True
                or not isinstance(datos["correo"], str)
                or not CORREO_FICTICIO.fullmatch(datos["correo"])):
            return "inválido"
        with self.db:
            cambio = self.db.execute(
                "INSERT INTO leads VALUES (?, ?, ?, ?, 'pendiente') "
                "ON CONFLICT(espacio, clave) DO NOTHING",
                (self.espacio, clave, datos["correo"], self.ahora),
            )
            resultado = "creado"
            if not cambio.rowcount:
                resultado = "duplicado" if self._fila(clave)[0] == datos["correo"] else "conflicto"
            return self._evento(clave, "visitante", "alta", resultado)

    def panel(self, token, clave):
        rol = self._rol(token)
        with self.db:
            if rol in ("operador", "dueño"):
                fila = self._fila(clave)
                if fila and fila[0]:
                    self._evento(clave, rol, "panel", "permitido")
                    return {"correo": fila[0], "estado": fila[1]}
            self._evento(clave if clave == LEAD else "otro", rol, "panel", "denegado")
            return None

    def herramienta(self, token, solicitud):
        """Único contrato permitido al asistente. Solo devuelve un agregado."""
        rol = self._rol(token)
        with self.db:
            if (rol == "analista" and isinstance(solicitud, dict)
                    and solicitud.keys() == {"tool", "espacio", "limite"}
                    and solicitud["tool"] == "contar"
                    and solicitud["espacio"] == self.espacio
                    and type(solicitud["limite"]) is int
                    and solicitud["limite"] == LIMITE_TOOL):
                total = self.db.execute(
                    "SELECT COUNT(*) FROM leads WHERE espacio=? AND correo IS NOT NULL",
                    (self.espacio,),
                ).fetchone()[0]
                self._evento("agregado", rol, "tool", "permitido")
                return {"total": total}
            self._evento("agregado", rol, "tool", "denegado")
            return None

    def entregar(self, clave, crm):
        """Trabajador interno. Reserva durable antes de contactar al receptor."""
        with self.db:
            reserva = self.db.execute(
                "UPDATE leads SET estado='incierto' WHERE espacio=? AND clave=? "
                "AND estado='pendiente'", (self.espacio, clave),
            )
            fila = self._fila(clave)
            if not reserva.rowcount:
                return fila[1] if fila else "ausente"
            self._evento(clave, "servicio", "crm", "reservado")
        correo = fila[0]
        try:
            recibo = crm.recibir(self.espacio, clave, correo)
        except (ConnectionRefusedError, PermissionError):
            # El doble garantiza que estos errores ocurren antes de aceptar.
            return self._resolver(clave, "pendiente")
        except TimeoutError:
            return self._resolver(clave, "incierto")
        return self._resolver(clave, "confirmado" if recibo == _sha(correo.encode()) else "incierto")

    def conciliar(self, clave, crm):
        fila = self._fila(clave)
        if not fila or fila[1] != "incierto":
            return fila[1] if fila else "ausente"
        try:
            recibo = crm.consultar(self.espacio, clave)
        except (TimeoutError, PermissionError):
            recibo = None
        estado = "confirmado" if recibo == _sha(fila[0].encode()) else "incierto"
        return self._resolver(clave, estado)

    def _resolver(self, clave, estado):
        with self.db:
            self.db.execute(
                "UPDATE leads SET estado=? WHERE espacio=? AND clave=? AND estado='incierto'",
                (estado, self.espacio, clave),
            )
            return self._evento(clave, "servicio", "crm", self._fila(clave)[1])

    def depurar(self):
        # Se mantiene la clave para impedir que un evento antiguo se entregue dos veces.
        with self.db:
            return self.db.execute(
                "UPDATE leads SET correo=NULL, estado='depurado' WHERE espacio=? "
                "AND alta<=? AND estado='confirmado'", (self.espacio, self.ahora - RETENCION_S),
            ).rowcount


def _restaurar(copia, huella, destino, espacio):
    if _sha(copia.read_bytes()) != huella:
        return "copia alterada"
    destino.touch(exist_ok=False)
    with (closing(sqlite3.connect(copia.as_uri() + "?mode=ro", uri=True)) as fuente,
          closing(sqlite3.connect(destino)) as db):
        fuente.backup(db)
        if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
            return "integridad fallida"
        portal = Portal(db, espacio)
        token = portal.emitir(espacio, "dueño")
        vista = portal.panel(token, LEAD)
        if vista != {"correo": CORREO, "estado": "confirmado"}:
            return "lead inconsistente"
        return "íntegra y legible"


def _continuidad(portal, carpeta, pruebas):
    copia = carpeta / "copia.sqlite"
    destino = carpeta / "recuperada.sqlite"
    corte = datetime.now(timezone.utc).isoformat()
    inicio_copia = perf_counter()
    with closing(sqlite3.connect(copia)) as db:
        portal.db.backup(db)
    huella = _sha(copia.read_bytes())
    alterada = carpeta / "alterada.sqlite"
    alterada.write_bytes(copia.read_bytes()[:-1])
    fallo = _restaurar(alterada, huella, destino, portal.espacio)
    _prueba(pruebas, "REC-01", "Rechazo antes de abrir el destino",
            ("copia alterada", False), (fallo, destino.exists()))
    inicio = perf_counter()
    resultado = _restaurar(copia, huella, destino, portal.espacio)
    duracion = perf_counter() - inicio
    antiguedad = inicio - inicio_copia
    _prueba(pruebas, "REC-01", "Integridad SQLite y panel del dueño", "íntegra y legible", resultado)
    _prueba(pruebas, "REC-01", "Duración hasta lectura dentro del RTO", True, duracion <= RTO_S)
    _prueba(pruebas, "REC-01", "Antigüedad del punto dentro del RPO", True, antiguedad <= RPO_S)
    return {
        "corte_utc": corte, "sha256": huella, "resultado": resultado,
        "duracion_s": duracion, "rto_objetivo_s": RTO_S,
        "antiguedad_s": antiguedad, "rpo_objetivo_s": RPO_S,
        "leads_esperados": 1, "leads_verificados": int(resultado == "íntegra y legible"),
    }


def _configuracion(espacio, pruebas):
    # Manifiestos en memoria de una versión ficticia, ajena a la máquina anfitriona.
    dominio = f"portal-{_sha(espacio.encode())[:12]}.invalid"
    origen = f"aplicacion/{espacio}"
    borde = {"dns": origen, "certificado": dominio, "dias": 45, "tls": True}
    for nombre, cambio in (
        ("Inventario y certificado", {}), ("Destino ajeno", {"dns": "otro"}),
        ("Certificado ajeno", {"certificado": "otro.invalid"}),
        ("Renovación pendiente", {"dias": 2}), ("Sin TLS", {"tls": False}),
    ):
        actual = borde | cambio
        valido = (actual["dns"] == origen and actual["certificado"] == dominio
                  and actual["dias"] >= VIGENCIA_MIN_DIAS and actual["tls"] is True)
        _prueba(pruebas, "WEB-01", nombre, not cambio, valido)

    iac = {"identidad": origen, "red": "privada", "cifrado": True, "rol": "lector"}
    for nombre, cambio in (
        ("Exportación coincide con IaC", {}), ("Otro entorno", {"identidad": "otro"}),
        ("Red divergente", {"red": "pública"}), ("Cifrado omitido", {"cifrado": False}),
        ("Rol excesivo", {"rol": "admin"}),
    ):
        exportacion = iac | cambio
        cumple = (exportacion == iac and exportacion["red"] == "privada"
                  and exportacion["rol"] == "lector" and exportacion["cifrado"] is True
                  and exportacion["identidad"] == origen)
        _prueba(pruebas, "CLD-01", nombre, not cambio, cumple)

    lock = {"componente-ficticio": "2.0"}
    revision = "portal-practica-v2"
    artefacto = json.dumps([revision, espacio, lock], sort_keys=True).encode()
    digest = _sha(artefacto)
    anterior = _sha(json.dumps(["portal-practica-v1", espacio, lock]).encode())
    registro = {"revision": revision, "digest": digest, "autor": "autor",
                "revisor": "qa", "identidad": f"ci/{espacio}", "reversion": anterior}
    for nombre, cambio in (
        ("Procedencia y reversión", {}), ("Autorrevisión", {"revisor": "autor"}),
        ("Artefacto equivocado", {"digest": anterior}), ("Sin retorno", {"reversion": ""}),
        ("Identidad no autorizada", {"identidad": "otra"}),
    ):
        ci = registro | cambio
        valido = (ci["revision"] == revision and ci["digest"] == _sha(artefacto)
                  and ci["revisor"] == "qa" and ci["revisor"] != ci["autor"]
                  and ci["identidad"] == f"ci/{espacio}" and ci["reversion"] == anterior)
        _prueba(pruebas, "CI-01", nombre, not cambio, valido)

    avisos = {"componente-ficticio": "1.0"}
    for nombre, componentes, huella, lista, esperado in (
        ("SBOM coincide con lock", lock.copy(), digest, avisos, "sin coincidencia"),
        ("Inventario incompleto", {}, digest, avisos, "inconsistente"),
        ("SBOM de otra versión", lock.copy(), anterior, avisos, "inconsistente"),
        ("Aviso aplicable", lock.copy(), digest, {"componente-ficticio": "2.0"}, "aviso"),
    ):
        if componentes != lock or huella != digest:
            estado = "inconsistente"
        else:
            coincide = any(componentes.get(k) == v for k, v in lista.items())
            estado = "aviso" if coincide else "sin coincidencia"
        _prueba(pruebas, "DEP-01", nombre, esperado, estado)
    return {"dominio": dominio, "origen": origen, "revision": revision,
            "sha256_artefacto_ficticio": digest, "reversion": anterior, "lock": lock,
            "avisos": avisos, "iac": iac}


def _accesos(portal, pruebas):
    espacio = portal.espacio
    otro = "vecino" if espacio != "vecino" else "distinto"
    operador = portal.emitir(espacio, "operador")
    lector = portal.emitir(espacio, "analista")
    ajeno = portal.emitir(otro, "operador")
    vista = portal.panel(operador, LEAD)
    _prueba(pruebas, "WEB-02", "Panel mínimo del operador", True,
            vista == {"correo": CORREO, "estado": "pendiente"})
    for nombre, token in (("Sin sesión", ""), ("Otro rol", lector), ("Otro tenant", ajeno)):
        _prueba(pruebas, "API-01", nombre, False, portal.panel(token, LEAD) is not None)
    solicitud = {"tool": "contar", "espacio": espacio, "limite": 1}
    for nombre, token, cambio in (
        ("Agregado permitido", lector, {}), ("Escritura", lector, {"tool": "editar"}),
        ("Otro espacio", lector, {"espacio": otro}), ("Exceso", lector, {"limite": 2}),
        ("Campo libre", lector, {"texto": "dato ficticio"}), ("Otro rol", operador, {}),
    ):
        observado = portal.herramienta(token, solicitud | cambio)
        esperado = {"total": 1} if not cambio and token == lector else None
        _prueba(pruebas, "AI-01", nombre, esperado, observado)
    portal.sesiones.pop(operador)
    _prueba(pruebas, "WEB-02", "Revocación efectiva", False, portal.panel(operador, LEAD) is not None)
    temporal = portal.emitir(espacio, "operador")
    portal.ahora = SESION_S
    _prueba(pruebas, "WEB-02", "Fin de sesión excluido", False, portal.panel(temporal, LEAD) is not None)
    _prueba(pruebas, "AI-01", "Sesión expirada", None, portal.herramienta(lector, solicitud))


def _integracion(portal, pruebas):
    crm = CRM(portal.espacio)
    crm.disponible = False
    _prueba(pruebas, "INT-01", "Indisponible antes de aceptar", "pendiente", portal.entregar(LEAD, crm))
    crm.disponible = True
    crm.perder_acuse = True
    _prueba(pruebas, "INT-01", "Acuse perdido", "incierto", portal.entregar(LEAD, crm))
    _prueba(pruebas, "INT-01", "Reenvío bloqueado", "incierto", portal.entregar(LEAD, crm))
    crm.disponible = False
    _prueba(pruebas, "INT-01", "Consulta fallida", "incierto", portal.conciliar(LEAD, crm))
    crm.disponible = True
    _prueba(pruebas, "INT-01", "Recibo conciliado", "confirmado", portal.conciliar(LEAD, crm))
    final = portal.entregar(LEAD, crm)
    _prueba(pruebas, "INT-01", "Un solo envío y recibo", ("confirmado", 1, 1),
            (final, crm.envios, len(crm.recibos)))
    return {"destino": crm.espacio, "envios": crm.envios, "recibos": len(crm.recibos), "estado": final}


def ejecutar(espacio: str) -> dict:
    """Ejecuta el recorrido y elimina todas las bases incluso tras una excepción."""
    if not isinstance(espacio, str) or not IDENTIFICADOR.fullmatch(espacio):
        raise ValueError("Espacio ficticio inválido")
    pruebas = []
    detalle = {"correlacion": f"{espacio}:{LEAD}", "configuracion": _configuracion(espacio, pruebas)}
    with TemporaryDirectory() as tmp, closing(sqlite3.connect(Path(tmp) / "portal.sqlite")) as db:
        portal = Portal(db, espacio)
        portal.inicializar()
        datos = {"correo": CORREO, "consiente": True}
        for nombre, entrada, esperado in (
            ("Incompleto", {}, "inválido"), ("Sin consentimiento", datos | {"consiente": False}, "inválido"),
            ("Campo adicional", datos | {"rol": "dueño"}, "inválido"),
            ("Alta", datos, "creado"), ("Repetición", datos, "duplicado"),
            ("Clave reutilizada", datos | {"correo": "otro@example.invalid"}, "conflicto"),
        ):
            _prueba(pruebas, "API-01", nombre, esperado, portal.alta(LEAD, entrada))
        _accesos(portal, pruebas)
        detalle["crm"] = _integracion(portal, pruebas)
        detalle["recuperacion"] = _continuidad(portal, Path(tmp), pruebas)
        portal.ahora = RETENCION_S - 1
        _prueba(pruebas, "DATA-01", "Conservar hasta el plazo", 0, portal.depurar())
        portal.ahora += 1
        _prueba(pruebas, "DATA-01", "Borrado lógico al vencimiento", 1, portal.depurar())
        _prueba(pruebas, "DATA-01", "Sin contacto en la fila", (None, "depurado"), portal._fila(LEAD))
        campos = ("correlacion", "rol", "accion", "resultado")
        auditoria = [dict(zip(campos, fila)) for fila in db.execute("SELECT * FROM auditoria ORDER BY rowid")]
        _prueba(pruebas, "DATA-01", "Auditoría sin correo", False, "@" in json.dumps(auditoria))
        estados = [fila["resultado"] for fila in auditoria
                   if fila["accion"] == "crm" and fila["correlacion"] == detalle["correlacion"]]
        _prueba(pruebas, "INT-01", "Trazabilidad de la entrega",
                ["reservado", "pendiente", "reservado", "incierto", "incierto", "confirmado"], estados)
        detalle["auditoria"] = auditoria
    return {"resumen": "Portal de leads, CRM de práctica y recuperación SQLite aislada",
            "pruebas": pruebas, "detalle": detalle}
