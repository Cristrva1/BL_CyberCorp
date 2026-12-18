import json
import unittest

from centro.equipo import catalogo, coordinar, ejercicios, simular


class Equipo(unittest.TestCase):
    def test_organigrama_y_asignacion(self):
        roles = catalogo()
        indice = {r["id"]: r for r in roles}
        self.assertEqual(len(indice), len(roles))
        self.assertEqual(set(r["nivel"] for r in roles), {"A0", "A1", "A2", "A3"})
        for rol in roles:
            vistos = set()
            actual = rol["id"]
            while actual != "humano":
                self.assertNotIn(actual, vistos)
                vistos.add(actual)
                actual = indice[actual]["supervisor"]
            self.assertEqual("coordinar" in rol["permisos"], rol["id"] == "coordinador")
        tareas = [{"id": f"{prefijo}-{i:02}", "estado": "cumple"}
                  for prefijo, cantidad in (("CT", 27), ("IS", 10), ("HC", 12))
                  for i in range(1, cantidad + 1)]
        resultados = coordinar(tareas, limite=49)
        self.assertEqual(len(resultados), 49)
        for tarea, fila in zip(tareas, resultados):
            self.assertEqual(tarea["id"], fila["id"])
            self.assertEqual(fila["decision"], "registrar")
            self.assertNotEqual(fila["autor"], fila["revisor"])
            self.assertEqual(len(fila["traza"]), 2)
            for puesto in ("autor", "revisor"):
                self.assertIn(fila["id"], indice[fila[puesto]]["tareas"])
        self.assertEqual([f["revisor"] for f in resultados[27:32]], ["b2", "c2", "d2", "e2", "a2"])
        self.assertEqual(len({f["autor"] for f in resultados[27:37]}), 10)
        indice["a1"]["permisos"].append("ejecutar")
        self.assertNotIn("ejecutar", json.dumps(catalogo()))

    def test_mesas(self):
        self.assertEqual([f"IS-{i:02}" for i in range(1, 11)], [e["id"] for e in ejercicios()])
        for modo, estado, dato in (("normal", "cumple", True), ("incidente", "desviacion", False),
                                   ("sin_datos", "sin_datos", None)):
            for caso in simular(modo):
                self.assertEqual(len({caso["origen"], caso["actor"], caso["revisor"]}), 3)
                self.assertEqual(caso["estado"], estado)
                self.assertIs(caso["evidencia"][caso["criterios"][1]], dato)
        with self.assertRaises(ValueError):
            simular("externo")

    def test_minimizacion_limite_y_aislamiento(self):
        vistas = []

        def modelo(p):
            vistas.append(dict(p))
            p["borrador"] = "oculto"
            return dict(id=p["id"], decision="escalar")

        lote = [dict(id="IS-01", estado="desviacion"), dict(id="IS-02", estado="sin_datos"),
                dict(id="IS-03", estado="cumple")]
        filas = coordinar(lote, limite=2, modelo=modelo)
        self.assertEqual([f["decision"] for f in filas], ["escalar", "abstenerse", "abstenerse"])
        self.assertEqual(vistas, [dict(lote[0], rol="a1", turno="autor"),
                                  dict(lote[0], rol="b2", turno="revisor")])
        self.assertEqual(coordinar(lote, limite=3)[2]["decision"], "registrar")
        self.assertFalse(filas[1]["traza"] or filas[2]["traza"])

    def test_rechazo_antes_de_primera_consulta(self):
        original = dict(id="CT-27", estado="cumple")
        vistas = []
        for fallo in (original, {}, dict(original, id="IS-11"), dict(id="HC-02", estado=[]),
                      dict(id="HC-01", estado="otro"), dict(id="IS-01", estado="cumple", nota="x")):
            with self.assertRaises(ValueError):
                coordinar([original, fallo], limite=2, modelo=vistas.append)
        for valor in (True, 0, 50, 1.0):
            with self.assertRaises(ValueError):
                coordinar([original], limite=valor, modelo=vistas.append)
        self.assertEqual(vistas, [])

    def test_revisor_discrepante_o_adaptador_defectuoso(self):
        def error(_):
            raise TimeoutError("oculto")

        tarea = dict(id="CT-01", estado="desviacion")
        bien = dict(id="CT-01", decision="escalar")
        for salida in (None, "oculto", dict(bien, id="CT-02"), dict(bien, adicional="oculto"),
                       dict(bien, decision="registrar"), dict(bien, decision="oculto")):
            def modelo(p):
                return bien if p["turno"] == "autor" else salida

            fila, = coordinar([tarea], limite=1, modelo=modelo)
            self.assertEqual(fila["decision"], "abstenerse")
            self.assertNotIn("oculto", json.dumps(fila))
        fila, = coordinar([tarea], limite=1, modelo=error)
        self.assertEqual(fila["decision"], "abstenerse")
        self.assertNotIn("oculto", json.dumps(fila))
