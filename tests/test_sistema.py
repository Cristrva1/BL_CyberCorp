from http.client import HTTPConnection
import json
import sqlite3
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import replace
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch

from cyber import practica
from cyber.__main__ import verificar
from cyber.base import DEFAULT, ROOT, cargar, copiar, hash_obj, preparar, serial
from cyber.practica import Aula, estado
from cyber.servidor import LOOPBACK, biblioteca, paquete, servidor

ACTA = dict(facilitador="White", analista="Blue", revisor="QA", objetivo="Proteger el registro")
CASO = dict(evento="E-01", severidad="SEV2", hechos="Sin respaldo", decision="escalar", recuperacion="verificada")
CLAVE = [{"E-01": "alerta", "E-02": "registro"},
         {"E-03": "registro", "E-04": "revision_manual", "E-05": "registro"},
         {"E-06": "revision_manual"}]


class Sistema(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.cfg = replace(cargar(), datos=self.tmp)
        preparar(self.cfg)
        self.aula = Aula(self.cfg)
        self.g = self.cfg.espacios[0]
        self.s = estado([])

    def accion(self, key, **data):
        self.s = self.aula.ejecutar(self.g, self.s["version"], key, data)

    def test_recorrido(self):
        self.accion("iniciar", **ACTA)
        self.accion("flujo")
        self.accion("auditoria")
        self.assertEqual(13, len(self.s["cobertura"]))
        for respuestas in CLAVE:
            self.accion("ronda")
            self.assertNotIn("purple", self.s["informes"])
            with self.assertRaises(ValueError):
                self.accion("clasificar", respuestas={})
            self.accion("clasificar", respuestas=respuestas)
        self.accion("caso", **CASO)
        self.accion("retest")
        self.accion("revision", dictamen="devolver", residual="Falta nueva lectura")
        self.accion("retest")
        self.accion("revision", dictamen="aceptar", residual="Solo práctica")
        self.assertTrue(all(r["estado"] == "demostrada" for r in self.s["cobertura"]))
        self.assertEqual(6, self.s["informes"]["purple"]["detalle"]["aciertos"])
        self.assertEqual("pendiente", self.s["informes"]["auditoria"]["detalle"]["hallazgos"][1]["estado"])
        self.assertEqual([], self.aula.eventos(self.cfg.espacios[1]))
        self.accion("archivar", motivo="Ejercicio completo")
        pack = paquete(self.aula.eventos(self.g), self.g, self.cfg.sede)
        self.assertEqual(verificar(json.loads(serial(pack))), pack["sha256"])
        pack["eventos"][1]["actor"] = "otro"
        pack["sha256"] = hash_obj({k: v for k, v in pack.items() if k != "sha256"})
        with self.assertRaises(ValueError):
            verificar(pack)
        self.accion("iniciar", **ACTA)
        self.assertEqual(2, self.s["expedientes"])
        self.assertEqual({}, self.s["informes"])
        self.assertEqual(1, len(self.s["bitacora"]))
        nuevo = paquete(self.aula.eventos(self.g), self.g, self.cfg.sede)
        self.assertEqual(len(nuevo["eventos"]), 1)
        self.assertNotIn("E-01", serial(nuevo))
        verificar(nuevo)

    def test_restricciones(self):
        for accion, d in (("flujo", {}), ("iniciar", ACTA | {"revisor": "blue"}),
                          ("iniciar", ACTA | {"objetivo": " "}), ("iniciar", ACTA | {"modo": "real"})):
            with self.assertRaises(ValueError):
                self.accion(accion, **d)
        self.accion("iniciar", **ACTA)
        self.accion("pausar", motivo="Falta la señal")
        with self.assertRaises(ValueError):
            self.accion("ronda")
        with self.assertRaises(ValueError):
            self.accion("reanudar", confirmacion="duda")
        self.accion("reanudar", confirmacion="estable")
        with patch.object(practica, "ahora", return_value=practica.ahora() + timedelta(days=2)):
            with self.assertRaises(ValueError):
                self.accion("ronda")
            self.accion("archivar", motivo="Vencida")
        self.assertEqual(4, len(self.aula.eventos(self.g)))

    def test_fallos_visibles(self):
        self.accion("iniciar", **ACTA)
        for respuestas in CLAVE:
            self.accion("ronda")
            self.accion("clasificar", respuestas={k: "registro" for k in respuestas})
        with self.assertRaises(ValueError):
            self.accion("caso", **(CASO | {"evento": "E-02"}))
        self.accion("caso", **(CASO | {"evento": "E-04", "decision": "esperar"}))
        self.assertEqual(["OBS-01", "IR-01"], [r["id"] for r in self.s["cobertura"] if r["estado"] == "parcial"])
        self.assertFalse(practica.traza_blue({"auditoria": [], "correlacion": "a"})["completa"])
        with self.assertRaises(ValueError):
            self.accion("caso", **CASO)

    def test_recuperacion(self):
        self.accion("iniciar", **ACTA)
        backup = self.tmp / "respaldo"
        self.assertEqual(1, copiar(self.cfg, self.cfg.db, backup))
        self.accion("flujo")
        with self.assertRaises(FileExistsError):
            copiar(self.cfg, backup, self.cfg.db)
        otro = replace(self.cfg, datos=self.tmp / "recuperado")
        self.assertEqual(1, copiar(otro, backup, otro.db))
        preparar(otro)
        self.assertEqual(Aula(otro).eventos(self.g), self.aula.eventos(self.g)[:1])
        with closing(sqlite3.connect(otro.db)) as db, db:
            db.execute("UPDATE eventos SET cuerpo=replace(cuerpo,'White','Otro')")
        with self.assertRaises(ValueError):
            preparar(otro)

    def test_interrupcion_y_version(self):
        self.accion("iniciar", **ACTA)
        path = self.tmp / "interrumpida"
        with patch("cyber.base.validar_db", side_effect=[None, ValueError("fallo simulado")]):
            with self.assertRaises(ValueError):
                copiar(self.cfg, self.cfg.db, path)
        self.assertFalse(path.exists())
        self.assertEqual(copiar(self.cfg, self.cfg.db, path), 1)
        with closing(sqlite3.connect(self.cfg.db)) as db, db:
            db.execute("UPDATE eventos SET version=2")
        with self.assertRaises(ValueError):
            preparar(self.cfg)

    def test_prioridad_sin_ticket(self):
        self.accion("iniciar", **ACTA)
        self.accion("flujo")
        for respuestas in CLAVE:
            self.accion("ronda")
            self.accion("clasificar", respuestas=respuestas)
        self.accion("caso", **(CASO | {"evento": "E-06"}))
        self.assertEqual("parcial", next(x["estado"] for x in self.s["cobertura"] if x["id"] == "OBS-01"))
        self.assertEqual("pendiente", self.s["cola"][0]["estado"])

    def test_concurrencia(self):
        def intentar(_):
            try:
                return self.aula.ejecutar(self.g, 0, "iniciar", ACTA)["version"]
            except ValueError:
                return "conflicto"
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertCountEqual(pool.map(intentar, range(2)), [1, "conflicto"])
        self.assertEqual(1, len(self.aula.eventos(self.g)))

    def test_config(self):
        original = DEFAULT.read_text("utf-8")
        for k, v in [('"practica"', '"produccion"'), ("8765", "false"), ("equipo-01", "../ab"),
                     ("equipo-01", "equipo-02"), ("16384", "-1"), ("sede =", "cliente =")]:
            path = self.tmp / "err.toml"
            path.write_text(original.replace(k, v), encoding="utf-8")
            with self.assertRaises(ValueError):
                cargar(path)
        self.assertEqual(59, len(biblioteca()["recursos"]))
        self.assertEqual(12, len(biblioteca()["prompts"]))

    def test_http_dos_configuraciones(self):
        ids = set()
        for path in [DEFAULT, ROOT / "config/ensayo.toml"]:
            cfg = replace(cargar(path), datos=self.tmp / path.stem, puerto=0)
            preparar(cfg)
            with servidor(cfg) as http:
                t = threading.Thread(target=http.serve_forever, kwargs={"poll_interval": 0.02})
                t.start()
                try:
                    port = http.server_port
                    grupo = cfg.espacios[0]
                    def request(path, body=None, **headers):
                        with closing(HTTPConnection(LOOPBACK, port, timeout=5)) as conn:
                            conn.request("POST" if body else "GET", "/api/" + path, body, headers)
                            resp = conn.getresponse()
                            return resp.status, json.loads(resp.read())
                    code, info = request("sesion")
                    self.assertEqual(code, 200)
                    self.assertEqual(info["sede"], cfg.sede)
                    ids.add(info["digest"])
                    self.assertEqual(403, request("sesion", Host="example.invalid")[0])
                    self.assertEqual(404, request("estado/otro")[0])
                    hdr = {"Content-Type": "application/json", "Origin": f"http://{LOOPBACK}:{port}",
                           "X-Practica": info["token"]}
                    payload = dict(accion="iniciar", datos=ACTA, espacio=grupo, version=0)
                    self.assertEqual(403, request("accion", b"{}")[0])
                    self.assertEqual(409, request("accion", b"x"*(cfg.max_bytes+1), **hdr)[0])
                    self.assertEqual(200, request("accion", serial(payload).encode(), **hdr)[0])
                    self.assertEqual(409, request("accion", serial(payload).encode(), **hdr)[0])
                    payload.update(accion="flujo", datos={}, version=1)
                    self.assertEqual(200, request("accion", serial(payload).encode(), **hdr)[0])
                    _, pack = request("exportar/" + grupo)
                    verificar(pack)
                    self.assertEqual(pack["eventos"], Aula(cfg).eventos(grupo))
                    self.assertEqual(pack["informe"]["informes"]["flujo"]["detalle"]["crm"]["destino"], grupo)
                finally:
                    http.shutdown()
                    t.join()
        self.assertEqual(len(ids), 1)
