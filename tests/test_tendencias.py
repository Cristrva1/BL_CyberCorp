import json
import unittest

from centro.honeycomb import analizar, muestra
from centro.tendencias import resumen


def corte(n, modo="incidente", *, origen="simulacion", filas=None, limite=1000):
    eventos = muestra(modo) if filas is None else filas
    return dict(sede="prueba", clave=f"corte-{n}", n=n, origen=origen,
                fin_ventana=max((e["hora"] for e in eventos), default=None),
                red=analizar(eventos, limite=limite))


def importado(n, hora, limite=1000):
    filas = [dict(f, hora=f"2025-01-01T{hora:02}:00:00Z") for f in muestra("incidente")]
    return corte(n, origen="agregados", filas=filas, limite=limite)


class TendenciasTest(unittest.TestCase):
    def test_serie_y_dimensiones_sin_inventar_ceros(self):
        cortes = [corte(2), corte(4, "sin_datos"), corte(5, "normal"), corte(6)]
        original = json.dumps(cortes)
        datos = resumen(cortes)
        self.assertEqual(json.dumps(cortes), original)
        self.assertEqual(datos, json.loads(json.dumps(datos)))
        self.assertEqual([p["total"] for p in datos["serie"]], [96, None, 6, 96])
        self.assertTrue(all(p["inicio_utc"] is None for p in datos["serie"]))
        self.assertEqual(datos["familias"]["acceso_denegado"], [90, None, 0, 90])
        self.assertEqual(datos["regiones"]["desconocida"], [6, None, 6, 6])
        self.assertEqual(datos["lagunas"], [dict(n=4, motivo="ausente", horas=None)])
        self.assertEqual(len(datos["coincidencias"]), 1)
        grupo = datos["coincidencias"][0]
        self.assertEqual((grupo["numeros"], grupo["cortes"], grupo["confianza"]), ([2, 6], 2, "baja"))
        self.assertIn("sintéticos", grupo["motivo"])

    def test_ventanas_importadas_y_presupuesto_variable(self):
        primero = importado(1, 9)
        datos = resumen([primero, importado(2, 10, limite=96)])
        self.assertEqual(datos["coincidencias"][0]["confianza"], "media")
        self.assertEqual(datos["excedidos"], [])
        datos = resumen([primero, importado(3, 12, limite=95)])
        self.assertEqual(datos["excedidos"], [3])
        self.assertEqual(datos["lagunas"], [dict(n=3, motivo="entre_ventanas", horas=2)])
        self.assertEqual(datos["coincidencias"][0]["confianza"], "baja")
        self.assertEqual(datos["serie"][1]["coste"], 96)
        with self.assertRaises(ValueError):
            resumen([primero, importado(2, 9)])

    def test_horas_de_un_solo_corte_no_crean_recurrencia(self):
        filas = muestra("incidente")
        filas += [dict(f, hora="2025-01-01T13:00:00Z") for f in filas]
        lote = corte(2, filas=filas, origen="agregados")
        self.assertEqual(resumen([lote])["coincidencias"], [])
        datos = resumen([importado(1, 11), lote])
        self.assertEqual(datos["serie"][1]["inicio_utc"], "2025-01-01T12:00:00Z")
        self.assertEqual(datos["serie"][1]["fin_utc"], "2025-01-01T13:00:00Z")
        self.assertEqual(datos["coincidencias"][0]["cortes"], 2)
        self.assertEqual(datos["lagunas"], [])

    def test_incompleto_y_cero_medido(self):
        ceros = [dict(f, cantidad=0, familia="sin_actividad") for f in muestra("normal")]
        datos = resumen([corte(1, filas=ceros), corte(2, filas=muestra("normal")[1:])])
        completo, parcial = datos["serie"]
        self.assertEqual((completo["total"], completo["coste"]), (0, 0))
        self.assertEqual((parcial["total"], parcial["coste"], parcial["observado"]), (None, None, 4))
        self.assertEqual(datos["familias"]["visita"], [0, None])
        self.assertEqual(datos["lagunas"][0]["motivo"], "parcial")

    def test_practica_local_e_incognitas(self):
        filas = [dict(f, region="desconocida") for f in muestra("incidente")]
        datos = resumen([corte(n, filas=filas, origen="loopback") for n in (7, 9)])
        self.assertEqual(datos["lagunas"], [])
        grupo = datos["coincidencias"][0]
        self.assertEqual(grupo["confianza"], "baja")
        self.assertIn("Región sin determinar", grupo["motivo"])

    def test_orden_contexto_y_ausencia(self):
        self.assertEqual(resumen([])["serie"], [])
        for otro in (corte(1), corte(2), dict(corte(3), clave="corte-2"),
                     dict(corte(3), sede="otra"), importado(3, 12)):
            with self.assertRaises(ValueError):
                resumen([corte(2), otro])
