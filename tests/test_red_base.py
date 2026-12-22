import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timezone
from pathlib import Path

from red import cli
from red.alcance import DEFAULT, Alcance, cargar, instante
from red.evidencia import Bitacora, redactar
from red.modelo import Modo, Naturaleza
from red.modulos import MODULOS, capacidades

T0 = datetime(2026, 12, 21, 12, 0, tzinfo=timezone.utc)


class RedBase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.texto = DEFAULT.read_text("utf-8")
        self.cap = {c.id: c for c in capacidades()}

    def archivo(self, reemplazos=None, extra=""):
        texto = self.texto.replace('datos = "../.local/red"', f'datos = "{(self.tmp / "datos").as_posix()}"')
        for viejo, nuevo in (reemplazos or {}).items():
            self.assertIn(viejo, texto)
            texto = texto.replace(viejo, nuevo)
        ruta = self.tmp / "red.toml"
        ruta.write_text(texto + extra, "utf-8")
        return ruta

    def test_catalogo_completo_y_sin_duplicados(self):
        self.assertEqual(15, len(MODULOS))
        ids = [c.id for c in capacidades()]
        self.assertEqual(len(ids), len(set(ids)))
        for nombre, info in MODULOS.items():
            self.assertGreaterEqual(info.fase, 1)
            self.assertEqual("base", info.estado)
            self.assertTrue(info.capacidades)
            for capacidad in info.capacidades:
                self.assertEqual(nombre, capacidad.modulo)
                if capacidad.naturaleza is Naturaleza.EXPLOTACION:
                    self.assertTrue(capacidad.requiere_aprobacion)
                    self.assertEqual((Modo.ATAQUE_CONTROLADO,), capacidad.modos)

    def test_configuracion_ejemplo_y_guardian(self):
        cfg = cargar(DEFAULT)
        self.assertEqual("aula-red", cfg.sede)
        self.assertIs(Modo.SIMULACION, cfg.modo)
        self.assertTrue(cfg.vigente(T0)[0])
        alcance = Alcance(cfg)
        for activo, accion in [("lab-web", "web.cabeceras"), ("lab-web", "recon.huella"), ("lab-web", "web.sesion")]:
            decision = alcance.autorizar(activo, accion, capacidad=self.cap[accion], ahora=T0)
            self.assertTrue(decision.permitido, accion)
        denegado = alcance.autorizar("lab-web", "web.autorizacion", capacidad=self.cap["web.autorizacion"], ahora=T0)
        self.assertFalse(denegado.permitido)
        self.assertTrue(denegado.requiere_aprobacion)
        aprobado = alcance.autorizar(
            "lab-web", "web.autorizacion", capacidad=self.cap["web.autorizacion"],
            ahora=T0, aprobaciones={"web.autorizacion"},
        )
        self.assertTrue(aprobado.permitido)
        self.assertFalse(alcance.autorizar("lab-web", "ataque.validar", capacidad=self.cap["ataque.validar"], ahora=T0).permitido)
        self.assertIn("fuera de alcance", alcance.autorizar("otro", "web.cabeceras", ahora=T0).motivo)
        self.assertIn("vencida", alcance.autorizar("lab-web", "web.cabeceras", ahora=datetime(2026, 12, 23, tzinfo=timezone.utc)).motivo)
        self.assertIn("aún no inicia", alcance.autorizar("lab-web", "web.cabeceras", ahora=datetime(2026, 12, 20, tzinfo=timezone.utc)).motivo)
        with self.assertRaises(ValueError):
            instante("2026-12-21T12:00:00")
        self.assertEqual(datetime(2026, 12, 21, 12, tzinfo=timezone.utc), instante("2026-12-21T12:00:00Z"))

    def test_configuracion_invalida_se_rechaza(self):
        casos = [
            {"extra": "\nclave_desconocida = 1\n"},
            {"reemplazos": {'modo = "simulacion"': 'modo = "produccion"'}},
            {"reemplazos": {"permitir_red_externa = false": "permitir_red_externa = true"}},
            {"reemplazos": {'entorno = "laboratorio"': 'entorno = "produccion"'}},
            {"reemplazos": {
                'vigencia_inicio = "2026-12-21T00:00:00Z"': 'vigencia_inicio = "2026-12-23T00:00:00Z"',
                'vigencia_fin = "2026-12-22T00:00:00Z"': 'vigencia_fin = "2026-12-22T00:00:00Z"',
            }},
            {"reemplazos": {'acciones = ["recon.*", "web.*"]': 'acciones = ["Recon.*"]'}},
            {"reemplazos": {'acciones = ["recon.*", "web.*"]': "acciones = []"}},
            {"reemplazos": {"max_concurrencia = 2": "max_concurrencia = 99"}},
            {"reemplazos": {"responsable = \"white\"": 'responsable = ""'}},
            {"reemplazos": {"version = 1": "version = 2"}},
        ]
        for caso in casos:
            with self.subTest(caso=caso):
                with self.assertRaises(ValueError):
                    cargar(self.archivo(caso.get("reemplazos"), caso.get("extra", "")))

    def test_modos_aprobacion_exclusiones_y_entorno(self):
        reemplazos = {
            'modo = "simulacion"': 'modo = "validacion"',
            'entorno = "laboratorio"': 'entorno = "staging"',
            'acciones = ["recon.*", "web.*"]': 'acciones = ["recon.*", "web.*", "ataque.*", "infra.*"]',
            "exclusiones = []": 'exclusiones = ["admin-*"]',
            'propietario = "equipo-aula"': 'propietario = "equipo-aula"',
        }
        cfg = cargar(self.archivo(reemplazos))
        alcance = Alcance(cfg)
        self.assertTrue(alcance.autorizar("lab-web", "web.cabeceras", capacidad=self.cap["web.cabeceras"], ahora=T0).permitido)
        self.assertTrue(alcance.autorizar("lab-web", "ataque.limpieza", capacidad=self.cap["ataque.limpieza"], ahora=T0).permitido)
        explotar = alcance.autorizar("lab-web", "ataque.validar", capacidad=self.cap["ataque.validar"], ahora=T0,
                                     aprobaciones={"ataque.validar"})
        self.assertFalse(explotar.permitido)
        self.assertIn("no permite ataque.validar", explotar.motivo)
        controlado = cargar(self.archivo(reemplazos | {'modo = "simulacion"': 'modo = "ataque_controlado"'}))
        self.assertTrue(Alcance(controlado).autorizar(
            "lab-web", "ataque.validar", capacidad=self.cap["ataque.validar"], ahora=T0,
            aprobaciones={"ataque.validar"}).permitido)
        self.assertIn("excluido", alcance.autorizar("lab-web", "web.cabeceras", capacidad=self.cap["web.cabeceras"],
                                                    ahora=T0, recurso="admin-panel").motivo)
        lectura = cargar(self.archivo(reemplazos | {'modo = "validacion"': 'modo = "lectura"'}))
        self.assertFalse(Alcance(lectura).autorizar(
            "lab-web", "web.sesion", capacidad=self.cap["web.sesion"], ahora=T0).permitido)
        produccion = cargar(self.archivo(reemplazos | {
            'modo = "simulacion"': 'modo = "validacion"',
            'entorno = "laboratorio"': 'entorno = "produccion"',
            "permitir_produccion = false": "permitir_produccion = true",
        }))
        self.assertTrue(Alcance(produccion).autorizar(
            "lab-web", "web.cabeceras", capacidad=self.cap["web.cabeceras"], ahora=T0).permitido)
        with self.assertRaises(ValueError):
            cargar(self.archivo(reemplazos | {
                'modo = "simulacion"': 'modo = "validacion"',
                'entorno = "laboratorio"': 'entorno = "staging"',
                "\nred_externa = false\n": "\nred_externa = true\n",
            }))

    def test_redaccion_y_bitacora_encadenada(self):
        datos = {"password": "no-debe-salir", "Authorization": "Bearer x", "anidado": {"token": "t", "ok": 1},
                 "lista": [{"api_key": "k"}], "texto": "x" * 600,
                 "linea": "token=abc123 password=secreta"}
        limpio = redactar(datos)
        self.assertEqual("[REDACTADO]", limpio["password"])
        self.assertEqual("[REDACTADO]", limpio["Authorization"])
        self.assertEqual("[REDACTADO]", limpio["anidado"]["token"])
        self.assertEqual(1, limpio["anidado"]["ok"])
        self.assertEqual("[REDACTADO]", limpio["lista"][0]["api_key"])
        self.assertEqual(512, len(limpio["texto"]))
        self.assertEqual("[REDACTADO] [REDACTADO]", limpio["linea"])
        self.assertNotIn("Bearer x", json.dumps(limpio))
        ruta = self.tmp / "auditoria.jsonl"
        bitacora = Bitacora(ruta)
        bitacora.registrar(actor="white", accion="planificar", activo="lab-web", capacidad="web.cabeceras",
                           detalle={"password": "no-debe-salir", "ok": 1}, utc=T0)
        bitacora.registrar(actor="white", accion="planificar", activo="lab-web", capacidad="web.sesion", utc=T0)
        self.assertTrue(bitacora.verificar())
        self.assertEqual(2, len(bitacora.eventos()))
        self.assertNotIn("no-debe-salir", ruta.read_text("utf-8"))
        lineas = ruta.read_text("utf-8").splitlines()
        alterado = json.loads(lineas[0])
        alterado["detalle"]["ok"] = 2
        lineas[0] = json.dumps(alterado, ensure_ascii=False, separators=(",", ":"))
        ruta.write_text("\n".join(lineas) + "\n", "utf-8")
        self.assertFalse(bitacora.verificar())

    def test_cli_planificacion_y_auditoria(self):
        ruta = self.archivo()
        salida = io.StringIO()
        with redirect_stdout(salida):
            codigo = cli.main(["planificar", "--config", str(ruta), "--activo", "lab-web",
                               "--capacidad", "web.cabeceras", "--ahora", "2026-12-21T12:00:00Z"])
        self.assertEqual(0, codigo)
        cuerpo = json.loads(salida.getvalue())
        self.assertTrue(cuerpo["permitido"])
        self.assertIn("ejecutar", cuerpo["nota"])
        bitacora = Bitacora(self.tmp / "datos/auditoria.jsonl")
        self.assertTrue(bitacora.verificar())
        self.assertEqual(1, len(bitacora.eventos()))
        self.assertEqual("permitido", bitacora.eventos()[0]["estado"])
        with redirect_stdout(io.StringIO()):
            codigo = cli.main(["planificar", "--config", str(ruta), "--activo", "lab-web",
                               "--capacidad", "web.autorizacion", "--ahora", "2026-12-21T12:00:00Z"])
            self.assertEqual(2, codigo)
            self.assertEqual(0, cli.main(["modulos"]))
            self.assertEqual(0, cli.main(["capacidades", "--modulo", "web"]))
            self.assertEqual(2, cli.main(["validar", "--config", str(ruta), "--ahora", "2026-12-23T12:00:00Z"]))
            self.assertEqual(0, cli.main(["validar", "--config", str(ruta), "--ahora", "2026-12-21T12:00:00Z"]))
        malo = self.tmp / "malo.toml"
        malo.write_text("version = 99\n", "utf-8")
        salida = io.StringIO()
        with redirect_stdout(salida):
            self.assertEqual(1, cli.main(["validar", "--config", str(malo)]))
        self.assertIn("No se completó la operación", salida.getvalue())


if __name__ == "__main__":
    unittest.main()
