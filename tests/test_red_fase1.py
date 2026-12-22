import io
import json
import socket
import tempfile
import threading
import time
import types
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path

from red import cli
from red.alcance import DEFAULT, cargar
from red.evidencia import AlmacenEvidencia, Bitacora
from red.informes import (
    cargar_informe,
    construir_informe,
    guardar_informe,
    html_informe,
    verificar_archivo_informe,
    verificar_informe,
)
from red.modelo import Resultado
from red.modulos import capacidades
from red.modulos.laboratorio.objetivo import iniciar
from red.modulos.laboratorio.verdad import cargar as cargar_verdad
from red.nucleo import (
    Aprobacion,
    Motor,
    Parada,
    Plan,
    Salida,
    Solicitud,
    Tarea,
)

T0 = datetime(2026, 12, 21, 12, 0, tzinfo=timezone.utc)


class RedFase1(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.texto = DEFAULT.read_text("utf-8")
        self.cap = {c.id: c for c in capacidades()}
        self._n = 0

    def archivo(self, *, portal=None, api=None, reemplazos=None):
        self._n += 1
        datos = self.tmp / f"datos-{self._n}"
        texto = self.texto.replace(
            'datos = "../.local/red"', f'datos = "{datos.as_posix()}"'
        )
        if portal is not None:
            texto = texto.replace("puertos = [8080]", f"puertos = [{portal.puerto}]")
        if api is not None:
            texto = texto.replace("puertos = [8081]", f"puertos = [{api.puerto}]")
        for viejo, nuevo in (reemplazos or {}).items():
            self.assertIn(viejo, texto)
            texto = texto.replace(viejo, nuevo)
        ruta = self.tmp / f"red-{self._n}.toml"
        ruta.write_text(texto, "utf-8")
        return cargar(ruta), ruta

    @staticmethod
    def parametros_api(caso):
        return dict(caso["parametros"])

    def test_lectura_y_control_negativo_con_evidencia_verificable(self):
        with iniciar("portal") as portal:
            cfg, _ = self.archivo(portal=portal)
            motor = Motor(cfg)
            evidencia = AlmacenEvidencia(cfg.datos / "evidencia")

            positivo = motor.ejecutar(
                Solicitud("lab-web", "web.cabeceras", {"ruta": "/portal"},
                          motivo="caso positivo de practica", correlacion="cor-portal-pos"),
                ahora=T0,
            )
            self.assertTrue(positivo.permitido, positivo.motivo)
            self.assertEqual("hallazgo", positivo.resultado.estado)
            self.assertEqual(1, len(positivo.resultado.hallazgos))
            hallazgo = positivo.resultado.hallazgos[0]
            self.assertEqual("WEB-02", hallazgo.unidad)
            self.assertEqual("web.cabeceras", self.cap["web.cabeceras"].id)
            self.assertEqual(1, len(positivo.evidencia))
            ref = positivo.evidencia[0]
            self.assertTrue(evidencia.verificar(ref))
            contenido = evidencia.leer(ref)
            self.assertIn("content-security-policy", contenido["datos"]["faltantes"])
            self.assertEqual(
                {"presente": True, "http_only": False, "secure": False, "same_site": ""},
                contenido["datos"]["sesion"],
            )
            self.assertNotIn("sesion_sintetica", json.dumps(contenido))
            self.assertIn(ref["id"], hallazgo.evidencia)

            negativo = motor.ejecutar(
                Solicitud("lab-web", "web.cabeceras", {"ruta": "/portal/sano"},
                          correlacion="cor-portal-neg"),
                ahora=T0,
            )
            self.assertTrue(negativo.permitido, negativo.motivo)
            self.assertEqual("sin_hallazgo", negativo.resultado.estado)
            self.assertEqual((), negativo.resultado.hallazgos)
            self.assertTrue(evidencia.verificar(negativo.evidencia[0]))
            self.assertEqual([], evidencia.leer(negativo.evidencia[0])["datos"]["faltantes"])

            bloqueado = motor.ejecutar(
                Solicitud("lab-web", "web.cabeceras", {"ruta": "/admin"},
                          correlacion="cor-portal-ruta"),
                ahora=T0,
            )
            self.assertFalse(bloqueado.permitido)
            self.assertIn("allowlist", bloqueado.motivo)
            self.assertEqual("bloqueado", bloqueado.resultado.estado)
            self.assertEqual((), bloqueado.evidencia)

            bitacora = Bitacora(cfg.datos / "auditoria.jsonl")
            self.assertTrue(bitacora.verificar())
            self.assertEqual(["hallazgo", "sin_hallazgo", "bloqueado"],
                             [e["estado"] for e in bitacora.eventos()])
            # El intento con ruta no permitida consumió cupo antes del adaptador.
            self.assertEqual(97, motor.restantes)

    def test_solicitud_y_correlacion_validas(self):
        solicitud = Solicitud("lab-web", "web.cabeceras")
        self.assertRegex(solicitud.correlacion, r"^cor-[0-9a-f]{16}$")
        for invalida in ("con espacio", "a/b", "x" * 65):
            with self.subTest(correlacion=invalida):
                with self.assertRaises(ValueError):
                    Solicitud("lab-web", "web.cabeceras", correlacion=invalida)
        with self.assertRaises(ValueError):
            Solicitud("lab-web", "web.cabeceras", agente=" ")
        self.assertTrue(solicitud.parametros is not Solicitud("lab-web", "web.cabeceras").parametros)

    def test_adaptador_rechaza_host_fuera_de_loopback(self):
        cfg, _ = self.archivo(reemplazos={
            'hosts = ["127.0.0.1"], puertos = [8080]': 'hosts = ["10.0.0.5"], puertos = [8080]',
        })
        motor = Motor(cfg)
        turno = motor.ejecutar(
            Solicitud("lab-web", "web.cabeceras", {"ruta": "/portal"},
                      correlacion="cor-host-externo"),
            ahora=T0,
        )
        self.assertFalse(turno.permitido)
        self.assertIn("loopback", turno.motivo)
        self.assertEqual((), turno.evidencia)
        self.assertTrue(Bitacora(cfg.datos / "auditoria.jsonl").verificar())

        # Objetivo de laboratorio caído: sin datos, sin hallazgo y con evidencia del error controlado.
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            puerto_libre = sock.getsockname()[1]
        cfg_caido, _ = self.archivo(portal=types.SimpleNamespace(puerto=puerto_libre))
        motor_caido = Motor(cfg_caido)
        caido = motor_caido.ejecutar(
            Solicitud("lab-web", "web.cabeceras", {"ruta": "/portal"},
                      correlacion="cor-objetivo-caido"),
            ahora=T0,
        )
        self.assertTrue(caido.permitido, caido.motivo)
        self.assertEqual("sin_datos", caido.resultado.estado)
        self.assertEqual((), caido.resultado.hallazgos)
        self.assertTrue(AlmacenEvidencia(cfg_caido.datos / "evidencia").verificar(caido.evidencia[0]))
        self.assertTrue(Bitacora(cfg_caido.datos / "auditoria.jsonl").verificar())

    def test_validacion_requiere_aprobacion_humana_valida(self):
        with iniciar("api") as api:
            cfg, _ = self.archivo(api=api)
            motor = Motor(cfg)
            params = {"identidad": "alfa", "ruta_propia": "/api/notas/alfa", "ruta": "/api/notas/beta"}
            solicitud = lambda cor: Solicitud("lab-api", "api.autorizacion", params,
                                              correlacion=cor, agente="coordinador")
            sin = motor.ejecutar(solicitud("cor-api-sin"), ahora=T0)
            self.assertFalse(sin.permitido)
            self.assertTrue(sin.decision.requiere_aprobacion)
            self.assertIn("aprobación", sin.motivo)
            self.assertEqual((), sin.evidencia)

            acta_incorrecta = motor.ejecutar(
                solicitud("cor-api-acta"),
                aprobaciones=(Aprobacion("api.autorizacion", "white", "ACTA-DISTINTA"),),
                ahora=T0,
            )
            self.assertFalse(acta_incorrecta.permitido)

            autoaprobacion = motor.ejecutar(
                solicitud("cor-api-auto"),
                aprobaciones=(Aprobacion("api.autorizacion", "coordinador", cfg.acta),),
                ahora=T0,
            )
            self.assertFalse(autoaprobacion.permitido)

            vencida = motor.ejecutar(
                solicitud("cor-api-vencida"),
                aprobaciones=(Aprobacion("api.autorizacion", "white", cfg.acta,
                                         vence=T0 - timedelta(hours=1)),),
                ahora=T0,
            )
            self.assertFalse(vencida.permitido)

            valida = motor.ejecutar(
                solicitud("cor-api-ok"),
                aprobaciones=(Aprobacion("api.autorizacion", "white", cfg.acta),),
                ahora=T0,
            )
            self.assertTrue(valida.permitido, valida.motivo)
            self.assertEqual("hallazgo", valida.resultado.estado)
            self.assertEqual("API-01", valida.resultado.hallazgos[0].unidad)
            self.assertTrue(AlmacenEvidencia(cfg.datos / "evidencia").verificar(valida.evidencia[0]))

            sano = dict(params, ruta_propia="/api/sanas/notas/alfa", ruta="/api/sanas/notas/beta")
            negativo = motor.ejecutar(
                Solicitud("lab-api", "api.autorizacion", sano, correlacion="cor-api-neg"),
                aprobaciones=(Aprobacion("api.autorizacion", "white", cfg.acta),),
                ahora=T0,
            )
            self.assertTrue(negativo.permitido, negativo.motivo)
            self.assertEqual("sin_hallazgo", negativo.resultado.estado)
            self.assertEqual((), negativo.resultado.hallazgos)
            bitacora = Bitacora(cfg.datos / "auditoria.jsonl")
            self.assertTrue(bitacora.verificar())
            self.assertEqual(6, len(bitacora.eventos()))
            self.assertEqual(98, motor.restantes)

    def test_presupuesto_y_parada_detienen_el_turno(self):
        llamadas = []

        def falso(ctx):
            llamadas.append(ctx.solicitud.correlacion)
            return Salida(Resultado(estado="sin_hallazgo", resumen="control sintetico."))

        cfg, _ = self.archivo(reemplazos={"presupuesto_acciones = 100": "presupuesto_acciones = 2"})
        motor = Motor(cfg, manejadores={"web.cabeceras": falso})
        for i in range(2):
            turno = motor.ejecutar(
                Solicitud("lab-web", "web.cabeceras", correlacion=f"cor-budget-{i}"), ahora=T0
            )
            self.assertTrue(turno.permitido)
        agotado = motor.ejecutar(
            Solicitud("lab-web", "web.cabeceras", correlacion="cor-budget-3"), ahora=T0
        )
        self.assertFalse(agotado.permitido)
        self.assertIn("Presupuesto", agotado.motivo)
        self.assertEqual(2, len(llamadas))

        # Parada persistente: bloquea sin invocar al adaptador y se puede reanudar.
        cfg2, _ = self.archivo(reemplazos={"presupuesto_acciones = 100": "presupuesto_acciones = 5"})
        motor2 = Motor(cfg2, manejadores={"web.cabeceras": falso})
        parada = Parada(cfg2.datos)
        parada.activar(operador="white", motivo="prueba de parada", utc=T0)
        bloqueado = motor2.ejecutar(
            Solicitud("lab-web", "web.cabeceras", correlacion="cor-parada"), ahora=T0
        )
        self.assertFalse(bloqueado.permitido)
        self.assertIn("Parada activa", bloqueado.motivo)
        self.assertEqual(2, len(llamadas))
        parada.desactivar()

        # Si la parada se activa durante el primer paso, el plan no ejecuta el segundo.
        cfg3, _ = self.archivo()
        parada3 = Parada(cfg3.datos)
        plan_llamadas = []

        def falso_con_parada(ctx):
            plan_llamadas.append(ctx.solicitud.correlacion)
            parada3.activar(operador="white", motivo="activa durante el plan", utc=T0)
            return Salida(Resultado(estado="sin_hallazgo", resumen="primer paso."))

        motor3 = Motor(cfg3, manejadores={"web.cabeceras": falso_con_parada})
        plan = Plan("cor-plan-parada", tuple(
            Tarea(Solicitud("lab-web", "web.cabeceras", correlacion=f"cor-paso-{i}"))
            for i in range(3)
        ))
        resultados = motor3.ejecutar_plan(plan, ahora=T0)
        self.assertEqual(2, len(resultados))
        self.assertTrue(resultados[0].permitido)
        self.assertFalse(resultados[1].permitido)
        self.assertIn("Parada activa", resultados[1].motivo)
        self.assertEqual(["cor-paso-0"], plan_llamadas)
        self.assertTrue(parada3.activa())

    def test_tasa_concurrencia_y_timeout(self):
        def falso(ctx):
            return Salida(Resultado(estado="sin_hallazgo", resumen="ok."))

        # Límite de tasa con reloj inyectado: la tercera acción espera la ventana.
        cfg, _ = self.archivo(reemplazos={"max_peticiones_por_minuto = 30": "max_peticiones_por_minuto = 2"})
        estado_reloj = {"t": 0.0}
        dormidas = []
        motor = Motor(
            cfg, manejadores={"web.cabeceras": falso},
            reloj=lambda: estado_reloj["t"],
            dormir=lambda segundos: (dormidas.append(segundos), estado_reloj.__setitem__("t", estado_reloj["t"] + segundos)),
        )
        for i in range(3):
            turno = motor.ejecutar(
                Solicitud("lab-web", "web.cabeceras", correlacion=f"cor-tasa-{i}"), ahora=T0
            )
            self.assertTrue(turno.permitido)
        self.assertEqual(1, len(dormidas))
        self.assertAlmostEqual(60.0, dormidas[0], places=2)
        self.assertGreaterEqual(estado_reloj["t"], 60.0)

        # Concurrencia máxima 1: dos hilos se serializan.
        cfg_c, _ = self.archivo(reemplazos={"max_concurrencia = 2": "max_concurrencia = 1"})
        activos = {"ahora": 0, "maximo": 0}
        candado = threading.Lock()

        def falso_lento(ctx):
            with candado:
                activos["ahora"] += 1
                activos["maximo"] = max(activos["maximo"], activos["ahora"])
            time.sleep(0.12)
            with candado:
                activos["ahora"] -= 1
            return Salida(Resultado(estado="sin_hallazgo", resumen="ok."))

        motor_c = Motor(cfg_c, manejadores={"web.cabeceras": falso_lento})
        barrera = threading.Barrier(2)
        resultados = []

        def hilo(i):
            barrera.wait()
            resultados.append(motor_c.ejecutar(
                Solicitud("lab-web", "web.cabeceras", correlacion=f"cor-conc-{i}"), ahora=T0
            ))

        hilos = [threading.Thread(target=hilo, args=(i,)) for i in range(2)]
        for hilo in hilos:
            hilo.start()
        for hilo in hilos:
            hilo.join(timeout=5)
        self.assertEqual(2, len(resultados))
        self.assertTrue(all(r.permitido for r in resultados))
        self.assertEqual(1, activos["maximo"])
        self.assertTrue(Bitacora(cfg_c.datos / "auditoria.jsonl").verificar())

        # Timeout configurado en 1 s: el adaptador tarda más y se reporta error.
        cfg_t, _ = self.archivo(reemplazos={"timeout_segundos = 5": "timeout_segundos = 1"})

        def falso_muy_lento(ctx):
            time.sleep(1.25)
            return Salida(Resultado(estado="sin_hallazgo", resumen="tarde."))

        motor_t = Motor(cfg_t, manejadores={"web.cabeceras": falso_muy_lento})
        inicio = time.monotonic()
        timeout = motor_t.ejecutar(
            Solicitud("lab-web", "web.cabeceras", correlacion="cor-timeout"), ahora=T0
        )
        transcurrido = time.monotonic() - inicio
        self.assertTrue(timeout.permitido)
        self.assertEqual("error", timeout.resultado.estado)
        self.assertTrue(timeout.resultado.metricas.get("timeout"))
        self.assertIn("Tiempo máximo", timeout.resultado.resumen)
        self.assertGreaterEqual(transcurrido, 0.9)
        self.assertLess(transcurrido, 1.2)
        self.assertTrue(Bitacora(cfg_t.datos / "auditoria.jsonl").verificar())

    def test_evidencia_manifiesto_e_informe_verificables(self):
        def falso(ctx):
            return Salida(
                Resultado(estado="sin_hallazgo", resumen="datos sinteticos."),
                datos={"password": "no-debe-salir", "api_key": "tampoco", "publico": "ok"},
            )

        cfg, _ = self.archivo()
        motor = Motor(cfg, manejadores={"web.cabeceras": falso})
        turno = motor.ejecutar(
            Solicitud("lab-web", "web.cabeceras", correlacion="cor-informe"), ahora=T0
        )
        self.assertTrue(turno.permitido)
        self.assertEqual(1, len(turno.evidencia))
        ref = turno.evidencia[0]
        almacen = AlmacenEvidencia(cfg.datos / "evidencia")
        self.assertTrue(almacen.verificar(ref))
        datos = almacen.leer(ref)["datos"]
        self.assertEqual("[REDACTADO]", datos["password"])
        self.assertEqual("[REDACTADO]", datos["api_key"])
        self.assertEqual("ok", datos["publico"])
        texto_evidencia = (cfg.datos / "evidencia" / f"{ref['id']}.json").read_text("utf-8")
        self.assertNotIn("no-debe-salir", texto_evidencia)
        self.assertNotIn("tampoco", texto_evidencia)

        manifiesto = almacen.guardar_manifiesto(
            correlacion="cor-informe", evidencias=list(turno.evidencia), utc=T0,
            metadatos={"acta": cfg.acta, "password": "no-debe-salir"},
        )
        self.assertTrue(almacen.verificar_manifiesto(manifiesto))
        self.assertNotIn("no-debe-salir", json.dumps(manifiesto))
        self.assertEqual(1, len(almacen.manifiestos()))

        informe = construir_informe(
            cfg=cfg, correlacion="cor-informe", turnos=(turno,),
            manifiesto=manifiesto, utc=T0,
        )
        self.assertTrue(verificar_informe(informe))
        self.assertIn("práctica", informe["nota"])
        destino = self.tmp / "informe"
        ruta_json, ruta_html = guardar_informe(informe, destino)
        self.assertTrue(verificar_archivo_informe(ruta_json))
        self.assertTrue(verificar_archivo_informe(ruta_html))
        self.assertEqual(informe, cargar_informe(ruta_html))
        with self.assertRaises(FileExistsError):
            guardar_informe(informe, destino)

        # Alterar el JSON o el HTML invalida la verificación.
        alterado = json.loads(ruta_json.read_text("utf-8"))
        alterado["resumen"]["hallazgos"] = 99
        ruta_json.write_text(json.dumps(alterado), "utf-8")
        self.assertFalse(verificar_archivo_informe(ruta_json))
        html_alterado = ruta_html.read_text("utf-8").replace(
            '"correlacion":"cor-informe"', '"correlacion":"cor-otro"', 1
        )
        ruta_html.write_text(html_alterado, "utf-8")
        self.assertFalse(verificar_archivo_informe(ruta_html))
        # Alterar solo el texto visible del HTML también invalida la verificación.
        ruta_html.write_text(
            html_informe(informe).replace("Informe CyberCorp Red", "Informe alterado", 1),
            "utf-8",
        )
        self.assertFalse(verificar_archivo_informe(ruta_html))
        self.assertTrue(all(
            verificar_archivo_informe(p) for p in guardar_informe(informe, self.tmp / "informe-2")
        ))

        # Alterar la evidencia invalida el artefacto y el manifiesto.
        ruta_ev = cfg.datos / "evidencia" / f"{ref['id']}.json"
        ev = json.loads(ruta_ev.read_text("utf-8"))
        ev["datos"]["publico"] = "alterado"
        ruta_ev.write_text(json.dumps(ev), "utf-8")
        self.assertFalse(almacen.verificar(ref))
        self.assertFalse(almacen.verificar_manifiesto(manifiesto))

    def test_verdad_de_referencia_portal_y_api_en_loopback(self):
        verdad = cargar_verdad()
        self.assertIn("portal", verdad["objetivos"])
        self.assertIn("api", verdad["objetivos"])
        with iniciar("portal") as portal, iniciar("api") as api:
            self.assertEqual("127.0.0.1", portal.host)
            self.assertEqual("127.0.0.1", api.host)
            self.assertNotEqual(portal.puerto, api.puerto)
            with self.assertRaises(ValueError):
                with iniciar("portal", host="0.0.0.0"):
                    pass
            cfg, _ = self.archivo(portal=portal, api=api)
            almacen = AlmacenEvidencia(cfg.datos / "evidencia")
            for tipo, objetivo in verdad["objetivos"].items():
                activo = objetivo["activo_sugerido"]
                # Un motor por objetivo: cupo de tasa suficiente para toda la verdad.
                motor = Motor(cfg)
                for caso in objetivo["casos"]:
                    aprobaciones = ()
                    if self.cap[caso["capacidad"]].requiere_aprobacion:
                        aprobaciones = (Aprobacion(caso["capacidad"], "white", cfg.acta),)
                    turno = motor.ejecutar(
                        Solicitud(activo, caso["capacidad"], caso["parametros"],
                                  correlacion=f"cor-{caso['id']}"),
                        aprobaciones=aprobaciones, ahora=T0,
                    )
                    self.assertTrue(turno.permitido, f"{caso['id']}: {turno.motivo}")
                    self.assertEqual(caso["esperado"], turno.resultado.estado, caso["id"])
                    if caso["esperado"] == "hallazgo":
                        self.assertEqual(1, len(turno.resultado.hallazgos), caso["id"])
                        self.assertEqual(caso["unidad"], turno.resultado.hallazgos[0].unidad)
                    else:
                        self.assertEqual((), turno.resultado.hallazgos, caso["id"])
                    self.assertTrue(almacen.verificar(turno.evidencia[0]), caso["id"])
            self.assertTrue(Bitacora(cfg.datos / "auditoria.jsonl").verificar())

    def test_cli_ejecutar_informe_verificar_y_parada(self):
        with iniciar("portal") as portal, iniciar("api") as api:
            cfg, ruta = self.archivo(portal=portal, api=api)
            base = ["--config", str(ruta)]
            ahora = ["--ahora", "2026-12-21T12:00:00Z"]
            destino = self.tmp / "informe-cli"
            salida = io.StringIO()
            with redirect_stdout(salida):
                codigo = cli.main([
                    "ejecutar", *base, "--activo", "lab-web", "--capacidad", "web.cabeceras",
                    "--parametro", "ruta=/portal", *ahora, "--correlacion", "cor-cli-1",
                    "--informe", str(destino),
                ])
            self.assertEqual(0, codigo, salida.getvalue())
            cuerpo = json.loads(salida.getvalue())
            self.assertTrue(cuerpo["permitido"])
            self.assertEqual("hallazgo", cuerpo["resultado"]["estado"])
            self.assertTrue(verificar_archivo_informe(destino / "informe.json"))
            self.assertTrue(verificar_archivo_informe(destino / "informe.html"))

            salida = io.StringIO()
            with redirect_stdout(salida):
                codigo = cli.main([
                    "verificar", *base, "--informe", str(destino / "informe.json"),
                ])
            self.assertEqual(0, codigo, salida.getvalue())
            self.assertTrue(json.loads(salida.getvalue())["valido"])

            # Sin aprobación, la validación de API se deniega; con aprobador válido se ejecuta.
            params = ["--parametro", "identidad=alfa", "--parametro", "ruta_propia=/api/notas/alfa",
                      "--parametro", "ruta=/api/notas/beta"]
            salida = io.StringIO()
            with redirect_stdout(salida):
                codigo = cli.main([
                    "ejecutar", *base, "--activo", "lab-api", "--capacidad", "api.autorizacion",
                    *params, *ahora,
                ])
            self.assertEqual(2, codigo)
            self.assertFalse(json.loads(salida.getvalue())["permitido"])
            salida = io.StringIO()
            with redirect_stdout(salida):
                codigo = cli.main([
                    "ejecutar", *base, "--activo", "lab-api", "--capacidad", "api.autorizacion",
                    *params, *ahora, "--aprobacion", "api.autorizacion", "--aprobador", "white",
                ])
            self.assertEqual(0, codigo, salida.getvalue())
            self.assertEqual("hallazgo", json.loads(salida.getvalue())["resultado"]["estado"])

            # Parada y reanudación desde CLI.
            salida = io.StringIO()
            with redirect_stdout(salida):
                self.assertEqual(0, cli.main(["parar", *base, "--operador", "white",
                                              "--motivo", "prueba cli", *ahora]))
            self.assertTrue(json.loads(salida.getvalue())["parada"])
            salida = io.StringIO()
            with redirect_stdout(salida):
                codigo = cli.main(["ejecutar", *base, "--activo", "lab-web",
                                   "--capacidad", "web.cabeceras", *ahora])
            self.assertEqual(2, codigo)
            self.assertIn("Parada activa", json.loads(salida.getvalue())["motivo"])
            with redirect_stdout(io.StringIO()):
                self.assertEqual(0, cli.main(["reanudar", *base, "--operador", "white", *ahora]))
                self.assertEqual(0, cli.main(["ejecutar", *base, "--activo", "lab-web",
                                              "--capacidad", "web.cabeceras", *ahora]))

            salida = io.StringIO()
            with redirect_stdout(salida):
                self.assertEqual(0, cli.main(["verificar", *base]))
            self.assertTrue(json.loads(salida.getvalue())["valido"])

            # Un informe alterado hace fallar la verificación.
            alterado = json.loads((destino / "informe.json").read_text("utf-8"))
            alterado["huella"] = "0" * 64
            (destino / "informe.json").write_text(json.dumps(alterado), "utf-8")
            salida = io.StringIO()
            with redirect_stdout(salida):
                codigo = cli.main(["verificar", *base, "--informe", str(destino / "informe.json")])
            self.assertEqual(2, codigo)
            self.assertFalse(json.loads(salida.getvalue())["informe"])

            # Parámetros mal formados se rechazan sin ejecutar.
            salida = io.StringIO()
            with redirect_stdout(salida):
                codigo = cli.main(["ejecutar", *base, "--activo", "lab-web",
                                   "--capacidad", "web.cabeceras", "--parametro", "sin-igual", *ahora])
            self.assertEqual(1, codigo)
            self.assertIn("No se completó", salida.getvalue())


if __name__ == "__main__":
    unittest.main()
