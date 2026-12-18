import json
import secrets
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from defensa import motor
from defensa.politica import cargar, recibir
from privado import corte, entrega


class PuentePrivado(unittest.TestCase):
    def setUp(self):
        self.d = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.t = 1800000000
        self.enterContext(patch.object(motor, "reloj", side_effect=lambda: self.t))
        self.cfg = replace(cargar(), sede="prueba", modo="evidencia", clave=secrets.token_bytes(32),
                           hasta=self.t + 86400, activos={"pc": "endpoint", "repo": "nube"}, ruta=self.d)
        self.con = dict(python=sys.executable, gh=sys.executable, docker=sys.executable, pwsh=sys.executable,
                        destino=dict(nombre="demo/privado", id=88), origen=dict(nombre="demo/lab", id=22),
                        sha="f"*40, timeout=12, grupo=1, imagen="ghcr.io/actions/actions-runner@sha256:"+"a"*64)
        self.pc = self.enterContext(patch.object(corte, "equipo", return_value={"proteccion_activa": True}))
        self.gh = self.enterContext(patch.object(corte, "dependabot", return_value={"avisos_criticos_abiertos": 0}))

    def test_dos_sedes_aisladas(self):
        for i, nombre in enumerate(("uno", "dos")):
            cfg = replace(self.cfg, sede=nombre, ruta=self.d/nombre, clave=secrets.token_bytes(32))
            con = self.con | {"destino": {"nombre": "demo/"+nombre, "id": 10+i}}
            self.pc.return_value = {"proteccion_activa": bool(i)}
            recibo = corte.recolectar(cfg, con)
            self.assertRegex(recibo, rf"^v1\|{10+i}\|[a-f0-9]{{40}}\|{self.t}\|[a-f0-9]{{64}}$")
            self.assertEqual(recibir(cfg, "pc", self.t)["metricas"]["proteccion_activa"], bool(i))
            info = json.loads((cfg.ruta/"reportes/1/informe.json").read_bytes())
            self.assertEqual(info["sede"], nombre)
            self.assertEqual(info["evaluacion"]["resumen"]["sin_datos"], 4)
            self.assertNotIn(cfg.clave.hex(), json.dumps(info))
            with self.assertRaises(ValueError):
                recibir(replace(cfg, clave=self.cfg.clave), "pc", self.t)
        self.assertEqual(self.gh.call_count, 2)

    def test_perdida_no_reutiliza_y_duplicado_no_recolecta(self):
        corte.recolectar(self.cfg, self.con)
        with self.assertRaises(ValueError):
            corte.recolectar(self.cfg, self.con)
        self.pc.assert_called_once()
        self.t += self.cfg.limites["intervalo_segundos"]
        self.pc.return_value = {"nombre": "excluido"}
        self.gh.side_effect = subprocess.TimeoutExpired("excluido", 1)
        corte.recolectar(self.cfg, self.con)
        info = motor.informe(self.cfg)
        self.assertEqual(info["evaluacion"]["resumen"]["sin_datos"], 6)
        self.assertNotIn("excluido", json.dumps(info))
        self.assertEqual(recibir(self.cfg, "pc", self.t)["metricas"], {})

    def test_pausa_vencimiento_y_solapamiento(self):
        with closing(sqlite3.connect(self.d/"colector.sqlite3")) as db:
            db.execute("BEGIN EXCLUSIVE")
            with self.assertRaises(sqlite3.OperationalError):
                corte.recolectar(self.cfg, self.con)
        motor.control(self.cfg, "pausa", "qa", "prueba")
        for cfg in (self.cfg, replace(self.cfg, hasta=self.t), replace(self.cfg, modo="simulacion")):
            with self.assertRaises(ValueError):
                corte.recolectar(cfg, self.con)
        self.pc.assert_not_called()
        self.gh.assert_not_called()

    def test_config_y_destino_no_privado(self):
        archivo = self.d/"conexion.privado.json"
        archivo.write_text(json.dumps(self.con), "utf8")
        self.assertEqual(corte.leer_conexion(self.d), self.con)
        for cambio in ({"timeout": True}, {"sha": "main"}, {"imagen": "latest"}, {"origen": self.con["destino"]}):
            archivo.write_text(json.dumps(self.con | cambio), "utf8")
            with self.assertRaises(ValueError):
                corte.leer_conexion(self.d)
        meta = dict(id=88, full_name="demo/privado", visibility="public", default_branch="main", archived=False)
        with patch.object(corte, "api", return_value=json.dumps(meta)) as mock:
            with self.assertRaises(ValueError):
                corte.comprobar_repo(self.con, "destino")
            mock.assert_called_once()

    def test_minimizacion_e_incertidumbre(self):
        texto = f"v1|88|{'f'*40}|{self.t}|{'a'*64}|{'A'*512}"
        with patch.object(entrega.time, "time", return_value=self.t), \
             patch.object(entrega, "proceso", return_value=b"npipe:////./pipe/demo"), \
             patch.object(entrega, "comprobar_repo", return_value="repos/demo/privado"), \
             patch.object(entrega, "api", side_effect=TimeoutError()) as api:
            with self.assertRaises(TimeoutError):
                entrega.enviar(self.d, self.con, texto)
            with self.assertRaises(FileExistsError):
                entrega.enviar(self.d, self.con, texto)
            api.assert_called_once()
            self.assertEqual(set(api.call_args.args[-1]["inputs"]), {"corte", "sello", "firma"})
            self.assertEqual(json.loads(next(self.d.glob("envio-*")).read_bytes())["estado"], "pendiente")

    def test_no_permitir_motor_remoto(self):
        with patch.object(entrega, "proceso", return_value=b"tcp://remoto.invalid:9876"):
            with self.assertRaises(ValueError):
                entrega.docker_local(self.con)
