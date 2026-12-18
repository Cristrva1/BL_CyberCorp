import json
import sqlite3
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
from unittest.mock import patch

from cyber import flujo


class Recorrido(unittest.TestCase):
    def test_dos_espacios_y_evidencia(self):
        digests = set()
        for espacio in ("curso-a", "vecino"):
            resultado = flujo.ejecutar(espacio)
            evidencia = json.dumps(resultado, allow_nan=False)
            self.assertNotIn("@", evidencia)
            self.assertNotIn(str(Path.cwd()), evidencia)
            pruebas = resultado["pruebas"]
            self.assertEqual([], [p for p in pruebas if not p["ok"]])
            self.assertEqual({p["unidad"] for p in pruebas}, {
                "WEB-01", "WEB-02", "API-01", "DATA-01", "INT-01", "REC-01",
                "AI-01", "CI-01", "CLD-01", "DEP-01",
            })
            detalle = resultado["detalle"]
            digests.add(detalle["configuracion"]["sha256_artefacto_ficticio"])
            self.assertEqual(detalle["correlacion"], espacio + ":lead-1")
            for evento in detalle["auditoria"]:
                self.assertTrue(evento["correlacion"].startswith(espacio + ":"))
            self.assertEqual(detalle["crm"], {
                "destino": espacio, "estado": "confirmado", "envios": 1, "recibos": 1,
            })
            copia = detalle["recuperacion"]
            self.assertEqual(copia["leads_verificados"], 1)
            self.assertGreater(copia["duracion_s"], 0)
            self.assertGreater(copia["antiguedad_s"], 0)
        self.assertEqual(len(digests), 2)

    def test_fallo_antes_de_crear_destino(self):
        with patch.object(flujo, "TemporaryDirectory") as temporal:
            for espacio in ("", None, False, "a/b", "ñ", "a" * 33, "a\n"):
                with self.assertRaises(ValueError):
                    flujo.ejecutar(espacio)
            temporal.assert_not_called()

    def test_incumplimiento_de_objetivos_visible(self):
        with patch.object(flujo, "RTO_S", 0), patch.object(flujo, "RPO_S", 0):
            fallos = [p["unidad"] for p in flujo.ejecutar("sala")["pruebas"] if not p["ok"]]
        self.assertEqual(fallos, ["REC-01", "REC-01"])


class Fronteras(unittest.TestCase):
    def setUp(self):
        carpeta = self.enterContext(TemporaryDirectory())
        self.ruta = Path(carpeta) / "practica.sqlite"
        self.db = self.enterContext(closing(sqlite3.connect(self.ruta)))
        self.portal = flujo.Portal(self.db, "a")
        self.portal.inicializar()
        self.datos = {"correo": flujo.CORREO, "consiente": True}
        self.crm = flujo.CRM("a")

    def test_contrato_estricto(self):
        for cambio in ({"consiente": 1}, {"correo": None}, {"correo": "a" * 33 + "@example.invalid"},
                       {"espacio": "b"}, {"correo": "sin-dominio"}):
            self.assertEqual(self.portal.alta("id", self.datos | cambio), "inválido")
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM leads").fetchone(), (0,))

    def test_restauracion_sin_sobrescritura_y_con_aislamiento(self):
        self.portal.alta("id", self.datos)
        copia = self.ruta.with_name("respaldo.sqlite")
        with closing(sqlite3.connect(copia)) as destino:
            self.db.backup(destino)
        huella = flujo._sha(copia.read_bytes())
        with self.assertRaises(FileExistsError):
            flujo._restaurar(copia, huella, self.ruta, "a")
        salida = self.ruta.with_name("otra.sqlite")
        self.assertEqual(flujo._restaurar(copia, huella, salida, "b"), "lead inconsistente")
        self.assertEqual(flujo._sha(copia.read_bytes()), huella)
        self.assertEqual(self.portal._fila("id")[0], flujo.CORREO)

    def test_misma_clave_en_dos_tenants(self):
        otro = flujo.Portal(self.db, "b")
        otro.alta("id", self.datos | {"correo": "b@example.invalid"})
        self.portal.alta("id", self.datos)
        yo = self.portal.emitir("a", "operador")
        self.assertEqual(self.portal.panel(yo, "id")["correo"], flujo.CORREO)
        self.assertIsNone(otro.panel(yo, "id"))
        self.assertEqual(otro.entregar("id", self.crm), "pendiente")
        self.assertEqual(self.crm.envios, 0)
        self.assertEqual(self.portal.entregar("id", self.crm), "confirmado")
        self.portal.ahora = flujo.RETENCION_S
        self.assertEqual(self.portal.depurar(), 1)
        self.assertEqual(self.portal.alta("id", self.datos), "conflicto")
        self.assertEqual(self.portal.entregar("id", self.crm), "depurado")
        self.assertEqual(otro._fila("id"), ("b@example.invalid", "pendiente"))

    def test_recibo_incompatible_y_reinicio(self):
        self.portal.alta("id", self.datos)
        self.crm.recibir("a", "id", "otro@example.invalid")
        self.assertEqual(self.portal.entregar("id", self.crm), "incierto")
        with closing(sqlite3.connect(self.ruta)) as db:
            nuevo = flujo.Portal(db, "a")
            self.assertEqual(nuevo.conciliar("id", self.crm), "incierto")
            self.crm.recibos.clear()
            self.assertEqual(nuevo.conciliar("id", self.crm), "incierto")
            nuevo.ahora = flujo.RETENCION_S
            self.assertEqual(nuevo.depurar(), 0)
            self.assertEqual(nuevo.entregar("id", self.crm), "incierto")
            self.assertEqual(len(self.crm.recibos), 0)

    def test_concurrencia(self):
        barrera = Barrier(2, timeout=5)

        def operar(_):
            with closing(sqlite3.connect(self.ruta)) as db:
                portal = flujo.Portal(db, "a")
                barrera.wait()
                alta = portal.alta("id", self.datos)
                barrera.wait()
                portal.entregar("id", self.crm)
                return alta

        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertCountEqual(pool.map(operar, range(2)), ["creado", "duplicado"])
        self.assertEqual(self.crm.envios, 1)
        self.assertEqual(self.portal._fila("id")[1], "confirmado")

    def test_entrada_tool_y_auditoria(self):
        token = self.portal.emitir("a", "analista")
        solicitud = {"tool": "contar", "espacio": "a", "limite": 1}
        for valor in (True, 1.0, -1, "1"):
            self.assertIsNone(self.portal.herramienta(token, solicitud | {"limite": valor}))
        self.assertEqual(self.portal.herramienta(token, solicitud), {"total": 0})
        filas = self.db.execute("SELECT resultado FROM auditoria WHERE accion='tool'").fetchall()
        self.assertEqual(filas, [("denegado",)] * 4 + [("permitido",)])
        self.assertNotIn(token, " ".join(self.db.iterdump()))
