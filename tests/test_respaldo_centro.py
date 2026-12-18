from contextlib import closing
from dataclasses import replace
from pathlib import Path
import os
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from cyber.base import sha
from centro.config import Config
from centro.motor import diario, ejecutar, historial
from centro.respaldo import respaldar, restaurar


class RespaldoCentro(unittest.TestCase):
    def setUp(self):
        carpeta = TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        raiz = Path(carpeta.name)
        self.a = Config("practica", raiz / "uno", "simulacion", 49, 1000, 262144,
                        5, 11434, "ejemplo", 2)
        self.b = replace(self.a, datos=raiz / "dos")
        self.archivo = raiz / "copia.sqlite3"
        self.corte = ejecutar(self.a, "primero", "normal")
        self.pausa = ejecutar(self.a, "alto", "pausar", operador="uno", referencia="acta")

    def test_instantanea_aislada_con_escritura_sin_confirmar(self):
        with closing(sqlite3.connect(self.a.base)) as otra:
            otra.execute("DELETE FROM registro")
            huella = respaldar(self.a, self.archivo)
            otra.rollback()
        self.assertEqual(sha(self.archivo), huella)
        self.assertEqual(restaurar(self.b, self.archivo, huella), huella)
        self.assertEqual(sha(self.b.base), huella)
        with diario(self.b) as db:
            self.assertEqual(list(historial(db, self.b)), [self.corte, self.pausa])
        with self.assertRaisesRegex(ValueError, "suspendido"):
            ejecutar(self.b, "otro", "normal")
        ejecutar(self.b, "sigue", "reanudar", operador="dos", referencia="acta")
        self.assertEqual(sha(self.archivo), huella)
        with diario(self.a) as db:
            self.assertEqual(list(historial(db, self.a)), [self.corte, self.pausa])

    def test_rechaza_sede_modo_huella_y_destino_ocupado(self):
        h = respaldar(self.a, self.archivo)
        for config, huella in ((replace(self.b, sede="otra"), h),
                               (replace(self.b, modo="agregados"), h),
                               (self.b, "0" * 64), (self.b, "")):
            with self.assertRaises(ValueError):
                restaurar(config, self.archivo, huella)
            self.assertFalse(config.base.exists())
        with self.assertRaises(FileExistsError):
            respaldar(self.a, self.archivo)
        self.b.destino.mkdir(parents=True)
        (self.b.destino / "centro.sqlite3-wal").touch()
        for config in (self.a, self.b):
            with self.assertRaises(FileExistsError):
                restaurar(config, self.archivo, h)
        self.assertEqual(sha(self.archivo), h)

    def test_alteracion_aun_con_huella_recalculada(self):
        for i, cambio in enumerate(("PRAGMA user_version=2", "CREATE TABLE extra(n)",
                                    "UPDATE registro SET huella='cambio' WHERE n=1")):
            archivo = self.archivo.with_suffix(f".{i}")
            h = respaldar(self.a, archivo)
            with closing(sqlite3.connect(archivo)) as db, db:
                db.execute(cambio)
            with self.assertRaisesRegex(ValueError, "huella"):
                restaurar(self.b, archivo, h)
            with self.assertRaisesRegex(ValueError, "Versión|Bitácora"):
                restaurar(self.b, archivo, sha(archivo))
            self.assertFalse(self.b.base.exists())

    def test_origen_invalido_sin_publicacion(self):
        with self.assertRaises(ValueError):
            respaldar(self.b, self.archivo)
        self.assertFalse(self.b.base.exists())
        with diario(self.a) as db:
            db.execute("UPDATE registro SET cuerpo='{}'")
        with self.assertRaisesRegex(ValueError, "Bitácora"):
            respaldar(self.a, self.archivo)
        self.assertFalse(self.archivo.exists())

    def test_interrupcion_y_carrera_al_publicar(self):
        with patch("centro.respaldo.os.link", side_effect=OSError):
            with self.assertRaises(OSError):
                respaldar(self.a, self.archivo)
        self.assertFalse(self.archivo.exists())
        h = respaldar(self.a, self.archivo)
        with patch("centro.respaldo.os.link", side_effect=OSError):
            with self.assertRaises(OSError):
                restaurar(self.b, self.archivo, h)
        self.assertFalse(self.b.base.exists())

        enlace = os.link

        def competidor(ruta, destino):
            destino.write_bytes(b"otro")
            enlace(ruta, destino)

        with patch("centro.respaldo.os.link", side_effect=competidor):
            with self.assertRaises(FileExistsError):
                restaurar(self.b, self.archivo, h)
        self.assertEqual(self.b.base.read_bytes(), b"otro")
        self.assertEqual(sha(self.archivo), h)

    def test_rechazo_de_ruta_remota(self):
        with self.assertRaises(ValueError):
            respaldar(self.a, Path("//ejemplo.invalid/carpeta/copia"))
