import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from cyber.base import serial
from defensa import motor
from defensa.informes import conforme, exportar, verificar
from defensa.politica import DEFAULT, REGLAS, cargar, recibir, simular


class Defensa(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.cfg = replace(cargar(), ruta=self.tmp)
        self.t = 1800000000
        self.enterContext(patch.object(motor, "reloj", side_effect=lambda: self.t))
        self.clave = secrets.token_bytes(32)
        self.externo = replace(self.cfg, sede="externa", modo="evidencia", activos={"equipo": "iam"},
                               clave=self.clave, hasta=self.t + 86400)
        (self.tmp / "entradas").mkdir()
        self.archivo = self.tmp / "entradas/equipo.json"

    def crear(self, **metricas):
        obj = simular(self.externo, "equipo", self.t, "normal")
        obj["metricas"].update(metricas)
        return obj

    def firmar(self, obj):
        firma = hmac.new(self.clave, serial(obj).encode(), hashlib.sha256).hexdigest()
        self.archivo.write_bytes(serial(dict(obj, firma=firma)).encode())

    def ciclo(self):
        return motor.ejecutar(self.externo)["datos"]

    def test_alias_de_raiz_y_control_de_archivo(self):
        (self.tmp / "alias").mkdir()
        cfg = replace(self.externo, ruta=self.tmp / "alias" / "..")
        self.firmar(self.crear())
        self.assertEqual(cfg.ruta, self.tmp.resolve())
        self.assertEqual(recibir(cfg, "equipo", self.t), self.crear())
        with patch.object(Path, "resolve", return_value=self.tmp / "otro.json"):
            with self.assertRaises(ValueError):
                recibir(cfg, "equipo", self.t)

    def test_politica_y_configuracion(self):
        texto = DEFAULT.read_text("utf-8").replace('"simulacion"', '"evidencia"').replace(
            '../.local/defensa', 'datos')
        p = self.tmp / "privada.toml"
        p.write_text(texto, "utf-8")
        with self.assertRaises(ValueError):
            cargar(p)
        texto += '\nclave_env="CYBERCORP_PRUEBA"\nhasta_utc="2030-01-01T00:00:00Z"\n'
        p.write_text(texto, "utf-8")
        with patch.dict(os.environ, CYBERCORP_PRUEBA=self.clave.hex()):
            self.assertEqual(self.clave, cargar(p).clave)
            self.assertNotIn(self.clave.hex(), repr(cargar(p)))
            for k, v in [('8770', 'true'), ('"web"', '"otro"'), ('65536', '0'),
                         ('"evidencia"', '"produccion"'), ('3600', '61')]:
                p.write_text(texto.replace(k, v), "utf-8")
                with self.assertRaises(ValueError):
                    cargar(p)

    def test_firma_tenant_esquema_y_tamano(self):
        base = self.crear()
        for obj in [base | {"sede": "otra"}, base | {"perfil": "datos"}, base | {"activo": "otro"},
                    base | {"utc": self.t + 1}, base | {"utc": self.t - 3601},
                    self.crear(privilegiadas_sin_mfa=True), self.crear(otro=0),
                    self.crear(bajas_pendientes=-1), self.crear(bajas_pendientes="reservado")]:
            self.firmar(obj)
            r = self.ciclo()
            self.assertEqual(r["resumen"]["sin_datos"], 3)
            self.assertNotIn("reservado", serial(r))
        for raw in [b'{"sede":"a","sede":"b"}', b'{', b'x'*65537, b'[]']:
            self.archivo.write_bytes(raw)
            self.assertFalse(self.ciclo()["fuentes"]["equipo"]["valida"])
        self.firmar(base)
        self.archivo.write_bytes(self.archivo.read_bytes().replace(b'"bajas_pendientes":0', b'"bajas_pendientes":1'))
        self.assertFalse(self.ciclo()["fuentes"]["equipo"]["valida"])

    def test_caso_retest_firma_y_recidiva(self):
        clave = "equipo/IAM-02"
        self.firmar(self.crear(altas_sin_aprobacion=1))
        self.assertEqual(len(self.ciclo()["casos"]), 1)
        self.assertEqual(self.ciclo()["cambios"], [])
        with self.assertRaises(ValueError):
            motor.revisar(self.externo, clave, "qa", "acta-01")
        self.t += 1
        self.firmar(self.crear())
        self.assertEqual(self.ciclo()["casos"][clave]["estado"], "para_revision")
        self.t += 1
        self.firmar(self.crear())
        with self.assertRaises(ValueError):
            motor.revisar(self.externo, clave, "qa", "acta-01")
        self.ciclo()
        motor.revisar(self.externo, clave, "qa", "acta-02")
        self.assertTrue(conforme(motor.informe(self.externo)))
        self.t += 1
        self.firmar(self.crear(altas_sin_aprobacion=2))
        self.assertEqual(self.ciclo()["casos"][clave]["estado"], "abierto")

    def test_fuente_anterior_conflicto_y_expiracion(self):
        self.firmar(self.crear())
        self.assertFalse(self.ciclo()["casos"])
        self.firmar(self.crear(bajas_pendientes=1))
        self.assertFalse(self.ciclo()["fuentes"]["equipo"]["valida"])
        self.firmar(self.crear() | {"utc": self.t - 1})
        self.assertFalse(self.ciclo()["fuentes"]["equipo"]["valida"])
        self.t += 1
        self.firmar(self.crear())
        self.ciclo()
        self.t += 3601
        self.assertEqual(motor.informe(self.externo)["no_vigentes"], ["equipo"])
        self.assertEqual(self.ciclo()["resumen"]["sin_datos"], 3)

    def test_sin_datos_no_recupera(self):
        self.firmar(self.crear(altas_sin_aprobacion=1))
        self.ciclo()
        self.t += 1
        self.firmar(self.crear(altas_sin_aprobacion=None))
        r = self.ciclo()
        self.assertEqual(r["resumen"]["sin_datos"], 1)
        self.assertEqual(r["casos"]["equipo/IAM-02"]["causa"], "desviacion")
        self.assertEqual(r["casos"]["equipo/IAM-02"]["estado"], "abierto")

    def test_pausa_ventana_y_modos(self):
        motor.control(self.externo, "pausa", "blue", "inc-01")
        with self.assertRaises(ValueError):
            self.ciclo()
        motor.control(self.externo, "reanudar", "white", "acta-01")
        with self.assertRaises(ValueError):
            motor.ejecutar(self.externo, "normal")
        with self.assertRaises(ValueError):
            motor.ejecutar(self.cfg)
        self.t += 86400
        with self.assertRaises(ValueError):
            self.ciclo()
        self.assertEqual(motor.inicio(self.externo)["registros"], 2)

    def test_concurrencia_turno_y_reinicio(self):
        self.firmar(self.crear())
        motor.inicio(self.externo)
        with ThreadPoolExecutor(max_workers=4) as pool:
            resultados = list(pool.map(lambda _: motor.ejecutar(self.externo, programado=True), range(4)))
        self.assertEqual(sum(r is not None for r in resultados), 1)
        self.assertEqual(motor.inicio(self.externo)["registros"], 1)
        self.assertIsNone(motor.ejecutar(self.externo, programado=True))
        self.t += self.externo.limites["intervalo_segundos"]
        self.assertIsNotNone(motor.ejecutar(self.externo, programado=True))

    def test_informe_y_cadena(self):
        self.firmar(self.crear())
        self.ciclo()
        info = motor.informe(self.externo)
        self.assertTrue(conforme(info))
        d = self.tmp / "reporte"
        exportar(info, d)
        p = d / "informe.json"
        self.assertEqual(verificar(p), info["sha256"])
        with self.assertRaises(FileExistsError):
            exportar(info, d)
        obj = json.loads(p.read_bytes())
        obj["sede"] = "otra"
        p.write_text(serial(obj), "utf-8")
        with self.assertRaises(ValueError):
            verificar(p)
        with closing(sqlite3.connect(self.externo.base)) as db, db:
            db.execute("UPDATE diario SET cuerpo=replace(cuerpo,'externa','otra')")
        with self.assertRaises(ValueError):
            motor.inicio(self.externo)

    def test_integracion_laboratorios(self):
        datos = motor.ejecutar(self.cfg, "incidente")["datos"]
        self.assertEqual(datos["resumen"], {"cumple": 10, "desviacion": 6, "sin_datos": 0})
        self.assertEqual(set(self.cfg.activos.values()), set(REGLAS))
        self.assertEqual(sum(f["correctas"] for f in datos["laboratorio"]["pruebas"]), 72)
        self.assertFalse(conforme(motor.informe(self.cfg)))
        self.assertEqual(datos["laboratorio"]["detecciones"], {"registro": 3, "alerta": 1, "revision_manual": 2})
