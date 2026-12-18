from collections import Counter
import json
import unittest

from centro.consejo import deliberar
from centro.equipo import catalogo, coordinar


def lote(estado="cumple", limite=40):
    return coordinar([dict(id=f"{prefijo}-{i:02}", estado=estado)
                      for prefijo, n in (("CT", 27), ("IS", 10), ("HC", 3))
                      for i in range(1, n + 1)], limite=limite)


def indice(filas):
    return {f["id"]: f for f in filas}


class Consejo(unittest.TestCase):
    def test_cobertura_y_orden(self):
        filas = deliberar(lote())
        self.assertEqual(filas, deliberar(lote()))
        self.assertEqual(len(filas), 113)
        perfiles = indice(catalogo())
        vistos = {}
        for f in filas:
            perfil = perfiles[f["id"]]
            self.assertEqual(f["estado"], "cumple")
            self.assertIn(f["actividad"], perfil["permisos"])
            self.assertIn(f["encargo"]["referencia"], f["evidencia"]["refs"])
            self.assertTrue(f["traza"][0]["propias"])
            self.assertEqual(f["decision"] == "registrar", "proponer" in perfil["permisos"])
            for hijo in f["dependencias"]:
                self.assertEqual(vistos[hijo]["supervisor"], f["id"])
            vistos[f["id"]] = f
        self.assertEqual(vistos.keys(), perfiles.keys())
        for raiz in ("ceo", "auditor", "white"):
            self.assertTrue(vistos[raiz]["revision_humana_pendiente"])
            self.assertEqual(vistos[raiz]["evidencia"]["cubiertas"], 40)

    def test_agregados_aislados_y_sin_datos(self):
        datos = coordinar([dict(id=f"HC-0{i}", estado="cumple") for i in range(1, 4)], limite=3)
        filas = deliberar(datos)
        self.assertEqual(Counter(f["estado"] for f in filas), {"cumple": 8, "sin_datos": 105})
        self.assertEqual(indice(filas)["ceo"]["evidencia"]["cubiertas"], 3)
        self.assertEqual(indice(filas)["cfo"]["estado"], "sin_datos")
        for tareas in ([], lote("sin_datos")):
            self.assertTrue(all(f["decision"] == "abstenerse" for f in deliberar(tareas)))

    def test_presupuesto_y_fallo_no_se_ocultan(self):
        filas = indice(deliberar(lote("desviacion", 1)))
        ev = filas["ceo"]["evidencia"]
        self.assertEqual((ev["fallos"], ev["abstenciones"], ev["cubiertas"]), (40, 39, 1))
        self.assertEqual(filas["ceo"]["decision"], "escalar")
        self.assertEqual(filas["cfo"]["decision"], "abstenerse")
        self.assertEqual(filas["cfo"]["estado"], "desviacion")

    def test_muestra_y_desacuerdo(self):
        solicitudes = []

        def modelo(s):
            solicitudes.append(dict(s))
            s["privado"] = True
            return dict(id=s["id"], decision="registrar" if s["turno"] == "autor" else "escalar")

        filas = indice(deliberar(lote(), modelo=modelo, rol="ciso"))
        self.assertEqual([s["rol"] for s in solicitudes], ["ciso", "ceo"])
        self.assertEqual(solicitudes[1].keys(), {"id", "estado", "turno", "rol"})
        self.assertEqual(filas["ciso"]["muestra"]["resultado"], "discrepancia")
        for clave in ("ciso", "ceo"):
            self.assertEqual(filas[clave]["decision"], "abstenerse")
            self.assertEqual(filas[clave]["evidencia"]["abstenciones"], 1)
        self.assertEqual(filas["auditor"]["decision"], "registrar")
        self.assertEqual(filas["cto"]["decision"], "registrar")

    def test_modelo_conforme_y_errores(self):
        def error(_):
            raise TimeoutError("privado")

        def correcto(s):
            return dict(id=s["id"], decision="escalar")

        for modelo in (error, lambda s: dict(id=s["id"], decision="escalar", texto="privado"), correcto):
            resultado = indice(deliberar(lote("desviacion"), modelo=modelo, rol="cfo"))["cfo"]
            self.assertEqual(resultado["decision"], "escalar" if modelo is correcto else "abstenerse")
            self.assertNotIn("privado", json.dumps(resultado))

    def test_rechazos_antes_de_llamar(self):
        vistas = []
        tareas = lote()
        for rol in ("white", "ceo", "auditor", "crm", "cliente", "otro", None):
            with self.assertRaises(ValueError):
                deliberar(tareas, modelo=vistas.append, rol=rol)
        for cambio in (dict(traza=[]), dict(autor=tareas[0]["revisor"]), dict(decision="escalar")):
            with self.assertRaises(ValueError):
                deliberar([dict(tareas[0], **cambio)], modelo=vistas.append, rol="ciso")
        with self.assertRaises(ValueError):
            deliberar(coordinar([dict(id="HC-04", estado="cumple")], limite=1))
        fila = indice(deliberar([], modelo=vistas.append, rol="ciso"))["ciso"]
        self.assertEqual(fila["muestra"]["resultado"], "sin_evidencia")
        self.assertFalse(vistas)
