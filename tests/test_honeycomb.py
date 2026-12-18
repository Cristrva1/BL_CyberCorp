import json
import unittest
from unittest.mock import patch

from centro import honeycomb as hc


class HoneycombTest(unittest.TestCase):
    def setUp(self):
        self.base = hc.muestra("normal")
        self.incidente = hc.muestra("incidente")

    def test_catalogo_y_respuestas_sin_red(self):
        with patch("socket.socket", side_effect=AssertionError("Red prohibida")):
            fichas = hc.catalogo()
            self.assertEqual([x["id"] for x in fichas], [f"HC-{i:02}" for i in range(1, 13)])
            for i, ficha in enumerate(fichas):
                if i < 3:
                    self.assertEqual(ficha["etapa"], "simulado")
                    respuesta = hc.responder(ficha["id"])
                    self.assertEqual(respuesta["codigo"], (200, 403, 200)[i])
                    respuesta.clear()
                    self.assertTrue(hc.responder(ficha["id"]))
                else:
                    self.assertEqual(ficha["etapa"], "propuesto")
                    with self.assertRaises(ValueError):
                        hc.responder(ficha["id"])
            self.assertEqual(hc.analizar(self.base, limite=1000)["estado"], "normal")

    def test_escenarios_cuadran_y_son_reproducibles(self):
        for modo, estado, total in (("normal", "normal", 6), ("incidente", "alerta", 96),
                                   ("sin_datos", "sin_datos", 0)):
            filas = hc.muestra(modo)
            datos = hc.analizar(filas, limite=1000)
            self.assertEqual(datos, json.loads(json.dumps(datos)))
            self.assertEqual(datos, hc.analizar(filas[::-1], limite=1000))
            self.assertEqual((datos["estado"], datos["total"]), (estado, total))
            for campo in ("sensores", "grupos"):
                self.assertEqual(sum(x["total"] for x in datos[campo]), total)
            for campo in ("familias", "regiones"):
                self.assertEqual(sum(datos[campo].values()), total)
        with self.assertRaises(ValueError):
            hc.muestra("otro")

    def test_dos_presupuestos_y_limites(self):
        for limite, estado in ((96, "alerta"), (95, "pausa"), (hc.MAX_LIMITE, "alerta")):
            datos = hc.analizar(self.incidente, limite=limite)
            self.assertEqual((datos["estado"], datos["coste"], datos["limite"]), (estado, 96, limite))
        for valor in (0, -1, True, 2.0, "1", hc.MAX_LIMITE + 1):
            with self.assertRaises(ValueError):
                hc.analizar([], limite=valor)

    def test_coincidencias_y_separacion_de_grupos(self):
        datos = hc.analizar(self.incidente, limite=1000)
        self.assertEqual(datos["regiones"], {"america": 90, "desconocida": 6})
        grupos = {g["familia"]: g for g in datos["grupos"]}
        self.assertEqual(grupos["acceso_denegado"]["confianza"], "media")
        self.assertTrue(grupos["acceso_denegado"]["revisar"])
        self.assertEqual(grupos["visita"]["confianza"], "baja")
        self.incidente[-1]["region"] = "europa"
        self.incidente[-2]["hora"] = "2025-01-01T13:00:00Z"
        datos = hc.analizar(self.incidente, limite=1000)
        self.assertEqual(len(datos["grupos"]), 4)
        self.assertTrue(all(g["confianza"] == "baja" for g in datos["grupos"]))

    def test_silencio_y_cero_son_distintos(self):
        ceros = [dict(f, familia="sin_actividad", cantidad=0) for f in self.base]
        datos = hc.analizar(ceros, limite=1)
        self.assertEqual((datos["estado"], datos["total"], datos["grupos"]), ("normal", 0, []))
        self.assertEqual(hc.analizar([], limite=1)["estado"], "sin_datos")
        self.assertEqual(hc.analizar(ceros[1:], limite=1)["estado"], "pausa")
        ceros[0]["salud"] = "caida"
        self.assertEqual(hc.analizar(ceros, limite=1)["estado"], "pausa")
        for filas in ([ceros[1], ceros[1]], [ceros[1], self.base[1]], [self.base[1], ceros[1]]):
            with self.assertRaises(ValueError):
                hc.analizar(filas, limite=1)

    def test_salud_y_huecos(self):
        for fila in self.incidente:
            if fila["sensor"] == "HC-01":
                fila["salud"] = "degradada"
        datos = hc.analizar(self.incidente, limite=1)
        self.assertEqual(datos["motivos"], ["cobertura_incompleta", "presupuesto_excedido"])
        self.assertTrue(all(g["confianza"] == "baja" for g in datos["grupos"]))
        segunda = [dict(f, hora="2025-01-01T14:00:00Z") for f in self.base]
        datos = hc.analizar(self.base + segunda, limite=1000)
        self.assertEqual((datos["estado"], datos["horas_esperadas"]), ("pausa", 3))
        self.assertTrue(all(x["horas_recibidas"] == 2 for x in datos["sensores"]))

    def test_rechazo_atomico_duplicados_y_conflictos(self):
        fila = self.base[0]
        for extra in (fila, dict(fila, cantidad=3), dict(fila, salud="degradada", region="asia"),
                      dict(fila, hora="2025-01-08T12:00:00Z")):
            with self.assertRaises(ValueError):
                hc.analizar(self.base + [extra], limite=1000)
        for invalido in ({}, None, [fila] * (hc.MAX_FILAS + 1), [{}], [False]):
            with self.assertRaises(ValueError):
                hc.analizar(invalido, limite=1000)

    def test_contrato_cerrado_sin_eco(self):
        cambios = [
            {"hora": "2025-02-29T00:00:00Z"}, {"hora": "2025-01-01T12:01:00Z"},
            {"hora": "2025-01-01T24:00:00Z"},
            {"sensor": "HC-04"}, {"salud": "caida"}, {"familia": "sin_actividad"},
            {"familia": []}, {"region": {}}, {"cantidad": 0}, {"cantidad": hc.MAX_CANTIDAD + 1},
            {"cantidad": -1}, {"cantidad": 1.0}, {"cantidad": True},
        ]
        for campo in ("ip", "cuerpo", "payload", "token", "hora", "region", "familia", "salud", "sensor"):
            cambios.append({campo: "MARCADOR_FICTICIO"})
        for cambio in cambios:
            with self.subTest(cambio=cambio):
                with self.assertRaises(ValueError) as error:
                    hc.analizar(self.base[1:] + [dict(self.base[0], **cambio)], limite=1000)
                self.assertNotIn("MARCADOR_FICTICIO", str(error.exception))
