import json
import secrets
import sqlite3
import tempfile
import unittest
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from unittest.mock import Mock, patch

from cyber.base import sha
from defensa import motor
from defensa.informes import verificar
from defensa.politica import cargar, recibir
from laboratorio import __main__ as lab
from privado import observacion as obs


class Observacion(unittest.TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.ahora = 1800000000
        self.enterContext(patch.object(motor, "reloj", side_effect=lambda: self.ahora))
        self.cfg = replace(cargar(), modo="evidencia", sede="ficticia", ruta=self.base/"uno",
                           activos=obs.LOCALES | obs.REMOTOS, hasta=self.ahora+86400, clave=secrets.token_bytes(32))
        self.lectores = {k: Mock(return_value={}) for k in obs.LOCALES}

    def test_dos_entornos_y_firmas(self):
        for i, nombre in enumerate(("uno", "dos")):
            cfg = replace(self.cfg, sede=nombre, ruta=self.base/nombre, clave=secrets.token_bytes(32))
            self.lectores["cuentas"].return_value = {"activas_caducadas": i, "invitado_habilitado": False}
            respuesta = obs.observar(cfg, self.lectores, {})
            self.assertEqual(respuesta["resumen"]["desviacion"], i)
            self.assertEqual(recibir(cfg, "cuentas", self.ahora)["metricas"]["activas_caducadas"], i)
            self.assertEqual(verificar(cfg.ruta/"reportes/1/informe.json"), respuesta["sha256"])
            self.assertEqual(motor.informe(cfg)["sede"], nombre)
            with self.assertRaises(ValueError):
                recibir(replace(cfg, clave=self.cfg.clave), "cuentas", self.ahora)

    def test_perdida_duplicados_y_privacidad(self):
        self.lectores["cuentas"].return_value = {"invitado_habilitado": True}
        paquete = dict(sede=self.cfg.sede, utc=self.ahora, metricas={"inventario_recibido": True})
        obs.observar(self.cfg, self.lectores, {"vps": paquete})
        with self.assertRaises(ValueError):
            obs.observar(self.cfg, self.lectores, {})
        self.lectores["cuentas"].assert_called_once()
        self.ahora += self.cfg.limites["intervalo_segundos"]
        self.lectores["cuentas"].side_effect = OSError("contenido-prohibido")
        self.lectores["equipo"].return_value = {"contenido-prohibido": True}
        obs.observar(self.cfg, self.lectores, {"vps": paquete | {"sede": "otra"},
                     "proyectos": paquete | {"utc": self.ahora+60}})
        info = motor.informe(self.cfg)
        self.assertEqual(len(info["no_vigentes"]), len(self.cfg.activos))
        self.assertEqual(info["evaluacion"]["casos"]["cuentas/ID-02"]["causa"], "desviacion")
        for path in self.cfg.ruta.rglob("*"):
            if path.is_file():
                self.assertNotIn(b"contenido-prohibido", path.read_bytes())
                self.assertNotIn(self.cfg.clave.hex().encode(), path.read_bytes())

    def test_bloqueo_previo(self):
        for cfg in (replace(self.cfg, modo="simulacion"), replace(self.cfg, hasta=self.ahora)):
            with self.assertRaises(ValueError):
                obs.observar(cfg, self.lectores, {})
        motor.control(self.cfg, "pausa", "operador", "prueba")
        with self.assertRaises(ValueError):
            obs.observar(self.cfg, self.lectores, {})
        for lector in self.lectores.values():
            lector.assert_not_called()

    def test_diario_real_inalterado(self):
        motor.control(self.cfg, "pausa", "operador", "prueba")
        path = self.cfg.base
        antes = sha(path)
        self.assertTrue(obs.diario(path, self.cfg.sede, 3, 65536)["cadena_valida"])
        with self.assertRaises(ValueError):
            obs.diario(path, "otra", 3, 65536)
        self.assertEqual(antes, sha(path))
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("UPDATE diario SET sha='alterado'")
        self.assertFalse(obs.diario(path, self.cfg.sede, 3, 65536)["cadena_valida"])

    def test_docker_local_y_cobertura(self):
        for estados, esperado in [(b"none", None), (b"starting\nhealthy", None),
                                  (b"healthy\nnone", 0), (b"unhealthy\nhealthy", 1)]:
            with patch.object(obs.corte, "proceso", side_effect=[b"npipe:////./pipe/local", estados]):
                medidas = obs.contenedores({"docker": "ficticio"}, "default")
                self.assertEqual(medidas["contenedores_no_saludables"], esperado)
        with patch.object(obs.corte, "proceso", return_value=b"tcp://ejemplo.invalid") as proceso:
            with self.assertRaises(ValueError):
                obs.contenedores({"docker": "ficticio"}, "default")
            proceso.assert_called_once()

    def test_integracion_solo_revision_actual(self):
        con = {"origen": {"id": 12}}
        run = dict(repo=12, head_branch="prueba", event="push", status="completed",
                   conclusion="success", head_sha="a"*40)
        for head in [b"a"*40, b"b"*40]:
            with patch.object(obs.corte, "comprobar_repo", return_value="repos/demo/ficticio"), \
                    patch.object(obs.corte, "api", side_effect=[json.dumps(run).encode(), head]):
                if head.startswith(b"a"):
                    self.assertTrue(obs.integracion(con, "prueba.yml", "prueba")["ultimo_push_correcto"])
                else:
                    with self.assertRaises(ValueError):
                        obs.integracion(con, "prueba.yml", "prueba")

    def test_laboratorio_sin_montajes_y_rechazo_de_parciales(self):
        config = lab.cargar(lab.BASE.parent/"config/laboratorio.toml")
        for archivo in lab.PRUEBAS:
            with patch.object(lab.subprocess, "run", return_value=Mock(stdout=b'{"ok":true}')) as run:
                with self.assertRaises(ValueError):
                    lab.ejecutar(config, ["docker"], archivo)
                cmd = run.call_args.args[0]
                self.assertEqual(cmd[cmd.index("--network")+1], "none")
                self.assertFalse(set(cmd) & {"--privileged", "--publish", "-p", "--mount", "-v"})
                self.assertIn("--read-only", cmd)
                self.assertIn("--pull=never", cmd)
