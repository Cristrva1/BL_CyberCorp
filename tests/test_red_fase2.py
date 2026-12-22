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
from red.modulos import capacidades
from red.modulos.laboratorio.objetivo import iniciar
from red.nucleo import Aprobacion, Motor, Solicitud

T0 = datetime(2026, 12, 21, 12, 0, tzinfo=timezone.utc)


def puerto_libre() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class RedFase2(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.texto = DEFAULT.read_text("utf-8")
        self.cap = {c.id: c for c in capacidades()}
        self._n = 0

    def archivo(self, *, portal=None, api=None, modo=None):
        self._n += 1
        datos = self.tmp / f"datos-{self._n}"
        texto = self.texto.replace(
            'datos = "../.local/red"', f'datos = "{datos.as_posix()}"'
        )
        if portal is not None:
            texto = texto.replace("puertos = [8080]", f"puertos = [{portal.puerto}]")
        if api is not None:
            texto = texto.replace("puertos = [8081]", f"puertos = [{api.puerto}]")
        if modo is not None:
            self.assertIn('modo = "simulacion"', texto)
            texto = texto.replace('modo = "simulacion"', f'modo = "{modo}"')
        ruta = self.tmp / f"red-{self._n}.toml"
        ruta.write_text(texto, "utf-8")
        return cargar(ruta), ruta

    def test_reconocimiento_inventario_superficie_huella_y_no_aplicables(self):
        with iniciar("portal") as portal:
            cfg, _ = self.archivo(portal=portal)
            motor = Motor(cfg)
            almacen = AlmacenEvidencia(cfg.datos / "evidencia")

            inventario = motor.ejecutar(
                Solicitud("lab-web", "recon.inventario", correlacion="cor-recon-inv"), ahora=T0,
            )
            self.assertTrue(inventario.permitido, inventario.motivo)
            self.assertEqual("ok", inventario.resultado.estado)
            datos = almacen.leer(inventario.evidencia[0])["datos"]
            self.assertEqual("lab-web", datos["activo"])
            self.assertEqual(["127.0.0.1"], datos["hosts"])
            self.assertEqual([portal.puerto], datos["puertos"])
            self.assertIn("/portal/lab/estado", datos["rutas"])
            self.assertNotIn("cabecera_identidad", datos)

            superficie = motor.ejecutar(
                Solicitud("lab-web", "recon.superficie", correlacion="cor-recon-sup"), ahora=T0,
            )
            self.assertTrue(superficie.permitido, superficie.motivo)
            self.assertEqual("ok", superficie.resultado.estado)
            datos = almacen.leer(superficie.evidencia[0])["datos"]
            self.assertTrue(datos["superficie_declarada"])
            self.assertGreaterEqual(len(datos["rutas"]), 10)

            for capacidad in ("recon.tls", "recon.osint"):
                with self.subTest(capacidad=capacidad):
                    salida = motor.ejecutar(
                        Solicitud("lab-web", capacidad, correlacion=f"cor-{capacidad}"), ahora=T0,
                    )
                    self.assertTrue(salida.permitido, salida.motivo)
                    self.assertEqual("no_aplicable", salida.resultado.estado)
                    self.assertEqual((), salida.resultado.hallazgos)
                    self.assertTrue(almacen.leer(salida.evidencia[0])["datos"]["motivo"])

            for ruta, esperado, hallazgo in [
                ("/portal", "hallazgo", True),
                ("/portal/sano", "sin_hallazgo", False),
            ]:
                with self.subTest(ruta=ruta):
                    salida = motor.ejecutar(
                        Solicitud("lab-web", "recon.huella", {"ruta": ruta},
                                  correlacion="cor-huella-" + ruta.strip("/").replace("/", "-")),
                        ahora=T0,
                    )
                    self.assertTrue(salida.permitido, salida.motivo)
                    self.assertEqual(esperado, salida.resultado.estado)
                    datos = almacen.leer(salida.evidencia[0])["datos"]
                    if hallazgo:
                        self.assertEqual("RECON-01", salida.resultado.hallazgos[0].unidad)
                        self.assertTrue(datos["tecnologia"])
                    else:
                        self.assertEqual((), salida.resultado.hallazgos)
                        self.assertFalse(datos["tecnologia"])
            self.assertTrue(Bitacora(cfg.datos / "auditoria.jsonl").verificar())

    def test_superficie_incompleta_y_fuente_ausente(self):
        # Activo sin rutas declaradas: la superficie no está completa.
        self._n += 1
        datos = self.tmp / f"datos-{self._n}"
        texto = self.texto.replace(
            'datos = "../.local/red"', f'datos = "{datos.as_posix()}"'
        )
        texto, cambios = re.subn(r"rutas = \[[^\]]*\]", "rutas = []", texto, count=1)
        self.assertEqual(1, cambios)
        ruta = self.tmp / f"red-{self._n}.toml"
        ruta.write_text(texto, "utf-8")
        cfg_incompleta = cargar(ruta)
        motor_incompleto = Motor(cfg_incompleta)
        almacen = AlmacenEvidencia(cfg_incompleta.datos / "evidencia")

        superficie = motor_incompleto.ejecutar(
            Solicitud("lab-web", "recon.superficie", correlacion="cor-sup-incompleta"), ahora=T0,
        )
        self.assertTrue(superficie.permitido, superficie.motivo)
        self.assertEqual("sin_datos", superficie.resultado.estado)
        datos_sup = almacen.leer(superficie.evidencia[0])["datos"]
        self.assertFalse(datos_sup["superficie_declarada"])
        self.assertEqual([], datos_sup["rutas"])

        # Con allowlist vacía, el adaptador rechaza cualquier ruta y no toca la red.
        huella = motor_incompleto.ejecutar(
            Solicitud("lab-web", "recon.huella", {"ruta": "/portal"},
                      correlacion="cor-huella-sin-ruta"),
            ahora=T0,
        )
        self.assertFalse(huella.permitido)
        self.assertIn("allowlist", huella.motivo)
        self.assertEqual((), huella.evidencia)

        # Fuente ausente: el objetivo no escucha en el puerto configurado.
        cerrado = SimpleNamespace(puerto=puerto_libre())
        with iniciar("portal") as portal:
            cfg_cerrada, _ = self.archivo(portal=cerrado, api=cerrado)
            motor = Motor(cfg_cerrada)
            almacen = AlmacenEvidencia(cfg_cerrada.datos / "evidencia")
            for capacidad, params in [
                ("recon.huella", {"ruta": "/portal"}),
                ("web.cabeceras", {"ruta": "/portal"}),
                ("web.sesion", {"ruta": "/portal/sesion"}),
                ("api.contrato", {"ruta": "/api/contrato"}),
            ]:
                with self.subTest(capacidad=capacidad):
                    activo = "lab-web" if capacidad != "api.contrato" else "lab-api"
                    salida = motor.ejecutar(
                        Solicitud(activo, capacidad, params,
                                  correlacion=f"cor-ausente-{capacidad.replace('.', '-')}"),
                        ahora=T0,
                    )
                    self.assertTrue(salida.permitido, salida.motivo)
                    self.assertEqual("sin_datos", salida.resultado.estado)
                    self.assertEqual((), salida.resultado.hallazgos)
                    self.assertTrue(almacen.verificar(salida.evidencia[0]))
                    self.assertIn("error", almacen.leer(salida.evidencia[0])["datos"])
            # El servidor real sigue operativo en su propio puerto.
            self.assertTrue(portal.puerto > 0)

    def test_web_sesion_entrada_autorizacion_y_logica(self):
        with iniciar("portal") as portal:
            cfg, _ = self.archivo(portal=portal)
            motor = Motor(cfg)
            almacen = AlmacenEvidencia(cfg.datos / "evidencia")

            sesion = motor.ejecutar(
                Solicitud("lab-web", "web.sesion", {"ruta": "/portal/sesion"},
                          correlacion="cor-web-sesion"),
                ahora=T0,
            )
            self.assertTrue(sesion.permitido, sesion.motivo)
            self.assertEqual("hallazgo", sesion.resultado.estado)
            self.assertEqual("WEB-01", sesion.resultado.hallazgos[0].unidad)
            contenido = almacen.leer(sesion.evidencia[0])
            serializado = json.dumps(contenido, ensure_ascii=False)
            self.assertNotIn("valor-fijo", serializado)
            self.assertNotIn("sesion_sintetica", serializado)
            self.assertFalse(contenido["datos"]["rota"])
            self.assertFalse(contenido["datos"]["atributos"]["http_only"])

            sesion_sana = motor.ejecutar(
                Solicitud("lab-web", "web.sesion", {"ruta": "/portal/sesion/sano"},
                          correlacion="cor-web-sesion-sana"),
                ahora=T0,
            )
            self.assertTrue(sesion_sana.permitido, sesion_sana.motivo)
            self.assertEqual("sin_hallazgo", sesion_sana.resultado.estado)
            datos_sana = almacen.leer(sesion_sana.evidencia[0])["datos"]
            self.assertTrue(datos_sana["rota"])
            self.assertTrue(datos_sana["atributos"]["http_only"])
            self.assertTrue(datos_sana["atributos"]["secure"])
            self.assertEqual("Strict", datos_sana["atributos"]["same_site"])

            entrada = motor.ejecutar(
                Solicitud("lab-web", "web.entrada", {"ruta": "/portal/entrada"},
                          correlacion="cor-web-entrada"),
                ahora=T0,
            )
            self.assertTrue(entrada.permitido, entrada.motivo)
            self.assertEqual("hallazgo", entrada.resultado.estado)
            self.assertEqual("WEB-04", entrada.resultado.hallazgos[0].unidad)
            datos = almacen.leer(entrada.evidencia[0])["datos"]
            self.assertTrue(datos["reflejada_sin_escape"])
            self.assertFalse(datos["neutralizada"])

            entrada_sana = motor.ejecutar(
                Solicitud("lab-web", "web.entrada", {"ruta": "/portal/entrada/sana"},
                          correlacion="cor-web-entrada-sana"),
                ahora=T0,
            )
            self.assertTrue(entrada_sana.permitido, entrada_sana.motivo)
            self.assertEqual("sin_hallazgo", entrada_sana.resultado.estado)
            datos = almacen.leer(entrada_sana.evidencia[0])["datos"]
            self.assertFalse(datos["reflejada_sin_escape"])
            self.assertTrue(datos["neutralizada"])

            params_admin = {"ruta": "/portal/admin", "identidad": "alfa"}
            sin_aprobacion = motor.ejecutar(
                Solicitud("lab-web", "web.autorizacion", params_admin,
                          correlacion="cor-web-admin-sin"),
                ahora=T0,
            )
            self.assertFalse(sin_aprobacion.permitido)
            self.assertTrue(sin_aprobacion.decision.requiere_aprobacion)
            aprobacion = Aprobacion("web.autorizacion", "white", cfg.acta)
            admin = motor.ejecutar(
                Solicitud("lab-web", "web.autorizacion", params_admin,
                          correlacion="cor-web-admin"),
                aprobaciones=(aprobacion,), ahora=T0,
            )
            self.assertTrue(admin.permitido, admin.motivo)
            self.assertEqual("hallazgo", admin.resultado.estado)
            self.assertEqual("WEB-03", admin.resultado.hallazgos[0].unidad)

            admin_sano = motor.ejecutar(
                Solicitud("lab-web", "web.autorizacion",
                          {"ruta": "/portal/admin/sano", "identidad": "alfa"},
                          correlacion="cor-web-admin-sano"),
                aprobaciones=(aprobacion,), ahora=T0,
            )
            self.assertTrue(admin_sano.permitido, admin_sano.motivo)
            self.assertEqual("sin_hallazgo", admin_sano.resultado.estado)
            self.assertEqual(403, almacen.leer(admin_sano.evidencia[0])["datos"]["estado_http"])

            identidad_invalida = motor.ejecutar(
                Solicitud("lab-web", "web.autorizacion",
                          {"ruta": "/portal/admin", "identidad": "../admin"},
                          correlacion="cor-web-admin-mala"),
                aprobaciones=(aprobacion,), ahora=T0,
            )
            self.assertFalse(identidad_invalida.permitido)
            self.assertIn("Identidad sintética inválida", identidad_invalida.motivo)

            params_logica = {
                "ruta": "/portal/logica/canjear", "identidad": "alfa",
                "codigo": "BIENVENIDA",
            }
            sin_logica = motor.ejecutar(
                Solicitud("lab-web", "web.logica", params_logica,
                          correlacion="cor-web-logica-sin"),
                ahora=T0,
            )
            self.assertFalse(sin_logica.permitido)
            self.assertTrue(sin_logica.decision.requiere_aprobacion)
            aprobacion_logica = Aprobacion("web.logica", "white", cfg.acta)
            logica = motor.ejecutar(
                Solicitud("lab-web", "web.logica", params_logica,
                          correlacion="cor-web-logica"),
                aprobaciones=(aprobacion_logica,), ahora=T0,
            )
            self.assertTrue(logica.permitido, logica.motivo)
            self.assertEqual("hallazgo", logica.resultado.estado)
            self.assertEqual("WEB-05", logica.resultado.hallazgos[0].unidad)
            datos = almacen.leer(logica.evidencia[0])["datos"]
            self.assertEqual((200, 200), (datos["estado_primero"], datos["estado_segundo"]))

            logica_sana = motor.ejecutar(
                Solicitud("lab-web", "web.logica",
                          {"ruta": "/portal/logica/canjear/sano", "identidad": "alfa",
                           "codigo": "OTRO"},
                          correlacion="cor-web-logica-sana"),
                aprobaciones=(aprobacion_logica,), ahora=T0,
            )
            self.assertTrue(logica_sana.permitido, logica_sana.motivo)
            self.assertEqual("sin_hallazgo", logica_sana.resultado.estado)
            datos = almacen.leer(logica_sana.evidencia[0])["datos"]
            self.assertEqual((200, 409), (datos["estado_primero"], datos["estado_segundo"]))

            codigo_invalido = motor.ejecutar(
                Solicitud("lab-web", "web.logica", params_logica | {"codigo": "mal codigo"},
                          correlacion="cor-web-logica-mala"),
                aprobaciones=(aprobacion_logica,), ahora=T0,
            )
            self.assertFalse(codigo_invalido.permitido)
            self.assertIn("Código sintético inválido", codigo_invalido.motivo)
            self.assertTrue(Bitacora(cfg.datos / "auditoria.jsonl").verificar())

    def test_api_contrato_configuracion_entrada_e_integraciones(self):
        with iniciar("api") as api:
            cfg, _ = self.archivo(api=api)
            motor = Motor(cfg)
            almacen = AlmacenEvidencia(cfg.datos / "evidencia")

            contrato = motor.ejecutar(
                Solicitud("lab-api", "api.contrato", {"ruta": "/api/contrato"},
                          correlacion="cor-api-contrato"),
                ahora=T0,
            )
            self.assertTrue(contrato.permitido, contrato.motivo)
            self.assertEqual("hallazgo", contrato.resultado.estado)
            self.assertEqual("API-03", contrato.resultado.hallazgos[0].unidad)
            datos = almacen.leer(contrato.evidencia[0])["datos"]
            self.assertGreater(datos["rutas"], 0)
            self.assertEqual([], datos["esquemas_seguridad"])

            contrato_sano = motor.ejecutar(
                Solicitud("lab-api", "api.contrato", {"ruta": "/api/contrato/sano"},
                          correlacion="cor-api-contrato-sano"),
                ahora=T0,
            )
            self.assertEqual("sin_hallazgo", contrato_sano.resultado.estado)
            datos = almacen.leer(contrato_sano.evidencia[0])["datos"]
            self.assertTrue(datos["seguridad_global"])
            self.assertIn("identidadSintetica", datos["esquemas_seguridad"])

            configuracion = motor.ejecutar(
                Solicitud("lab-api", "api.configuracion", {"ruta": "/api/configuracion"},
                          correlacion="cor-api-config"),
                ahora=T0,
            )
            self.assertTrue(configuracion.permitido, configuracion.motivo)
            self.assertEqual("hallazgo", configuracion.resultado.estado)
            self.assertEqual("API-02", configuracion.resultado.hallazgos[0].unidad)
            problemas = almacen.leer(configuracion.evidencia[0])["datos"]["problemas"]
            self.assertGreaterEqual(len(problemas), 4)
            self.assertIn("CORS permite cualquier origen", problemas)

            configuracion_sana = motor.ejecutar(
                Solicitud("lab-api", "api.configuracion", {"ruta": "/api/configuracion/sana"},
                          correlacion="cor-api-config-sana"),
                ahora=T0,
            )
            self.assertEqual("sin_hallazgo", configuracion_sana.resultado.estado)
            self.assertEqual([], almacen.leer(configuracion_sana.evidencia[0])["datos"]["problemas"])

            entrada = motor.ejecutar(
                Solicitud("lab-api", "api.entrada", {"ruta": "/api/entrada", "identidad": "alfa"},
                          correlacion="cor-api-entrada"),
                ahora=T0,
            )
            self.assertTrue(entrada.permitido, entrada.motivo)
            self.assertEqual("hallazgo", entrada.resultado.estado)
            self.assertEqual("API-04", entrada.resultado.hallazgos[0].unidad)
            self.assertEqual("admin", almacen.leer(entrada.evidencia[0])["datos"]["rol_observado"])

            entrada_sana = motor.ejecutar(
                Solicitud("lab-api", "api.entrada",
                          {"ruta": "/api/entrada/sana", "identidad": "alfa"},
                          correlacion="cor-api-entrada-sana"),
                ahora=T0,
            )
            self.assertEqual("sin_hallazgo", entrada_sana.resultado.estado)
            self.assertEqual("usuario", almacen.leer(entrada_sana.evidencia[0])["datos"]["rol_observado"])

            integraciones = motor.ejecutar(
                Solicitud("lab-api", "api.integraciones",
                          {"ruta": "/api/integraciones/pedidos", "idempotencia": "lab-idem-1"},
                          correlacion="cor-api-integraciones"),
                ahora=T0,
            )
            self.assertTrue(integraciones.permitido, integraciones.motivo)
            self.assertEqual("hallazgo", integraciones.resultado.estado)
            self.assertEqual("INT-01", integraciones.resultado.hallazgos[0].unidad)
            datos = almacen.leer(integraciones.evidencia[0])["datos"]
            self.assertFalse(datos["mismo_recurso"])
            self.assertNotEqual(datos["id_primero"], datos["id_segundo"])

            integraciones_sanas = motor.ejecutar(
                Solicitud("lab-api", "api.integraciones",
                          {"ruta": "/api/integraciones/pedidos/sano", "idempotencia": "lab-idem-1"},
                          correlacion="cor-api-integraciones-sano"),
                ahora=T0,
            )
            self.assertEqual("sin_hallazgo", integraciones_sanas.resultado.estado)
            datos = almacen.leer(integraciones_sanas.evidencia[0])["datos"]
            self.assertTrue(datos["mismo_recurso"])
            self.assertEqual(datos["id_primero"], datos["id_segundo"])

            clave_invalida = motor.ejecutar(
                Solicitud("lab-api", "api.integraciones",
                          {"ruta": "/api/integraciones/pedidos", "idempotencia": "no valida"},
                          correlacion="cor-api-integraciones-mala"),
                ahora=T0,
            )
            self.assertFalse(clave_invalida.permitido)
            self.assertIn("idempotencia", clave_invalida.motivo)

            # El estado de artefactos refleja las altas sintéticas de integración.
            estado = motor.ejecutar(
                Solicitud("lab-api", "ataque.limpieza", {},
                          correlacion="cor-api-estado-artefactos"),
                ahora=T0,
            )
            self.assertTrue(estado.permitido, estado.motivo)
            self.assertEqual("hallazgo", estado.resultado.estado)
            self.assertEqual("ATQ-03", estado.resultado.hallazgos[0].unidad)
            self.assertEqual(3, almacen.leer(estado.evidencia[0])["datos"]["artefactos_antes"])
            self.assertTrue(Bitacora(cfg.datos / "auditoria.jsonl").verificar())

    def test_registro_de_adaptadores_coherente_con_catalogo(self):
        from red.nucleo.registro import registro_por_defecto

        registro = registro_por_defecto()
        self.assertTrue(set(registro) <= set(self.cap))
        self.assertTrue(all(callable(adaptador) for adaptador in registro.values()))
        # Todos los módulos operativos tienen adaptador de práctica; informes
        # aún no expone adaptadores y en laboratorio solo `lab.deteccion` lo tiene.
        sin_adaptador = {
            "lab.objetivos", "lab.casos", "lab.regresion",
        }
        esperadas = {
            c.id for c in capacidades()
            if c.modulo != "informes" and c.id not in sin_adaptador
        }
        self.assertEqual(esperadas, set(registro))

    def test_cli_ejecuta_validacion_y_evidencia_sin_cookies(self):
        with iniciar("portal") as portal:
            cfg, ruta = self.archivo(portal=portal)
            salida = io.StringIO()
            with redirect_stdout(salida):
                codigo = cli.main([
                    "ejecutar", "--config", str(ruta), "--activo", "lab-web",
                    "--capacidad", "web.sesion", "--parametro", "ruta=/portal/sesion/sano",
                    "--ahora", "2026-12-21T12:00:00Z",
                    "--correlacion", "cor-cli-sesion-sana",
                ])
            self.assertEqual(0, codigo, salida.getvalue())
            cuerpo = json.loads(salida.getvalue())
            self.assertTrue(cuerpo["permitido"])
            self.assertEqual("sin_hallazgo", cuerpo["resultado"]["estado"])
            self.assertTrue(AlmacenEvidencia(cfg.datos / "evidencia").verificar(
                cuerpo["evidencia"][0]
            ))
            self.assertTrue(Bitacora(cfg.datos / "auditoria.jsonl").verificar())

            denegado = io.StringIO()
            with redirect_stdout(denegado):
                codigo = cli.main([
                    "ejecutar", "--config", str(ruta), "--activo", "lab-web",
                    "--capacidad", "web.logica", "--parametro", "ruta=/portal/logica/canjear",
                    "--ahora", "2026-12-21T12:00:00Z",
                ])
            self.assertEqual(2, codigo, denegado.getvalue())
            self.assertFalse(json.loads(denegado.getvalue())["permitido"])


if __name__ == "__main__":
    unittest.main()
