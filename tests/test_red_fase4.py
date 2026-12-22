import io
import json
import re
import socket
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

from red import cli
from red.alcance import DEFAULT, cargar
from red.evidencia import AlmacenEvidencia, Bitacora
from red.modelo import EstadoHallazgo
from red.modulos import capacidades
from red.modulos.laboratorio.objetivo import iniciar
from red.nucleo import Aprobacion, Motor, Parada, Solicitud

T0 = datetime(2026, 12, 21, 12, 0, tzinfo=timezone.utc)
DOMINIO_POR_PREFIJO = {
    "infra": "infra",
    "nube": "nube",
    "identidad": "identidad",
    "codigo": "codigo",
    "datos": "datos",
    "pentest": "pentest",
    "vuln": "vuln",
    "agentes": "agentes",
    "ia": "ia",
    "lab": "purple",
}


def puerto_libre() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class RedFase4(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.texto = DEFAULT.read_text("utf-8")
        self.cap = {c.id: c for c in capacidades()}
        self._n = 0

    def archivo(self, *, expediente=None):
        self._n += 1
        datos = self.tmp / f"datos-{self._n}"
        texto = self.texto.replace(
            'datos = "../.local/red"', f'datos = "{datos.as_posix()}"'
        )
        self.assertIn("puertos = [8082]", texto)
        if expediente is not None:
            texto = texto.replace("puertos = [8082]", f"puertos = [{expediente.puerto}]")
        for viejo, nuevo in (
            ("max_peticiones_por_minuto = 30", "max_peticiones_por_minuto = 600"),
            ("presupuesto_acciones = 100", "presupuesto_acciones = 1000"),
        ):
            self.assertIn(viejo, texto)
            texto = texto.replace(viejo, nuevo)
        ruta = self.tmp / f"red-{self._n}.toml"
        ruta.write_text(texto, "utf-8")
        return cargar(ruta), ruta

    @staticmethod
    def correlacion(capacidad: str, sufijo: str) -> str:
        texto = f"cor-{capacidad}-{sufijo}"
        return re.sub(r"[^A-Za-z0-9_.-]", "-", texto)[:64]

    def caso(self, motor, cfg, almacen, capacidad, ruta, esperado, unidad):
        params = {} if ruta is None else {"ruta": ruta}
        requiere = self.cap[capacidad].requiere_aprobacion
        aprobaciones = (Aprobacion(capacidad, "white", cfg.acta),) if requiere else ()
        if requiere:
            sin = motor.ejecutar(
                Solicitud(
                    "lab-expediente", capacidad, params,
                    correlacion=self.correlacion(capacidad, "sin-aprobacion"),
                ),
                ahora=T0,
            )
            self.assertFalse(sin.permitido, capacidad)
            self.assertTrue(sin.decision.requiere_aprobacion, capacidad)
            self.assertEqual((), sin.evidencia, capacidad)
        salida = motor.ejecutar(
            Solicitud(
                "lab-expediente", capacidad, params,
                correlacion=self.correlacion(capacidad, "vuln" if ruta is None else "sana"),
            ),
            aprobaciones=aprobaciones, ahora=T0,
        )
        self.assertTrue(salida.permitido, f"{capacidad}: {salida.motivo}")
        self.assertEqual(esperado, salida.resultado.estado, capacidad)
        self.assertEqual(1, len(salida.evidencia), capacidad)
        referencia = salida.evidencia[0]
        self.assertTrue(almacen.verificar(referencia), capacidad)
        datos = almacen.leer(referencia)["datos"]
        self.assertEqual(1, datos["peticiones"], capacidad)
        if unidad is not None:
            self.assertEqual(1, len(salida.resultado.hallazgos), capacidad)
            hallazgo = salida.resultado.hallazgos[0]
            self.assertEqual(unidad, hallazgo.unidad, capacidad)
            self.assertIs(EstadoHallazgo.CANDIDATO, hallazgo.estado, capacidad)
            self.assertEqual("lab-expediente", hallazgo.activo, capacidad)
            self.assertIn(referencia["id"], hallazgo.evidencia, capacidad)
        else:
            self.assertEqual((), salida.resultado.hallazgos, capacidad)
        return datos

    def verificar(self, vulnerable, sana):
        resultados = {}
        with iniciar("expediente") as expediente:
            cfg, _ = self.archivo(expediente=expediente)
            motor = Motor(cfg)
            almacen = AlmacenEvidencia(cfg.datos / "evidencia")
            for capacidad, (esperado, unidad) in vulnerable.items():
                resultados[(capacidad, "vulnerable")] = self.caso(
                    motor, cfg, almacen, capacidad, None, esperado, unidad,
                )
            for capacidad, (esperado, unidad) in sana.items():
                prefijo = capacidad.split(".", 1)[0]
                ruta = f"/lab/exportaciones/{DOMINIO_POR_PREFIJO[prefijo]}/sana"
                resultados[(capacidad, "sana")] = self.caso(
                    motor, cfg, almacen, capacidad, ruta, esperado, unidad,
                )
            self.assertTrue(Bitacora(cfg.datos / "auditoria.jsonl").verificar())
        return resultados

    def test_infraestructura(self):
        self.verificar(
            {
                "infra.inventario": ("ok", None),
                "infra.servicios": ("hallazgo", "INF-01"),
                "infra.dns": ("hallazgo", "INF-02"),
                "infra.configuracion": ("hallazgo", "INF-03"),
                "infra.acceso": ("hallazgo", "INF-04"),
            },
            {
                "infra.inventario": ("ok", None),
                "infra.servicios": ("sin_hallazgo", None),
                "infra.dns": ("sin_hallazgo", None),
                "infra.configuracion": ("sin_hallazgo", None),
                "infra.acceso": ("sin_hallazgo", None),
            },
        )

    def test_nube(self):
        self.verificar(
            {
                "nube.inventario": ("ok", None),
                "nube.iam": ("hallazgo", "IAM-01"),
                "nube.exposicion": ("hallazgo", "CLD-01"),
                "nube.configuracion": ("hallazgo", "CLD-01"),
                "nube.auditoria": ("hallazgo", "OBS-01"),
            },
            {
                "nube.inventario": ("ok", None),
                "nube.iam": ("sin_hallazgo", None),
                "nube.exposicion": ("sin_hallazgo", None),
                "nube.configuracion": ("sin_hallazgo", None),
                "nube.auditoria": ("sin_hallazgo", None),
            },
        )

    def test_identidad(self):
        self.verificar(
            {
                "identidad.inventario": ("ok", None),
                "identidad.mfa": ("hallazgo", "IAM-01"),
                "identidad.ciclo": ("hallazgo", "IAM-01"),
                "identidad.flujos": ("hallazgo", "INT-01"),
                "identidad.permisos": ("hallazgo", "IAM-01"),
            },
            {
                "identidad.inventario": ("ok", None),
                "identidad.mfa": ("sin_hallazgo", None),
                "identidad.ciclo": ("sin_hallazgo", None),
                "identidad.flujos": ("sin_hallazgo", None),
                "identidad.permisos": ("sin_hallazgo", None),
            },
        )

    def test_codigo(self):
        resultados = self.verificar(
            {
                "codigo.estatico": ("hallazgo", "CI-01"),
                "codigo.secretos": ("hallazgo", "CI-01"),
                "codigo.dependencias": ("hallazgo", "DEP-01"),
                "codigo.iac": ("hallazgo", "CI-01"),
                "codigo.cadena": ("hallazgo", "CI-01"),
            },
            {
                "codigo.estatico": ("sin_hallazgo", None),
                "codigo.secretos": ("sin_hallazgo", None),
                "codigo.dependencias": ("sin_hallazgo", None),
                "codigo.iac": ("sin_hallazgo", None),
                "codigo.cadena": ("sin_hallazgo", None),
            },
        )
        estatico = resultados[("codigo.estatico", "vulnerable")]
        self.assertEqual(3, estatico["coincidencias"].__len__())
        secretos = resultados[("codigo.secretos", "vulnerable")]
        texto = json.dumps(secretos, ensure_ascii=False)
        self.assertNotIn("lab-" + "falso-001", texto)
        self.assertEqual(1, len(secretos["referencias"]))
        self.assertEqual("src/app.py", secretos["referencias"][0]["ruta"])
        self.assertEqual(16, len(secretos["referencias"][0]["huella"]))
        dependencias = resultados[("codigo.dependencias", "vulnerable")]
        self.assertEqual("1.2.4", dependencias["afectadas"][0]["corregido_en"])

    def test_datos(self):
        resultados = self.verificar(
            {
                "datos.mapa": ("hallazgo", "DATA-01"),
                "datos.exposicion": ("hallazgo", "DATA-01"),
                "datos.cifrado": ("hallazgo", "DATA-01"),
                "datos.respaldo": ("hallazgo", "REC-01"),
                "datos.ciclo": ("hallazgo", "DATA-01"),
            },
            {
                "datos.mapa": ("ok", None),
                "datos.exposicion": ("sin_hallazgo", None),
                "datos.cifrado": ("sin_hallazgo", None),
                "datos.respaldo": ("sin_hallazgo", None),
                "datos.ciclo": ("sin_hallazgo", None),
            },
        )
        mapa = resultados[("datos.mapa", "vulnerable")]
        self.assertTrue(any("flujo 1" in p for p in mapa["problemas"]))

    def test_pentest(self):
        self.verificar(
            {
                "pentest.acta": ("hallazgo", "IR-01"),
                "pentest.plan": ("hallazgo", "IR-01"),
                "pentest.ejecutar": ("hallazgo", "IR-01"),
                "pentest.parada": ("hallazgo", "IR-01"),
                "pentest.informe": ("hallazgo", "IR-01"),
            },
            {
                "pentest.acta": ("ok", None),
                "pentest.plan": ("ok", None),
                "pentest.ejecutar": ("ok", None),
                "pentest.parada": ("ok", None),
                "pentest.informe": ("ok", None),
            },
        )

    def test_vulnerabilidades(self):
        resultados = self.verificar(
            {
                "vuln.ingesta": ("ok", None),
                "vuln.correlacion": ("hallazgo", "OBS-01"),
                "vuln.severidad": ("hallazgo", "OBS-01"),
                "vuln.seguimiento": ("hallazgo", "OBS-01"),
                "vuln.metricas": ("ok", None),
            },
            {
                "vuln.ingesta": ("ok", None),
                "vuln.correlacion": ("sin_hallazgo", None),
                "vuln.severidad": ("ok", None),
                "vuln.seguimiento": ("sin_hallazgo", None),
                "vuln.metricas": ("ok", None),
            },
        )
        metricas = resultados[("vuln.metricas", "vulnerable")]
        self.assertEqual(38.5, metricas["cobertura_pct"])
        self.assertEqual(10.0, metricas["tasa_falsos_positivos_pct"])
        ingesta = resultados[("vuln.ingesta", "vulnerable")]
        self.assertEqual(1, ingesta["duplicados"])
        self.assertEqual(3, ingesta["unicos"])

    def test_agentes(self):
        self.verificar(
            {
                "agentes.orquestar": ("hallazgo", "AI-01"),
                "agentes.especialista": ("hallazgo", "AI-01"),
                "agentes.revisar": ("hallazgo", "AI-01"),
                "agentes.guardian": ("hallazgo", "AI-01"),
                "agentes.evaluar": ("hallazgo", "AI-01"),
            },
            {
                "agentes.orquestar": ("ok", None),
                "agentes.especialista": ("ok", None),
                "agentes.revisar": ("ok", None),
                "agentes.guardian": ("sin_hallazgo", None),
                "agentes.evaluar": ("ok", None),
            },
        )

    def test_ia(self):
        self.verificar(
            {
                "ia.inventario": ("ok", None),
                "ia.permisos": ("hallazgo", "AI-01"),
                "ia.inyeccion": ("hallazgo", "AI-01"),
                "ia.fuga": ("hallazgo", "AI-01"),
                "ia.auditoria": ("hallazgo", "AI-01"),
            },
            {
                "ia.inventario": ("ok", None),
                "ia.permisos": ("sin_hallazgo", None),
                "ia.inyeccion": ("sin_hallazgo", None),
                "ia.fuga": ("sin_hallazgo", None),
                "ia.auditoria": ("sin_hallazgo", None),
            },
        )

    def test_deteccion_purple(self):
        with iniciar("expediente") as expediente:
            cfg, _ = self.archivo(expediente=expediente)
            motor = Motor(cfg)
            almacen = AlmacenEvidencia(cfg.datos / "evidencia")

            vulnerable = motor.ejecutar(
                Solicitud("lab-expediente", "lab.deteccion",
                          correlacion="cor-purple-vuln"),
                ahora=T0,
            )
            self.assertTrue(vulnerable.permitido, vulnerable.motivo)
            self.assertEqual("hallazgo", vulnerable.resultado.estado)
            self.assertEqual("OBS-01", vulnerable.resultado.hallazgos[0].unidad)
            metricas = vulnerable.resultado.metricas
            self.assertEqual(4, metricas["ataques"])
            self.assertEqual(2, metricas["detectados"])
            self.assertEqual(1, metricas["con_caso"])
            self.assertEqual(50.0, metricas["cobertura_deteccion_porcentaje"])
            self.assertEqual(25.0, metricas["cobertura_caso_porcentaje"])
            self.assertEqual(3.5, metricas["latencia_media_segundos"])
            self.assertEqual(3, metricas["brechas"])
            datos = almacen.leer(vulnerable.evidencia[0])["datos"]
            self.assertEqual(
                ["sin_caso: red-002", "sin_alerta: red-003",
                 "sin_telemetria: red-004"],
                datos["brechas"],
            )
            self.assertEqual(1, datos["peticiones"])

            sana = motor.ejecutar(
                Solicitud("lab-expediente", "lab.deteccion",
                          {"ruta": "/lab/exportaciones/purple/sana"},
                          correlacion="cor-purple-sana"),
                ahora=T0,
            )
            self.assertTrue(sana.permitido, sana.motivo)
            self.assertEqual("sin_hallazgo", sana.resultado.estado)
            self.assertEqual((), sana.resultado.hallazgos)
            self.assertEqual(100.0, sana.resultado.metricas["cobertura_deteccion_porcentaje"])
            self.assertEqual(100.0, sana.resultado.metricas["cobertura_caso_porcentaje"])
            self.assertEqual(2.0, sana.resultado.metricas["latencia_media_segundos"])
            self.assertEqual([], almacen.leer(sana.evidencia[0])["datos"]["brechas"])
            self.assertTrue(Bitacora(cfg.datos / "auditoria.jsonl").verificar())

    def test_fuente_ausente_allowlist_y_parada(self):
        cerrado = SimpleNamespace(puerto=puerto_libre())
        cfg, _ = self.archivo(expediente=cerrado)
        motor = Motor(cfg)
        almacen = AlmacenEvidencia(cfg.datos / "evidencia")

        ausente = motor.ejecutar(
            Solicitud("lab-expediente", "nube.exposicion",
                      correlacion="cor-expediente-ausente"),
            ahora=T0,
        )
        self.assertTrue(ausente.permitido, ausente.motivo)
        self.assertEqual("sin_datos", ausente.resultado.estado)
        self.assertEqual((), ausente.resultado.hallazgos)
        self.assertTrue(almacen.verificar(ausente.evidencia[0]))
        self.assertIn("error", almacen.leer(ausente.evidencia[0])["datos"])

        for ruta, texto in (
            ("/lab/exportaciones/otro", "allowlist"),
            ("/lab/exportaciones/nube/../ia", "inválida"),
        ):
            with self.subTest(ruta=ruta):
                bloqueado = motor.ejecutar(
                    Solicitud("lab-expediente", "nube.exposicion", {"ruta": ruta},
                              correlacion="cor-expediente-ruta"),
                    ahora=T0,
                )
                self.assertFalse(bloqueado.permitido)
                self.assertIn(texto, bloqueado.motivo)
                self.assertEqual((), bloqueado.evidencia)

        Parada(cfg.datos).activar(operador="white", utc=T0)
        detenido = motor.ejecutar(
            Solicitud("lab-expediente", "datos.cifrado",
                      correlacion="cor-expediente-parada"),
            ahora=T0,
        )
        self.assertFalse(detenido.permitido)
        self.assertIn("Parada activa", detenido.motivo)
        self.assertEqual((), detenido.evidencia)
        self.assertTrue(Bitacora(cfg.datos / "auditoria.jsonl").verificar())

    def test_cli_expediente_con_aprobacion(self):
        with iniciar("expediente") as expediente:
            cfg, ruta = self.archivo(expediente=expediente)
            salida = io.StringIO()
            with redirect_stdout(salida):
                codigo = cli.main([
                    "ejecutar", "--config", str(ruta), "--activo", "lab-expediente",
                    "--capacidad", "identidad.flujos",
                    "--aprobacion", "identidad.flujos", "--aprobador", "white",
                    "--ahora", "2026-12-21T12:00:00Z",
                    "--correlacion", "cor-cli-expediente",
                ])
            self.assertEqual(0, codigo, salida.getvalue())
            cuerpo = json.loads(salida.getvalue())
            self.assertTrue(cuerpo["permitido"])
            self.assertEqual("hallazgo", cuerpo["resultado"]["estado"])
            self.assertEqual("INT-01", cuerpo["resultado"]["hallazgos"][0]["unidad"])
            self.assertTrue(AlmacenEvidencia(cfg.datos / "evidencia").verificar(
                cuerpo["evidencia"][0]
            ))

            denegado = io.StringIO()
            with redirect_stdout(denegado):
                codigo = cli.main([
                    "ejecutar", "--config", str(ruta), "--activo", "lab-expediente",
                    "--capacidad", "identidad.flujos",
                    "--ahora", "2026-12-21T12:00:00Z",
                    "--correlacion", "cor-cli-expediente-sin",
                ])
            self.assertEqual(2, codigo, denegado.getvalue())
            self.assertFalse(json.loads(denegado.getvalue())["permitido"])
            self.assertTrue(Bitacora(cfg.datos / "auditoria.jsonl").verificar())

    def test_expediente_indice_y_dominios(self):
        with iniciar("expediente") as expediente:
            import http.client

            conexion = http.client.HTTPConnection(expediente.host, expediente.puerto, timeout=5)
            try:
                conexion.request("GET", "/lab/exportaciones")
                respuesta = conexion.getresponse()
                cuerpo = json.loads(respuesta.read().decode("utf-8"))
            finally:
                conexion.close()
            self.assertEqual(200, respuesta.status)
            self.assertEqual(set(DOMINIO_POR_PREFIJO.values()), set(cuerpo["dominios"]))
            self.assertEqual(1, cuerpo["version"])


if __name__ == "__main__":
    unittest.main()
