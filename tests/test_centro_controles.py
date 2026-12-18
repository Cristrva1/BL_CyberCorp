import unittest

from centro.controles import catalogo, evaluar, muestra


class Controles(unittest.TestCase):
    def test_cobertura(self):
        casos = catalogo()
        self.assertEqual([c["id"] for c in casos], [f"CT-{i:02}" for i in range(1, 28)])
        self.assertEqual(
            {c["unidad"] for c in casos},
            set("WEB-01 WEB-02 API-01 IAM-01 DATA-01 INT-01 CLD-01 CI-01 DEP-01 OBS-01 REC-01 IR-01 AI-01".split()),
        )
        for c in casos:
            self.assertEqual(set(c), {"id", "nombre", "unidad", "lab", "control", "evidencia"})
            self.assertTrue(all(c.values()))
            self.assertRegex(c["lab"], r"^LAB-\d{2}$")

    def test_tres_resultados_y_repeticion(self):
        for caso in catalogo():
            clave = caso["id"]
            for modo, estado in (("normal", "cumple"), ("incidente", "desviacion"), ("sin_datos", "sin_datos")):
                with self.subTest(clave=clave, modo=modo):
                    evento = muestra(clave, modo)
                    resultado = evaluar(clave, evento)
                    self.assertEqual(resultado["estado"], estado)
                    self.assertTrue(resultado["motivo"])
                    self.assertEqual(evento, muestra(clave, modo))
                    self.assertEqual(resultado, evaluar(clave, evento))

    def test_cada_campo_es_obligatorio_y_tipado(self):
        invalidos = {bool: [0, 1, "false"], int: [-1, 2**63, 1.0, True], str: ["", " ", "a\nb", 0, "a" * 65]}
        for caso in catalogo():
            clave = caso["id"]
            evento = muestra(clave, "normal")
            for campo, valor in evento.items():
                with self.subTest(clave=clave, campo=campo):
                    copia = evento.copy()
                    del copia[campo]
                    self.assertEqual(evaluar(clave, copia)["estado"], "sin_datos")
                    for invalido in [None, [], {}, *invalidos[type(valor)]]:
                        copia[campo] = invalido
                        self.assertEqual(evaluar(clave, copia)["estado"], "sin_datos")

    def test_motivo_sin_valores_ni_campos_ajenos(self):
        evento = muestra("CT-01", "normal")
        for datos in (None, [], evento | {"reservado": 1}, evento | {"rol": "reservado"}):
            resultado = evaluar("CT-01", datos)
            self.assertNotIn("reservado", str(resultado))
            self.assertIn(resultado["estado"], {"sin_datos", "desviacion"})
        with self.assertRaises(ValueError):
            evaluar("CT-00", evento)
        with self.assertRaises(ValueError):
            muestra("CT-01", "otro")

    def test_cambios_independientes(self):
        catalogo()[0].clear()
        muestra("CT-04", "normal").clear()
        self.assertEqual(catalogo()[0]["id"], "CT-01")
        evento = muestra("CT-04", "normal")
        for cuota, estado in [(100, "cumple"), (99, "desviacion"), (100, "cumple")]:
            self.assertEqual(evaluar("CT-04", evento | {"cuota": cuota})["estado"], estado)

    def test_fronteras_y_decisiones_denegadas(self):
        for clave, cambio, estado in [
            ("CT-01", dict(concedido=False, rol="lector"), "cumple"),
            ("CT-02", dict(principal=True, alternativa=True), "desviacion"),
            ("CT-06", dict(ahora=10), "cumple"),
            ("CT-06", dict(ahora=9), "desviacion"),
            ("CT-06", dict(revocado=True), "desviacion"),
            ("CT-09", dict(edad=30), "desviacion"),
            ("CT-12", dict(escalado=False), "desviacion"),
            ("CT-13", dict(confirmado=False), "desviacion"),
            ("CT-16", dict(saldo=0, devuelto=300), "cumple"),
            ("CT-20", dict(escribe=False, aprobada=False), "cumple"),
            ("CT-23", dict(demora_ms=101), "desviacion"),
            ("CT-27", dict(observada="dos"), "desviacion"),
        ]:
            with self.subTest(clave=clave, cambio=cambio):
                self.assertEqual(evaluar(clave, muestra(clave, "normal") | cambio)["estado"], estado)
