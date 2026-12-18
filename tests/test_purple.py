import json
import unittest
from unittest.mock import patch

from cyber import purple


class PurpleTest(unittest.TestCase):
    def test_entregas_sin_clave(self):
        rondas = [purple.ronda(i) for i in (1, 2, 3)]
        for ronda in rondas:
            self.assertEqual(set(ronda), {"eventos", "tickets", "consigna"})
            self.assertNotIn("esperado", json.dumps(ronda))
        self.assertEqual([[e["event_id"] for e in r["eventos"]] for r in rondas],
                         [["E-01", "E-02"], ["E-03", "E-04", "E-05"], ["E-06", "E-01"]])
        self.assertEqual(rondas[0]["eventos"][0], rondas[2]["eventos"][1])
        for numero in (True, 0, 4, "1", 1.0):
            with self.assertRaises(ValueError):
                purple.ronda(numero)

    def test_demo_y_retest_sin_operador(self):
        salida = purple.ejecutar({})
        self.assertTrue(all(p["ok"] for p in salida["pruebas"]))
        d = json.loads(json.dumps(salida))["detalle"]
        self.assertIsNone(d["aciertos"])
        self.assertEqual(d["recuento"], {"registro": 3, "alerta": 1, "revision_manual": 2})
        self.assertEqual(d["duplicados"], 1)
        base = {r["event_id"]: r["observado"] for r in d["clasificaciones"]}
        self.assertEqual(base["E-02"], "registro")
        self.assertEqual(base["E-06"], "revision_manual")
        self.assertEqual(d["retest"]["observados"], base | {"E-02": "revision_manual"})
        self.assertTrue(d["retest"]["ok"])
        self.assertEqual(purple.ejecutar({}), salida)

    def test_operador_y_errores(self):
        salida = purple.ejecutar({"E-01": "alerta", "E-04": "registro"})
        self.assertEqual(salida["detalle"]["aciertos"], 1)
        self.assertEqual(sum(not p["ok"] for p in salida["pruebas"]), 5)
        for respuestas in ({"E-01": "aprobado"}, {"E-07": "registro"}, None, []):
            with self.assertRaises(ValueError):
                purple.ejecutar(respuestas)
        _, _, clave, _ = purple._cargar()
        self.assertEqual(purple.ejecutar(clave)["detalle"]["aciertos"], 6)
        with patch.object(purple, "clasificar", return_value="registro"):
            cambio = purple.ejecutar(clave)
            self.assertFalse(cambio["detalle"]["retest"]["ok"])
            self.assertFalse(cambio["detalle"]["clasificaciones"][0]["ok"])

    def test_ambiguedades(self):
        eventos, tickets, _, _ = purple._cargar()
        with self.assertRaisesRegex(ValueError, "ambigua"):
            purple._evaluar(eventos, tickets * 2)
        eventos[-1]["role"] = "reader"
        with self.assertRaisesRegex(ValueError, "diferente"):
            purple._evaluar(eventos, tickets)

    def test_fronteras(self):
        ronda = purple.ronda(1)
        ticket = ronda["tickets"][0]
        evento = ronda["eventos"][1]
        for campo, valor in (("env", "alterno"), ("target", "otro"), ("role", "reader"),
                             ("state", "pending"), ("tenant", "curso-b"), ("id", "CHG-000")):
            resultado, _ = purple._evaluar([evento], [ticket | {campo: valor}])
            self.assertEqual(resultado["E-02"], "revision_manual")
        for borde, esperado in (("from", "registro"), ("until", "revision_manual")):
            resultado, _ = purple._evaluar([evento | {"ts": ticket[borde]}], [ticket])
            self.assertEqual(resultado["E-02"], esperado)
