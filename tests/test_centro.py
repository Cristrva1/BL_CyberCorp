from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import replace
from http.client import HTTPConnection
from io import BytesIO
from pathlib import Path
import json
import sqlite3
import tempfile
import threading
import unittest
from unittest.mock import patch

from cyber.base import ROOT
from centro import honeycomb, laboratorios
from centro.config import cargar, leer_json
from centro.informe import exportar, verificar
from centro.modelo import Local
from centro.motor import ejecutar, recuperar
from centro.sensor import Sensor


class Integracion(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.cfg = replace(cargar(), datos=self.tmp)

    def test_contratos(self):
        for txt in (b'{"k":1,"k":3}', b'[NaN]', b'x'*201):
            with self.assertRaises(ValueError):
                leer_json(BytesIO(txt), 200)
        fuente = (ROOT / "config/centro.toml").read_text("utf-8")
        ruta = self.tmp / "error.toml"
        for reemplazo in ('presupuesto = 0', 'presupuesto = true', 'invalido = 2'):
            ruta.write_text(fuente.replace('presupuesto = 1000', reemplazo), encoding="utf-8")
            with self.assertRaises(ValueError):
                cargar(ruta)
        self.assertFalse(self.cfg.base.exists())

    def test_ciclo_identidad_y_retest(self):
        inicial = ejecutar(self.cfg, "orig", "incidente")
        self.assertEqual(len(inicial["casos"]), 40)
        self.assertEqual(len(inicial["laboratorios"]), 36)
        self.assertEqual([x["evidencia"]["total"] for x in inicial["laboratorios"][:3]], [53,14,5])
        sin = ejecutar(self.cfg, "ausencia", "sin_datos")
        self.assertTrue(all(c["causa"] == "desviacion" for c in sin["casos"].values()))
        self.assertTrue(all(c["estado"] == "sin_datos" for c in sin["laboratorios"][3:]))
        with self.assertRaises(ValueError):
            ejecutar(self.cfg, "cierre", "cerrar", operador="humano", referencia="a1", consulta="CT-01")
        ok = ejecutar(self.cfg, "recuperado", "normal")
        self.assertTrue(all(c["estado"] == "cumple" for c in ok["laboratorios"]))
        self.assertTrue(all(c["estado"] == "para_revision" for c in ok["casos"].values()))
        with self.assertRaises(ValueError):
            ejecutar(self.cfg, "cierre", "cerrar", operador="identidad-autorizacion",
                     referencia="a1", consulta="CT-01")
        final = ejecutar(self.cfg, "cierre", "cerrar", operador="humano", referencia="a1", consulta="CT-01")
        self.assertEqual(final["casos"]["CT-01"]["estado"], "cerrado")
        self.assertEqual(ejecutar(self.cfg, "orig", "incidente"), inicial)
        with self.assertRaises(ValueError):
            ejecutar(self.cfg, "orig", "normal")
        otra = replace(cargar(ROOT / "config/centro-ensayo.toml"), datos=self.tmp)
        self.assertNotEqual(otra.base, self.cfg.base)
        self.assertTrue(ejecutar(otra, "orig", "incidente")["pausado"])
        with self.assertRaises(ValueError):
            ejecutar(otra, "sigue", "normal")
        ejecutar(otra, "aceptar", "reanudar", operador="white", referencia="r1")
        self.assertFalse(ejecutar(otra, "sigue", "normal")["pausado"])
        self.assertEqual(recuperar(self.cfg)["ultimo"], final)
        panel = exportar(self.cfg)
        self.assertTrue(panel.exists())
        informe = panel.with_name("informe.json")
        self.assertTrue(verificar(informe))
        informe.write_bytes(informe.read_bytes().replace(b'"sede":"aula"', b'"sede":"otro"'))
        with self.assertRaises(ValueError):
            verificar(informe)

    def test_serializacion_y_alteracion(self):
        with ThreadPoolExecutor(2) as pool:
            resultados = list(pool.map(lambda _: ejecutar(self.cfg,"uno","normal"), range(2)))
        self.assertEqual(resultados[0], resultados[1])
        self.assertEqual(len(recuperar(self.cfg)["cortes"]), 1)
        with closing(sqlite3.connect(self.cfg.base)) as db, db:
            db.execute("UPDATE registro SET huella='otra'")
        with self.assertRaises(ValueError):
            recuperar(self.cfg)

    def test_origen_exclusivo(self):
        cfg = replace(self.cfg, modo="agregados")
        datos = honeycomb.muestra("incidente")
        for args in (dict(escenario="normal"), dict(escenario="importado", eventos=datos, consulta="CT-01")):
            with self.assertRaises(ValueError):
                ejecutar(cfg, "corte", **args)
        r = ejecutar(cfg, "corte", "importado", eventos=datos)
        self.assertEqual(r["controles"] + r["laboratorios"] + r["mesas"], [])
        self.assertEqual(len(r["tareas"]), 3)
        with self.assertRaises(ValueError):
            ejecutar(cfg, "otro", "importado", eventos=list(reversed(datos)))
        self.assertFalse(self.cfg.base.exists())
        self.assertEqual(len(recuperar(cfg)["cortes"]), 1)

    def test_perfiles(self):
        for n, (_, reglas) in laboratorios.PERFILES.items():
            datos = {k:v[0] for k,v in reglas.items()}
            self.assertEqual(laboratorios.evaluar_perfil(n, datos), "cumple")
            for k, (_, falla) in reglas.items():
                self.assertEqual(laboratorios.evaluar_perfil(n, datos | {k:falla}), "desviacion")
                self.assertEqual(laboratorios.evaluar_perfil(n, datos | {k:None}), "sin_datos")

    def test_modelo_local_rechaza_respuestas_y_acota(self):
        m = Local(self.cfg)
        solicitud = dict(id="CT-01", estado="cumple", turno="autor", rol="lector")
        with patch.object(m, "consultar", side_effect=[
                dict(models=[dict(name=self.cfg.modelo, digest="a"*64)]),
                dict(done=True, model=self.cfg.modelo, response='{"id":"CT-02","decision":"registrar"}'),
                dict(done=True, model=self.cfg.modelo, response='{"id":"CT-01","decision":"registrar"}')]):
            with self.assertRaises(ValueError):
                m(solicitud)
            self.assertEqual(m(solicitud)["decision"], "registrar")
            with self.assertRaises(ValueError):
                m(solicitud)

    def test_loopback(self):
        with Sensor(0, 2) as sensor:
            self.assertEqual(sensor.server_address[0], "127.0.0.1")
            worker = threading.Thread(target=sensor.serve_forever, daemon=True)
            worker.start()
            try:
                for ruta, status in (("/portal",200),("/saas",403),("/api",200),("/otro",404)):
                    with closing(HTTPConnection("127.0.0.1", sensor.server_port, timeout=4)) as cliente:
                        cliente.request("GET", ruta)
                        respuesta = cliente.getresponse()
                        self.assertEqual(respuesta.status, status)
                        self.assertNotIn("Set-Cookie", respuesta.headers)
                        respuesta.read()
            finally:
                sensor.shutdown()
                worker.join(3)
            lote = sensor.lote("2025-01-01T12:00:00Z")
        self.assertNotIn("127.0.0.1", json.dumps(lote))
        resultado = ejecutar(replace(self.cfg, modo="loopback"), "demo", "local", eventos=lote)
        self.assertEqual(resultado["red"]["total"],3)
        self.assertEqual(resultado["red"]["estado"],"alerta")
