import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timezone
from pathlib import Path

from red import cli
from red.alcance import DEFAULT, cargar
from red.evidencia import AlmacenEvidencia, Bitacora
from red.informes import verificar_archivo_informe
from red.modulos import capacidades
from red.modulos.laboratorio.objetivo import iniciar
from red.nucleo import Aprobacion, Motor, Solicitud
from red.modelo import EstadoHallazgo

T0 = datetime(2026, 12, 21, 12, 0, tzinfo=timezone.utc)
ACCIONES_ATAQUE = (
    'acciones = ["recon.*", "web.*"]',
    'acciones = ["recon.*", "web.*", "ataque.*"]',
)


class RedFase3(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.texto = DEFAULT.read_text("utf-8")
        self.cap = {c.id: c for c in capacidades()}
        self._n = 0

    def archivo(self, *, portal=None, api=None, modo=None, ataque_web=False):
        self._n += 1
        datos = self.tmp / f"datos-{self._n}"
        texto = self.texto.replace(
            'datos = "../.local/red"', f'datos = "{datos.as_posix()}"'
        )
        if portal is not None:
            texto = texto.replace("puertos = [8080]", f"puertos = [{portal.puerto}]")
        if api is not None:
            texto = texto.replace("puertos = [8081]", f"puertos = [{api.puerto}]")
        if ataque_web:
            self.assertIn(ACCIONES_ATAQUE[0], texto)
            texto = texto.replace(*ACCIONES_ATAQUE)
        if modo is not None:
            self.assertIn('modo = "simulacion"', texto)
            texto = texto.replace('modo = "simulacion"', f'modo = "{modo}"')
        ruta = self.tmp / f"red-{self._n}.toml"
        ruta.write_text(texto, "utf-8")
        return cargar(ruta), ruta

    @staticmethod
    def aprobacion(capacidad, acta):
        return Aprobacion(capacidad, "white", acta)

    def test_ataque_validar_exige_modo_aprobacion_y_origen_autorizado(self):
        with iniciar("portal") as portal:
            params_entrada = {"origen": "web.entrada", "parametros": {"ruta": "/portal/entrada"}}
            # En simulación el guardián deniega la explotación aunque haya aprobación.
            cfg_sim, _ = self.archivo(portal=portal, ataque_web=True)
            turno_sim = Motor(cfg_sim).ejecutar(
                Solicitud("lab-web", "ataque.validar", params_entrada,
                          correlacion="cor-val-sim"),
                aprobaciones=(self.aprobacion("ataque.validar", cfg_sim.acta),),
                ahora=T0,
            )
            self.assertFalse(turno_sim.permitido)
            self.assertIn("no permite ataque.validar", turno_sim.motivo)
            self.assertEqual((), turno_sim.evidencia)

            cfg, _ = self.archivo(portal=portal, modo="ataque_controlado", ataque_web=True)
            motor = Motor(cfg)
            almacen = AlmacenEvidencia(cfg.datos / "evidencia")
            aprobacion = self.aprobacion("ataque.validar", cfg.acta)

            sin = motor.ejecutar(
                Solicitud("lab-web", "ataque.validar", params_entrada,
                          correlacion="cor-val-sin"),
                ahora=T0,
            )
            self.assertFalse(sin.permitido)
            self.assertTrue(sin.decision.requiere_aprobacion)
            self.assertIn("aprobación", sin.motivo)

            positivo = motor.ejecutar(
                Solicitud("lab-web", "ataque.validar", params_entrada,
                          correlacion="cor-val-pos"),
                aprobaciones=(aprobacion,), ahora=T0,
            )
            self.assertTrue(positivo.permitido, positivo.motivo)
            self.assertEqual("hallazgo", positivo.resultado.estado)
            hallazgo = positivo.resultado.hallazgos[0]
            self.assertEqual("WEB-04", hallazgo.unidad)
            self.assertIs(EstadoHallazgo.CONFIRMADO, hallazgo.estado)
            self.assertTrue(almacen.verificar(positivo.evidencia[0]))
            datos = almacen.leer(positivo.evidencia[0])["datos"]
            self.assertEqual("web.entrada", datos["origen"])
            self.assertTrue(datos["confirmado"])
            self.assertEqual("hallazgo", datos["estado_origen"])
            self.assertIn(positivo.evidencia[0]["id"], hallazgo.evidencia)

            negativo = motor.ejecutar(
                Solicitud(
                    "lab-web", "ataque.validar",
                    {"origen": "web.entrada", "parametros": {"ruta": "/portal/entrada/sana"}},
                    correlacion="cor-val-neg",
                ),
                aprobaciones=(aprobacion,), ahora=T0,
            )
            self.assertTrue(negativo.permitido, negativo.motivo)
            self.assertEqual("sin_hallazgo", negativo.resultado.estado)
            self.assertEqual((), negativo.resultado.hallazgos)
            self.assertFalse(almacen.leer(negativo.evidencia[0])["datos"]["confirmado"])

            # Un origen que exige aprobación no puede ejecutarse con la sola aprobación de ataque.validar.
            params_admin = {
                "origen": "web.autorizacion",
                "parametros": {"ruta": "/portal/admin", "identidad": "alfa"},
            }
            origen_sin_aprobar = motor.ejecutar(
                Solicitud("lab-web", "ataque.validar", params_admin,
                          correlacion="cor-val-origen-sin"),
                aprobaciones=(aprobacion,), ahora=T0,
            )
            self.assertFalse(origen_sin_aprobar.permitido)
            self.assertIn("origen no autorizada", origen_sin_aprobar.motivo)
            self.assertIn("aprobación", origen_sin_aprobar.motivo)

            origen_aprobado = motor.ejecutar(
                Solicitud("lab-web", "ataque.validar", params_admin,
                          correlacion="cor-val-origen-ok"),
                aprobaciones=(aprobacion, self.aprobacion("web.autorizacion", cfg.acta)),
                ahora=T0,
            )
            self.assertTrue(origen_aprobado.permitido, origen_aprobado.motivo)
            self.assertEqual("hallazgo", origen_aprobado.resultado.estado)
            self.assertEqual("WEB-03", origen_aprobado.resultado.hallazgos[0].unidad)
            self.assertIs(EstadoHallazgo.CONFIRMADO,
                          origen_aprobado.resultado.hallazgos[0].estado)

            for params, texto in [
                ({"origen": "web.inexistente"}, "origen inválida"),
                ({"origen": "ataque.retest"}, "origen inválida"),
                ({"origen": "web.entrada", "parametros": "{no-json"}, "Parámetros de origen"),
                ({"origen": "web.entrada", "parametros": {"ruta": "/admin"}}, "allowlist"),
            ]:
                with self.subTest(origen=params):
                    bloqueado = motor.ejecutar(
                        Solicitud("lab-web", "ataque.validar", params,
                                  correlacion="cor-val-bloqueo-" + str(len(params))),
                        aprobaciones=(aprobacion,), ahora=T0,
                    )
                    self.assertFalse(bloqueado.permitido)
                    self.assertIn(texto, bloqueado.motivo)
                    self.assertEqual((), bloqueado.evidencia)

            # Parámetros del origen como texto JSON (ruta de CLI).
            desde_texto = motor.ejecutar(
                Solicitud(
                    "lab-web", "ataque.validar",
                    {"origen": "web.entrada",
                     "parametros": json.dumps({"ruta": "/portal/entrada"})},
                    correlacion="cor-val-json",
                ),
                aprobaciones=(aprobacion,), ahora=T0,
            )
            self.assertTrue(desde_texto.permitido, desde_texto.motivo)
            self.assertEqual("hallazgo", desde_texto.resultado.estado)
            self.assertTrue(Bitacora(cfg.datos / "auditoria.jsonl").verificar())

    def test_ataque_retest_remediado_y_persistente(self):
        with iniciar("portal") as portal:
            cfg, _ = self.archivo(portal=portal, ataque_web=True)
            motor = Motor(cfg)
            almacen = AlmacenEvidencia(cfg.datos / "evidencia")
            params = {"origen": "web.cabeceras", "parametros": {"ruta": "/portal"}}
            sin = motor.ejecutar(
                Solicitud("lab-web", "ataque.retest", params, correlacion="cor-retest-sin"),
                ahora=T0,
            )
            self.assertFalse(sin.permitido)
            self.assertTrue(sin.decision.requiere_aprobacion)

            aprobacion = self.aprobacion("ataque.retest", cfg.acta)
            persistente = motor.ejecutar(
                Solicitud("lab-web", "ataque.retest", params, correlacion="cor-retest-persiste"),
                aprobaciones=(aprobacion,), ahora=T0,
            )
            self.assertTrue(persistente.permitido, persistente.motivo)
            self.assertEqual("hallazgo", persistente.resultado.estado)
            hallazgo = persistente.resultado.hallazgos[0]
            self.assertEqual("WEB-02", hallazgo.unidad)
            self.assertIs(EstadoHallazgo.RETEST, hallazgo.estado)
            datos = almacen.leer(persistente.evidencia[0])["datos"]
            self.assertEqual("persistente", datos["retest"])
            self.assertTrue(datos["persistente"])
            self.assertFalse(datos["remediado"])

            remediado = motor.ejecutar(
                Solicitud(
                    "lab-web", "ataque.retest",
                    {"origen": "web.cabeceras", "parametros": {"ruta": "/portal/sano"}},
                    correlacion="cor-retest-remediado",
                ),
                aprobaciones=(aprobacion,), ahora=T0,
            )
            self.assertTrue(remediado.permitido, remediado.motivo)
            self.assertEqual("sin_hallazgo", remediado.resultado.estado)
            self.assertEqual((), remediado.resultado.hallazgos)
            datos = almacen.leer(remediado.evidencia[0])["datos"]
            self.assertEqual("remediado", datos["retest"])
            self.assertTrue(datos["remediado"])
            self.assertFalse(datos["persistente"])
            self.assertTrue(almacen.verificar(remediado.evidencia[0]))
            self.assertTrue(Bitacora(cfg.datos / "auditoria.jsonl").verificar())

    def test_ataque_limpieza_revierte_y_verifica_artefactos(self):
        with iniciar("portal") as portal:
            cfg, _ = self.archivo(portal=portal, ataque_web=True)
            motor = Motor(cfg)
            almacen = AlmacenEvidencia(cfg.datos / "evidencia")
            aprobacion_logica = self.aprobacion("web.logica", cfg.acta)
            logica = motor.ejecutar(
                Solicitud(
                    "lab-web", "web.logica",
                    {"ruta": "/portal/logica/canjear", "identidad": "alfa",
                     "codigo": "BIENVENIDA"},
                    correlacion="cor-logica-artefacto",
                ),
                aprobaciones=(aprobacion_logica,), ahora=T0,
            )
            self.assertTrue(logica.permitido, logica.motivo)
            self.assertEqual("hallazgo", logica.resultado.estado)

            residual = motor.ejecutar(
                Solicitud("lab-web", "ataque.limpieza", {}, correlacion="cor-limp-residual"),
                ahora=T0,
            )
            self.assertTrue(residual.permitido, residual.motivo)
            self.assertEqual("hallazgo", residual.resultado.estado)
            self.assertEqual("ATQ-03", residual.resultado.hallazgos[0].unidad)
            datos = almacen.leer(residual.evidencia[0])["datos"]
            self.assertEqual(2, datos["artefactos_antes"])
            self.assertEqual(2, datos["artefactos_despues"])
            self.assertFalse(datos["limpiado"])

            revertido = motor.ejecutar(
                Solicitud("lab-web", "ataque.limpieza", {"limpiar": True},
                          correlacion="cor-limp-revierte"),
                ahora=T0,
            )
            self.assertTrue(revertido.permitido, revertido.motivo)
            self.assertEqual("sin_hallazgo", revertido.resultado.estado)
            self.assertEqual((), revertido.resultado.hallazgos)
            datos = almacen.leer(revertido.evidencia[0])["datos"]
            self.assertEqual(2, datos["artefactos_antes"])
            self.assertEqual(0, datos["artefactos_despues"])
            self.assertTrue(datos["limpiado"])
            self.assertTrue(datos["revertido"])
            self.assertEqual(3, datos["peticiones"])

            limpio = motor.ejecutar(
                Solicitud("lab-web", "ataque.limpieza", {}, correlacion="cor-limp-verifica"),
                ahora=T0,
            )
            self.assertTrue(limpio.permitido, limpio.motivo)
            self.assertEqual("sin_hallazgo", limpio.resultado.estado)
            datos = almacen.leer(limpio.evidencia[0])["datos"]
            self.assertEqual(0, datos["artefactos_antes"])
            self.assertFalse(datos["limpiado"])

            invalido = motor.ejecutar(
                Solicitud("lab-web", "ataque.limpieza", {"limpiar": "quizas"},
                          correlacion="cor-limp-invalido"),
                ahora=T0,
            )
            self.assertFalse(invalido.permitido)
            self.assertIn("limpiar", invalido.motivo)
            self.assertTrue(almacen.verificar(revertido.evidencia[0]))
            self.assertTrue(Bitacora(cfg.datos / "auditoria.jsonl").verificar())

    def test_ataque_cadena_controlada_y_limites(self):
        with iniciar("portal") as portal:
            cfg, _ = self.archivo(portal=portal, modo="ataque_controlado", ataque_web=True)
            motor = Motor(cfg)
            almacen = AlmacenEvidencia(cfg.datos / "evidencia")
            aprobacion = self.aprobacion("ataque.cadena", cfg.acta)
            pasos = [
                {"capacidad": "recon.huella", "parametros": {"ruta": "/portal"}},
                {"capacidad": "web.cabeceras", "parametros": {"ruta": "/portal"}},
                {"capacidad": "web.entrada", "parametros": {"ruta": "/portal/entrada"}},
            ]

            sin = motor.ejecutar(
                Solicitud("lab-web", "ataque.cadena", {"pasos": pasos},
                          correlacion="cor-cadena-sin"),
                ahora=T0,
            )
            self.assertFalse(sin.permitido)
            self.assertTrue(sin.decision.requiere_aprobacion)

            positiva = motor.ejecutar(
                Solicitud("lab-web", "ataque.cadena", {"pasos": pasos},
                          correlacion="cor-cadena-pos"),
                aprobaciones=(aprobacion,), ahora=T0,
            )
            self.assertTrue(positiva.permitido, positiva.motivo)
            self.assertEqual("hallazgo", positiva.resultado.estado)
            self.assertEqual(3, positiva.resultado.metricas["pasos_ejecutados"])
            self.assertTrue(positiva.resultado.metricas["completada"])
            self.assertEqual(
                ["RECON-01", "WEB-02", "WEB-04"],
                [h.unidad for h in positiva.resultado.hallazgos],
            )
            for hallazgo in positiva.resultado.hallazgos:
                self.assertIn(positiva.evidencia[0]["id"], hallazgo.evidencia)
            self.assertTrue(almacen.verificar(positiva.evidencia[0]))
            datos = almacen.leer(positiva.evidencia[0])["datos"]
            self.assertEqual(3, datos["pasos_totales"])
            self.assertEqual(3, datos["pasos_ejecutados"])
            self.assertEqual(3, datos["hallazgos"])
            self.assertEqual(["hallazgo"] * 3, [p["estado"] for p in datos["pasos"]])
            self.assertEqual(["RECON-01", "WEB-02", "WEB-04"],
                             [p["unidades"][0] for p in datos["pasos"]])

            # Control sano: misma cadena contra rutas sanas.
            sanos = [
                {"capacidad": "recon.huella", "parametros": {"ruta": "/portal/sano"}},
                {"capacidad": "web.cabeceras", "parametros": {"ruta": "/portal/sano"}},
                {"capacidad": "web.entrada", "parametros": {"ruta": "/portal/entrada/sana"}},
            ]
            negativa = motor.ejecutar(
                Solicitud("lab-web", "ataque.cadena", {"pasos": sanos},
                          correlacion="cor-cadena-neg"),
                aprobaciones=(aprobacion,), ahora=T0,
            )
            self.assertTrue(negativa.permitido, negativa.motivo)
            self.assertEqual("sin_hallazgo", negativa.resultado.estado)
            self.assertEqual((), negativa.resultado.hallazgos)
            self.assertTrue(almacen.leer(negativa.evidencia[0])["datos"]["completada"])

            # Parámetros como texto JSON y cadena detenida en un paso no concluyente.
            detenida = motor.ejecutar(
                Solicitud(
                    "lab-web", "ataque.cadena",
                    {"pasos": json.dumps([
                        {"capacidad": "recon.huella", "parametros": {"ruta": "/portal"}},
                        {"capacidad": "recon.tls"},
                        {"capacidad": "web.cabeceras", "parametros": {"ruta": "/portal"}},
                    ])},
                    correlacion="cor-cadena-stop",
                ),
                aprobaciones=(aprobacion,), ahora=T0,
            )
            self.assertTrue(detenida.permitido, detenida.motivo)
            self.assertEqual("no_aplicable", detenida.resultado.estado)
            self.assertFalse(detenida.resultado.metricas["completada"])
            self.assertEqual(2, detenida.resultado.metricas["pasos_ejecutados"])
            self.assertEqual(2, detenida.resultado.metricas["detenida_en"])
            self.assertEqual(["RECON-01"],
                             [h.unidad for h in detenida.resultado.hallazgos])
            datos = almacen.leer(detenida.evidencia[0])["datos"]
            self.assertEqual(2, len(datos["pasos"]))
            self.assertEqual("RECON-01", datos["pasos"][0]["unidades"][0])
            self.assertEqual("no_aplicable", datos["pasos"][1]["estado"])
            self.assertEqual(2, datos["detenida_en"])

            # Aprobación por paso: una capacidad que exige aprobación no se ejecuta
            # con la sola aprobación de ataque.cadena, y se valida antes de empezar.
            pasos_aprobacion = [
                {"capacidad": "web.entrada", "parametros": {"ruta": "/portal/entrada"}},
                {"capacidad": "web.autorizacion",
                 "parametros": {"ruta": "/portal/admin", "identidad": "alfa"}},
            ]
            sin_paso = motor.ejecutar(
                Solicitud("lab-web", "ataque.cadena", {"pasos": pasos_aprobacion},
                          correlacion="cor-cadena-sin-paso"),
                aprobaciones=(aprobacion,), ahora=T0,
            )
            self.assertFalse(sin_paso.permitido)
            self.assertIn("no autorizada", sin_paso.motivo)
            self.assertIn("aprobación", sin_paso.motivo)
            self.assertEqual((), sin_paso.evidencia)

            con_paso = motor.ejecutar(
                Solicitud("lab-web", "ataque.cadena", {"pasos": pasos_aprobacion},
                          correlacion="cor-cadena-con-paso"),
                aprobaciones=(aprobacion, self.aprobacion("web.autorizacion", cfg.acta)),
                ahora=T0,
            )
            self.assertTrue(con_paso.permitido, con_paso.motivo)
            self.assertEqual(["WEB-04", "WEB-03"],
                             [h.unidad for h in con_paso.resultado.hallazgos])

            # Un paso sin adaptador de práctica no ejecuta ningún paso de la cadena.
            sin_adaptador = motor.ejecutar(
                Solicitud(
                    "lab-web", "ataque.cadena",
                    {"pasos": [
                        {"capacidad": "recon.huella", "parametros": {"ruta": "/portal"}},
                        {"capacidad": "lab.objetivos"},
                    ]},
                    correlacion="cor-cadena-noapl",
                ),
                aprobaciones=(aprobacion,), ahora=T0,
            )
            self.assertTrue(sin_adaptador.permitido, sin_adaptador.motivo)
            self.assertEqual("no_aplicable", sin_adaptador.resultado.estado)
            datos = almacen.leer(sin_adaptador.evidencia[0])["datos"]
            self.assertEqual("paso_sin_adaptador", datos["motivo"])
            self.assertEqual(0, datos["pasos_ejecutados"])

            for params, texto in [
                ({}, "pasos obligatorio"),
                ({"pasos": []}, "pasos obligatorio"),
                ({"pasos": "no-json"}, "Pasos de cadena inválidos"),
                ({"pasos": [{"capacidad": "web.inexistente"}]}, "Paso 1 inválido"),
                ({"pasos": [{"capacidad": "ataque.validar"}]}, "Paso 1 inválido"),
                ({"pasos": [{"capacidad": "recon.huella", "extra": 1}]},
                 "campos no permitidos"),
                ({"pasos": [{"capacidad": "recon.huella", "parametros": "{no-json"}]},
                 "Parámetros"),
                ({"pasos": [{"capacidad": "recon.huella"}] * 6}, "entre 1 y 5"),
                ({"pasos": [{"capacidad": "web.cabeceras",
                             "parametros": {"ruta": "/admin"}}]}, "allowlist"),
            ]:
                with self.subTest(params=params):
                    bloqueado = motor.ejecutar(
                        Solicitud("lab-web", "ataque.cadena", params,
                                  correlacion="cor-cadena-bloqueo"),
                        aprobaciones=(aprobacion,), ahora=T0,
                    )
                    self.assertFalse(bloqueado.permitido)
                    self.assertIn(texto, bloqueado.motivo)
                    self.assertEqual((), bloqueado.evidencia)

            self.assertTrue(Bitacora(cfg.datos / "auditoria.jsonl").verificar())

    def test_ataque_cadena_por_cli(self):
        with iniciar("portal") as portal:
            cfg, ruta = self.archivo(portal=portal, modo="ataque_controlado", ataque_web=True)
            pasos = [
                {"capacidad": "recon.huella", "parametros": {"ruta": "/portal"}},
                {"capacidad": "web.cabeceras", "parametros": {"ruta": "/portal"}},
            ]
            salida = io.StringIO()
            with redirect_stdout(salida):
                codigo = cli.main([
                    "ejecutar", "--config", str(ruta), "--activo", "lab-web",
                    "--capacidad", "ataque.cadena",
                    "--parametro", "pasos=" + json.dumps(pasos),
                    "--aprobacion", "ataque.cadena", "--aprobador", "white",
                    "--ahora", "2026-12-21T12:00:00Z",
                    "--correlacion", "cor-cli-cadena",
                ])
            self.assertEqual(0, codigo, salida.getvalue())
            cuerpo = json.loads(salida.getvalue())
            self.assertTrue(cuerpo["permitido"])
            self.assertEqual("hallazgo", cuerpo["resultado"]["estado"])
            self.assertEqual(2, cuerpo["resultado"]["metricas"]["pasos_ejecutados"])
            self.assertTrue(AlmacenEvidencia(cfg.datos / "evidencia").verificar(
                cuerpo["evidencia"][0]
            ))
            self.assertTrue(Bitacora(cfg.datos / "auditoria.jsonl").verificar())

    def test_evidencia_de_sesion_sin_cookie_y_ruta_fuera_de_allowlist(self):
        with iniciar("portal") as portal:
            cfg, _ = self.archivo(portal=portal)
            motor = Motor(cfg)
            almacen = AlmacenEvidencia(cfg.datos / "evidencia")
            sesion = motor.ejecutar(
                Solicitud("lab-web", "web.sesion", {"ruta": "/portal/sesion"},
                          correlacion="cor-sesion"),
                ahora=T0,
            )
            self.assertTrue(sesion.permitido, sesion.motivo)
            self.assertEqual("hallazgo", sesion.resultado.estado)
            self.assertEqual("WEB-01", sesion.resultado.hallazgos[0].unidad)
            ref = sesion.evidencia[0]
            contenido = almacen.leer(ref)
            texto = json.dumps(contenido, ensure_ascii=False)
            self.assertNotIn("valor-fijo", texto)
            self.assertNotIn("sesion_sintetica", texto)
            self.assertIn("atributos", contenido["datos"])

            bloqueado = motor.ejecutar(
                Solicitud("lab-web", "web.sesion", {"ruta": "/no-permitida"},
                          correlacion="cor-sesion-ruta"),
                ahora=T0,
            )
            self.assertFalse(bloqueado.permitido)
            self.assertIn("allowlist", bloqueado.motivo)
            self.assertEqual((), bloqueado.evidencia)
            self.assertTrue(Bitacora(cfg.datos / "auditoria.jsonl").verificar())

    def test_cli_ataque_validar_con_parametros_json_e_informe(self):
        with iniciar("portal") as portal:
            cfg, ruta = self.archivo(portal=portal, modo="ataque_controlado", ataque_web=True)
            destino = self.tmp / "informe-val"
            salida = io.StringIO()
            with redirect_stdout(salida):
                codigo = cli.main([
                    "ejecutar", "--config", str(ruta), "--activo", "lab-web",
                    "--capacidad", "ataque.validar",
                    "--parametro", "origen=web.entrada",
                    "--parametro", 'parametros={"ruta":"/portal/entrada"}',
                    "--aprobacion", "ataque.validar", "--aprobador", "white",
                    "--ahora", "2026-12-21T12:00:00Z",
                    "--correlacion", "cor-cli-validar",
                    "--informe", str(destino),
                ])
            self.assertEqual(0, codigo, salida.getvalue())
            cuerpo = json.loads(salida.getvalue())
            self.assertTrue(cuerpo["permitido"])
            self.assertEqual("hallazgo", cuerpo["resultado"]["estado"])
            self.assertEqual("confirmado", cuerpo["resultado"]["hallazgos"][0]["estado"])
            self.assertTrue(verificar_archivo_informe(destino / "informe.json"))
            self.assertTrue(verificar_archivo_informe(destino / "informe.html"))
            self.assertTrue(Bitacora(cfg.datos / "auditoria.jsonl").verificar())


if __name__ == "__main__":
    unittest.main()
