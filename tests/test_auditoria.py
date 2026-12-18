import json
import unittest
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

from cyber import auditoria


class AuditoriaTest(unittest.TestCase):
    def test_informe_y_huellas(self):
        salida = auditoria.ejecutar()
        self.assertTrue(all(p["ok"] for p in salida["pruebas"]))
        detalle = json.loads(json.dumps(salida))["detalle"]
        self.assertEqual(detalle["cobertura"], {"revisada": 1, "pendiente": 1, "excluida": 1})
        self.assertEqual(detalle["decisiones"], {"confirmado_fuente": 1, "pendiente": 1})
        self.assertEqual(len(detalle["perfiles"]), 11)
        self.assertEqual(len(detalle["sha256"]), 26)
        for nombre, huella in detalle["sha256"].items():
            self.assertEqual(huella, sha256((auditoria.RAIZ / nombre).read_bytes()).hexdigest())
        datos, nube, deps = detalle["despacho"]
        self.assertEqual(datos["revisores"], ["validacion-independiente"])
        self.assertIsNone(nube["remediacion"])
        self.assertEqual(deps["rutas"], [])
        primero, segundo = detalle["hallazgos"]
        self.assertIn("mask_fields", primero["referencias"][1]["extracto"])
        self.assertIsNone(segundo["severidad"])
        self.assertIn("inherit_from_environment", segundo["referencias"][0]["extracto"])

    def test_desviaciones_de_perfil(self):
        nombre = "mapa-superficie"
        codex = (auditoria.AGENTES / f"codex/.codex/agents/{nombre}.toml").read_text("utf-8")
        claude = (auditoria.AGENTES / f"claude/.claude/agents/{nombre}.md").read_text("utf-8")
        for cambio in (claude.replace("Glob", "Write"), claude + " Cambio",
                       claude.replace(nombre, "otro"), claude.replace("Mapea", "Revisa")):
            self.assertFalse(auditoria._equivalente(nombre, codex, cambio))

    def test_integridad_previa(self):
        with patch.object(auditoria, "SHA_EJEMPLO", "0" * 64):
            with self.assertRaisesRegex(ValueError, "difiere"):
                auditoria.ejecutar()

    def test_validador_rechaza_referencias_y_revisor_invalidos(self):
        # Inyectar el informe en memoria. El validador conserva su lectura real del snapshot.
        ruta = auditoria.EJEMPLO / "informe.json"
        leer = Path.read_text
        for campo, valor in (("revisor", "DATOS-PRIVACIDAD "), ("line_end", 900),
                             ("path", "../informe.json")):
            copia = json.loads(leer(ruta, encoding="utf-8"))
            caso = copia["hallazgos"][0]
            destino = caso if campo == "revisor" else caso["referencias"][0]
            destino[campo] = valor

            def lectura(p, **kwargs):
                return json.dumps(copia) if p == ruta else leer(p, **kwargs)

            with patch.object(Path, "read_text", lectura), self.assertRaises(ValueError):
                auditoria.ejecutar()
