import copy
from pathlib import Path
import tempfile
import unittest

from cyber.base import hash_obj, serial, sha
from laboratorio import verificar as v


class Informes(unittest.TestCase):
    def setUp(self):
        d = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.path = d/"prueba.json"
        self.cfg = v.BASE.parent/"config/laboratorio.toml"
        self.obj = dict(modo="sintetico", utc=1800000000, politica=hash_obj(v.cargar(self.cfg)),
                        version=hash_obj({k:sha(v.BASE/k) for k in [*v.PRUEBAS, "__main__.py"]}),
                        ejercicios={k:dict(imagen=p[0],milisegundos=1,comprobaciones=dict.fromkeys(p[-1].split(),True))
                                    for k,p in v.PRUEBAS.items()})

    def validar(self, obj):
        self.path.write_text(serial(obj | {"sha256":hash_obj(obj)}), encoding="utf8")
        return v.validar(self.path,self.cfg)

    def test_cobertura_y_version_anterior(self):
        self.assertEqual(set(v.TITULOS),set(v.PRUEBAS))
        self.assertEqual(set(v.CRITERIOS),{c for p in v.PRUEBAS.values() for c in p[-1].split()})
        self.assertIn("35 comprobaciones",v.pagina(self.validar(self.obj)))
        self.obj["version"] = v.VERSION_INICIAL
        with self.assertRaises(ValueError):
            self.validar(self.obj)
        self.obj["ejercicios"] = {k:self.obj["ejercicios"][k] for k in ("aplicacion.py","postgres.sh")}
        pagina = v.pagina(self.validar(self.obj))
        self.assertIn("15 comprobaciones",pagina)
        self.assertNotIn("Redis",pagina)

    def test_rechazo_incluso_con_huella_recalculada(self):
        for campo,valor in (("imagen","otra"),("milisegundos",True),("comprobaciones",{}),("privado",1)):
            datos = copy.deepcopy(self.obj)
            datos["ejercicios"]["redis.sh"][campo] = valor
            with self.assertRaises(ValueError):
                self.validar(datos)
        self.obj["ejercicios"]["sondas.py"]["comprobaciones"]["cuota"] = 1
        with self.assertRaises(ValueError):
            self.validar(self.obj)
