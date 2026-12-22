# CyberCorp Red · evaluación ofensiva autorizada

**Estado: Fases 0-6 con práctica en loopback (Fases 2 y 3 con adaptadores sobre objetivos y exportaciones sintéticas; Fases 4-6 parciales).** La capa define el planteamiento completo de un sistema Red genérico para apps web, APIs, SaaS, IP/hosts, infraestructura, nube, identidad, código, datos, IA/MCP y equipos multiagente. La Fase 0 dejó el modelo de dominio, el guardián de alcance, la bitácora encadenada, el catálogo de módulos y la planificación auditada. La Fase 1 añade el **Motor** mediado (aprobación humana, presupuesto, tasa, concurrencia, timeout y parada), el almacén de evidencia redactada con manifiestos verificables, informes JSON/HTML con huella SHA-256, dos objetivos sintéticos locales (portal y API) en loopback y los primeros adaptadores de práctica. Las Fases 2 y 3 añaden adaptadores de práctica para `reconocimiento`, `web`, `api`, `infraestructura`, `nube`, `identidad`, `codigo`, `datos`, `ataque`, `pentest` y `vulnerabilidades`; las Fases 4 y 5 añaden los adaptadores de `agentes` e `ia`, la cadena multi-paso controlada (`ataque.cadena`) y la correlación Purple (`lab.deteccion`). La Fase 4 incorpora además un orquestador determinista por reglas (`red/orquestador.py`) que despacha planes JSON externos por el `Motor` con matriz de permisos y tablero redactado, y la Fase 6 un turno programado con deduplicación de ranuras, bloqueo por pausa/vencimiento e historial de métricas (`red/programacion.py`). Los objetivos sintéticos de portal y API cubren HTTP; un tercer objetivo, `expediente`, sirve exportaciones JSON de práctica (vulnerables y controles sanos) para diez dominios.

**Límite de la práctica actual:** solo se ejecuta contra los objetivos de práctica en `127.0.0.1`; no hay red externa, activos reales, credenciales ni herramientas de terceros. Los adaptadores de postura (`infraestructura`, `nube`, `identidad`, `codigo`, `datos`, `pentest`, `vulnerabilidades`, `agentes`, `ia`) y `lab.deteccion` leen exportaciones sintéticas del objetivo `expediente` y no invocan proveedores ni herramientas reales. `ataque.cadena` solo compone adaptadores de práctica en loopback, con aprobación por paso y modo `ataque_controlado`; la correlación Purple se calcula sobre una exportación sintética y no crea casos reales en `centro`/`defensa`. El orquestador y el turno programado son deterministas y no usan LLM; la programación no instala un demonio ni un cron del sistema operativo, se invoca con `python -m red programar`. No hay agentes LLM conectados, restauración real de respaldos, custodia externa de evidencia ni sincronización real con `centro`/`defensa`, y el estado de todos los módulos permanece en `base` hasta completar sus fases con herramientas reales.

> La capa Red vive en `red/` y es independiente del contrato del aula (`PROJECT.md`), del centro y de la CI pública. No modifica sus garantías ni sus datos.

## Documentos

| Documento | Contenido |
|---|---|
| [Plan por fases](PLAN.md) | Fases 0-6, entregables, criterios de aceptación, riesgos y definición de terminado |
| [Arquitectura](ARQUITECTURA.md) | Modelo genérico de activos, modos, guardián de alcance, contratos, adaptadores, evidencia e integración |
| [Equipo multiagente](AGENTES.md) | Roles de ataque, permisos, grafo de tareas, verificación independiente, presupuestos y evaluación |
| [Catálogo de módulos](MODULOS.md) | Los 15 módulos separados, cómo se añade uno y estados por fase |
| [ADR 0001](../adr/0001-capa-red-modular-por-fases.md) | Decisión de arquitectura: módulo separado, genérico y por fases |
| [ADR 0002](../adr/0002-red-validacion-controlada-en-laboratorio.md) | Validación controlada en laboratorio: reautorización del origen, subcontexto y limpieza verificada |
| [ADR 0003](../adr/0003-red-adaptadores-de-practica-sobre-exportaciones-sinteticas.md) | Adaptadores de práctica sobre exportaciones sintéticas en loopback (objetivo `expediente`) |
| [ADR 0004](../adr/0004-red-cadena-controlada-y-correlacion-purple.md) | Cadena multi-paso controlada y correlación Purple de práctica en loopback |
| [ADR 0005](../adr/0005-red-orquestacion-determinista-y-turno-programado.md) | Orquestador determinista por reglas y turno programado con deduplicación en loopback |
| [Configuración de ejemplo](../../config/red.toml.example) | Contrato TOML externo: ventana, modo, límites y activos autorizados |

## Mapa de módulos

| Módulo | Superficie o función | Fase | Contrato |
|---|---|---|---|
| `reconocimiento` | Inventario, dominios, huella pasiva, TLS, OSINT acotado | 2 | [README](../../red/modulos/reconocimiento/README.md) |
| `web` | Cabeceras, sesiones, autorización, entrada y lógica web | 2 | [README](../../red/modulos/web/README.md) |
| `api` | OpenAPI/GraphQL/gRPC, BOLA/BFLA/IDOR, esquema e integraciones | 2 | [README](../../red/modulos/api/README.md) |
| `infraestructura` | IP/hosts, puertos, DNS, TLS, red y segmentación | 2 | [README](../../red/modulos/infraestructura/README.md) |
| `nube` | AWS/Azure/GCP/Cloudflare/Hostinger/Supabase y postura | 2 | [README](../../red/modulos/nube/README.md) |
| `identidad` | IdP, MFA, ciclo de cuentas, OAuth/OIDC/SAML, privilegios | 2 | [README](../../red/modulos/identidad/README.md) |
| `codigo` | SAST, secretos, SBOM/dependencias, IaC, cadena de suministro | 2 | [README](../../red/modulos/codigo/README.md) |
| `datos` | Mapa, exposición, cifrado, respaldo/restauración, ciclo de vida | 2-3 | [README](../../red/modulos/datos/README.md) |
| `ia` | Modelos, agentes, MCP, inyección, fuga con canarios, auditoría | 5 | [README](../../red/modulos/ia/README.md) |
| `ataque` | Validación de hallazgos y cadenas controladas y reversibles | 3-5 | [README](../../red/modulos/ataque/README.md) |
| `pentest` | Ciclo del engagement: acta, plan, ejecución, parada, informe | 3 | [README](../../red/modulos/pentest/README.md) |
| `vulnerabilidades` | Ingesta, correlación, severidad, seguimiento, retest, métricas | 3 | [README](../../red/modulos/vulnerabilidades/README.md) |
| `agentes` | Orquestación multiagente, especialistas, revisor y guardián | 4 | [README](../../red/modulos/agentes/README.md) |
| `laboratorio` | Objetivos sintéticos vulnerables, verdad de referencia, detección | 1 | [README](../../red/modulos/laboratorio/README.md) |
| `informes` | Evidencia redactada, HTML/JSON verificable, entrega y retest | 1-3 | [README](../../red/modulos/informes/README.md) |

## Piezas creadas en Fase 0

| Archivo | Base que aporta |
|---|---|
| `red/modelo.py` | `Activo`, `Capacidad`, `Decision`, `Hallazgo`, `Resultado`, enums de modo, naturaleza, riesgo, entorno y severidad |
| `red/alcance.py` | Carga TOML estricta, ventana UTC, activos allowlist, deny-by-default, exclusiones, modos y aprobación humana |
| `red/evidencia.py` | Redacción de campos sensibles, bitácora JSONL encadenada y (Fase 1) almacén de evidencia con manifiestos |
| `red/modulos/` | 15 módulos separados con catálogo declarativo de capacidades; todos en estado `base` |
| `red/cli.py` + `red/__main__.py` | Comandos de Fase 0 (`estado`, `validar`, `modulos`, `capacidades`, `planificar`), de Fase 1 (`ejecutar`, `parar`, `reanudar`, `verificar`) y de Fases 4/6 (`orquestar`, `programar`) |
| `config/red.toml.example` | Configuración externa de ejemplo con tres activos de laboratorio en `127.0.0.1`: `lab-web`, `lab-api` y `lab-expediente` |
| `tests/test_red_base.py` | Pruebas de catálogo, configuración inválida, alcance, modos, aprobación, redacción, bitácora y CLI |

## Piezas creadas en Fase 1

| Archivo | Qué aporta |
|---|---|
| `red/nucleo/contratos.py` | `Solicitud`, `Aprobacion`, `Tarea`/`Plan`, `Salida`, `ContextoEjecucion`, `ResultadoTurno` y errores del núcleo |
| `red/nucleo/ejecutor.py` | `Motor` (guardián + aprobación no autoaprobada + presupuesto + tasa + concurrencia + timeout + evidencia + auditoría), `Parada` persistente en `<datos>/PARADA.json`, `LimitadorTasa` y `Presupuesto` |
| `red/nucleo/registro.py` | Registro por defecto de los 65 adaptadores de práctica (Fases 1-5; 19 sobre portal/API y 46 sobre exportaciones del expediente) |
| `red/evidencia.py` | `AlmacenEvidencia`: artefactos `ev-<huella>` redactados, lectura/verificación y manifiestos por correlación |
| `red/informes.py` | Informe JSON canónico con huella SHA-256, HTML autocontenido con JSON embebido, guardado, carga y detección de alteración |
| `red/modulos/comun.py` | Validación común de laboratorio: loopback obligatorio, esquema HTTP, ruta en allowlist del activo, identidad sintética y cliente HTTP acotado |
| `red/modulos/web/adaptadores/cabeceras.py` | Adaptador `web.cabeceras`: cabeceras de seguridad y atributos de cookie sin guardar su valor; hallazgo `WEB-02` |
| `red/modulos/api/adaptadores/autorizacion.py` | Adaptador `api.autorizacion`: acceso cruzado con identidades sintéticas; hallazgo `API-01`; requiere aprobación humana |
| `red/modulos/laboratorio/objetivo.py` | Objetivos sintéticos en loopback (`portal`, `api` y `expediente`) con rutas vulnerables y controles sanos |
| `red/modulos/laboratorio/verdad.json` + `verdad.py` | Verdad de referencia versionada con casos positivos y controles negativos |
| `tests/test_red_fase1.py` | Pruebas del motor, controles, evidencia, informes, adaptadores, verdad de referencia y CLI |

## Piezas añadidas en Fases 2 y 3 (práctica en loopback)

| Archivo | Qué aporta |
|---|---|
| `red/modulos/reconocimiento/adaptadores/` | `recon.inventario` y `recon.superficie` normalizan la configuración del activo; `recon.huella` lee cabeceras de tecnología (`RECON-01`); `recon.tls` y `recon.osint` devuelven `no_aplicable` con motivo |
| `red/modulos/web/adaptadores/` | `sesion` (`WEB-01`), `autorizacion` (`WEB-03`, con aprobación), `entrada` (`WEB-04`, canario `<b>cc-red</b>`), `logica` (`WEB-05`, con aprobación) y `cabeceras` (`WEB-02`) |
| `red/modulos/api/adaptadores/` | `contrato` (`API-03`), `configuracion` (`API-02`), `entrada` (`API-04`, mass assignment), `integraciones` (`INT-01`) y `autorizacion` (`API-01`) |
| `red/modulos/ataque/adaptadores/` | `validar` (modo `ataque_controlado`, hallazgo `confirmado`); `retest` (persistente o remediado); `limpieza` (verifica y revierte artefactos, `ATQ-03`); `cadena` (1-5 pasos en `ataque_controlado`, con aprobación por paso, validación completa previa y parada si un paso no concluye) |
| `red/modulos/ataque/adaptadores/_origen.py` | Resuelve el origen declarado, lo reautoriza con `Alcance.autorizar()` usando las aprobaciones válidas del turno y lo ejecuta en un subcontexto con los mismos límites |
| `tests/test_red_fase2.py` | Pruebas de reconocimiento, web y API: positivos, negativos, `no_aplicable`, `sin_datos`, allowlist, aprobaciones, redacción y CLI |
| `tests/test_red_fase3.py` | Pruebas de `ataque.validar`, `retest`, `limpieza`, `cadena` (positiva, control sano, detención y rechazos), reautorización del origen, evidencia/informe y CLI |

## Piezas añadidas en Fases 4-6 (práctica en loopback sobre exportaciones)

| Archivo | Qué aporta |
|---|---|
| `red/modulos/laboratorio/expedientes.py` | Exportaciones sintéticas con variante vulnerable y control sano para 10 dominios: `infra`, `nube`, `identidad`, `codigo`, `datos`, `pentest`, `vuln`, `agentes`, `ia` y `purple` |
| `red/modulos/exportacion.py` | Helpers comunes: `consultar_exportacion` (ruta en allowlist, loopback, tamaño acotado), `salida_sin_datos`, `ahora_utc` y `hallazgo_practica` |
| `red/modulos/infraestructura/adaptadores/` | `infra.inventario`, `infra.servicios` (`INF-01`), `infra.dns` (`INF-02`), `infra.configuracion` (`INF-03`) e `infra.acceso` (`INF-04`, con aprobación) |
| `red/modulos/nube/adaptadores/` | `nube.inventario`, `nube.iam` (`IAM-01`), `nube.exposicion` y `nube.configuracion` (`CLD-01`), `nube.auditoria` (`OBS-01`) |
| `red/modulos/identidad/adaptadores/` | `identidad.inventario`, `identidad.mfa`, `identidad.ciclo` e `identidad.permisos` (`IAM-01`), `identidad.flujos` (`INT-01`, con aprobación) |
| `red/modulos/codigo/adaptadores/` | `codigo.estatico` e `codigo.iac` (`CI-01`), `codigo.secretos` (`CI-01`, solo huella/ruta/línea), `codigo.dependencias` (`DEP-01`), `codigo.cadena` (`CI-01`) |
| `red/modulos/datos/adaptadores/` | `datos.mapa`, `datos.exposicion`, `datos.cifrado` y `datos.ciclo` (`DATA-01`), `datos.respaldo` (`REC-01`, con aprobación) |
| `red/modulos/pentest/adaptadores/` | `pentest.acta`, `pentest.plan`, `pentest.ejecutar` (con aprobación), `pentest.parada` y `pentest.informe` (`IR-01`) |
| `red/modulos/vulnerabilidades/adaptadores/` | `vuln.ingesta`, `vuln.correlacion`, `vuln.severidad`, `vuln.seguimiento` (`OBS-01`) y `vuln.metricas` |
| `red/modulos/agentes/adaptadores/` | `agentes.orquestar`, `agentes.especialista`, `agentes.revisar`, `agentes.evaluar` (`AI-01`) y `agentes.guardian` |
| `red/modulos/ia/adaptadores/` | `ia.inventario`, `ia.permisos` y `ia.auditoria` (`AI-01`), `ia.inyeccion` e `ia.fuga` (`AI-01`, con aprobación) |
| `red/modulos/laboratorio/adaptadores/deteccion.py` | `lab.deteccion`: valida la exportación Purple y correlaciona ataque sintético → telemetría → alerta → caso en `defensa`/`centro`; mide cobertura de detección y de caso, latencia y brechas (`OBS-01`) |
| `tests/test_red_fase4.py` | Pruebas de las 10 superficies sobre `expediente`: vulnerable/control sano, Purple, aprobaciones, fuente ausente, allowlist, parada, redacción de secretos, evidencia, bitácora y CLI |
| `red/entrada_json.py` | Lectura y validación acotada de planes y horarios JSON externos (tamaño máximo, claves de parámetros simples y JSON sin NaN) |
| `red/orquestador.py` | Orquestador determinista por reglas (Fase 4): DAG externo de 1-32 tareas, matriz fija de roles/permisos, asignación de especialistas, prevalidación de aprobaciones, despacho solo por `Motor`, tablero redactado en `<datos>/tableros/` y parada |
| `red/programacion.py` | Turno programado (Fase 6): horario externo de 1-32 trabajos, ranuras deterministas, reclamo atómico para deduplicar, bloqueo por ventana/parada, historial redactado y métricas por estado y activo |
| `tests/test_red_fase6.py` | Pruebas del orquestador y del turno programado: DAG, permisos, aprobaciones, dependencias, parada, inyección, reproducibilidad, deduplicación, ventana vencida, horario inválido, métricas y CLI `orquestar`/`programar` |

Los adaptadores de exportación validan la forma del JSON y devuelven `sin_datos` si la fuente falta, no responde o es inválida. Todos usan solo `laboratorio`, loopback y rutas de `ubicacion.rutas`; las capacidades con aprobación humana (`infra.acceso`, `identidad.flujos`, `datos.exposicion`, `datos.respaldo`, `pentest.ejecutar`, `ia.inyeccion`, `ia.fuga`) se deniegan sin ella.

La verdad de referencia de `verdad.json` recorre ahora todas las capacidades de práctica de Fase 2 y las de `ataque.retest`/`ataque.limpieza`; `ataque.validar` y `ataque.cadena` exigen modo `ataque_controlado` y se prueban aparte en `tests/test_red_fase3.py`. Los adaptadores de exportación y `lab.deteccion` cubren su propio positivo y control negativo en `tests/test_red_fase4.py`.

## Uso local

En una terminal, inicia los objetivos sintéticos (escuchan solo en `127.0.0.1`; detenlos con `Ctrl+C`):

```powershell
python -B -m red.modulos.laboratorio.objetivo --tipo portal --puerto 8080
python -B -m red.modulos.laboratorio.objetivo --tipo api --puerto 8081
python -B -m red.modulos.laboratorio.objetivo --tipo expediente --puerto 8082
```

En otra terminal, ejecuta casos de práctica con la configuración de ejemplo (guarda datos en `.local/red`, fuera de Git):

```powershell
# Lectura y validación web
python -B -m red ejecutar --config config/red.toml.example --activo lab-web --capacidad recon.huella --parametro ruta=/portal --ahora 2026-12-21T12:00:00Z --correlacion practica-huella
python -B -m red ejecutar --config config/red.toml.example --activo lab-web --capacidad web.sesion --parametro ruta=/portal/sesion --ahora 2026-12-21T12:00:00Z --correlacion practica-sesion
python -B -m red ejecutar --config config/red.toml.example --activo lab-web --capacidad web.autorizacion --parametro ruta=/portal/admin --parametro identidad=alfa --ahora 2026-12-21T12:00:00Z
python -B -m red ejecutar --config config/red.toml.example --activo lab-web --capacidad web.autorizacion --parametro ruta=/portal/admin --parametro identidad=alfa --aprobacion web.autorizacion --aprobador white --ahora 2026-12-21T12:00:00Z --correlacion practica-admin

# Lectura y validación de API
python -B -m red ejecutar --config config/red.toml.example --activo lab-api --capacidad api.contrato --parametro ruta=/api/contrato --ahora 2026-12-21T12:00:00Z --correlacion practica-contrato
python -B -m red ejecutar --config config/red.toml.example --activo lab-api --capacidad api.entrada --parametro ruta=/api/entrada --parametro identidad=alfa --ahora 2026-12-21T12:00:00Z --correlacion practica-entrada
python -B -m red ejecutar --config config/red.toml.example --activo lab-api --capacidad api.integraciones --parametro ruta=/api/integraciones/pedidos --parametro idempotencia=lab-idem-1 --ahora 2026-12-21T12:00:00Z --correlacion practica-idempotencia

# Retest y limpieza (con aprobación humana en el retest)
python -B -m red ejecutar --config config/red.toml.example --activo lab-web --capacidad ataque.retest --parametro origen=web.cabeceras --parametro parametros={"ruta":"/portal"} --aprobacion ataque.retest --aprobador white --ahora 2026-12-21T12:00:00Z --correlacion practica-retest
python -B -m red ejecutar --config config/red.toml.example --activo lab-web --capacidad ataque.limpieza --ahora 2026-12-21T12:00:00Z --correlacion practica-limpieza

# Práctica sobre exportaciones sintéticas del expediente
python -B -m red ejecutar --config config/red.toml.example --activo lab-expediente --capacidad nube.exposicion --ahora 2026-12-21T12:00:00Z --correlacion practica-nube
python -B -m red ejecutar --config config/red.toml.example --activo lab-expediente --capacidad identidad.flujos --aprobacion identidad.flujos --aprobador white --ahora 2026-12-21T12:00:00Z --correlacion practica-flujos
python -B -m red ejecutar --config config/red.toml.example --activo lab-expediente --capacidad lab.deteccion --ahora 2026-12-21T12:00:00Z --correlacion practica-purple

# Verificación de bitácora, manifiestos e informe; parada y reanudación
python -B -m red ejecutar --config config/red.toml.example --activo lab-api --capacidad api.autorizacion --parametro identidad=alfa --parametro ruta_propia=/api/notas/alfa --parametro ruta=/api/notas/beta --aprobacion api.autorizacion --aprobador white --ahora 2026-12-21T12:00:00Z --correlacion practica-api-pos --informe .local/informes/api-pos
python -B -m red verificar --config config/red.toml.example --informe .local/informes/api-pos/informe.json
python -B -m red parar --config config/red.toml.example --operador white --motivo "pausa de practica" --ahora 2026-12-21T12:00:00Z
python -B -m red reanudar --config config/red.toml.example --operador white --ahora 2026-12-21T12:00:00Z
```

`ataque.validar` y `ataque.cadena` requieren modo `ataque_controlado` y que el activo incluya `ataque.*` en `acciones`. Para practicarlos, copia `config/red.toml.example` a una ruta privada, cambia `modo = "ataque_controlado"` y añade `"ataque.*"` a las acciones del activo; después:

```powershell
python -B -m red ejecutar --config <ruta-config-privada> --activo lab-web --capacidad ataque.validar --parametro origen=web.entrada --parametro 'parametros={"ruta":"/portal/entrada"}' --aprobacion ataque.validar --aprobador white --ahora 2026-12-21T12:00:00Z --correlacion practica-validar
python -B -m red ejecutar --config <ruta-config-privada> --activo lab-web --capacidad ataque.cadena --parametro 'pasos=[{"capacidad":"recon.huella","parametros":{"ruta":"/portal"}},{"capacidad":"web.cabeceras","parametros":{"ruta":"/portal"}}]' --aprobacion ataque.cadena --aprobador white --ahora 2026-12-21T12:00:00Z --correlacion practica-cadena
```

`ataque.cadena` acepta entre 1 y 5 pasos; cada paso solo declara `capacidad` y `parametros`, se valida completo antes del primer paso y exige la aprobación propia de cada capacidad que la requiera (la aprobación de la cadena no la sustituye).

La configuración de ejemplo se mantiene en `simulacion`; no se recomienda cambiar el ejemplo versionado para probar el modo de ataque.

### Orquestación por reglas y turno programado

`orquestar` lee un plan JSON externo con `version: 1`, `correlacion`, `activo` y entre 1 y 32 `tareas` (`id`, `capacidad`, `parametros`, `depende_de`, `agente`, `activo`, `motivo`, `recurso`). Asigna un rol por regla si no se indica `agente`, aplica la matriz fija de permisos antes de despachar y exige `--aprobacion <capacidad> --aprobador <persona>` para las tareas que la requieran. Guarda el tablero redactado en `<datos>/tableros/<correlacion>.json`.

```json
{
  "version": 1,
  "correlacion": "practica-orquesta",
  "activo": "lab-web",
  "tareas": [
    {"id": "recon", "capacidad": "recon.inventario"},
    {"id": "cabeceras", "capacidad": "web.cabeceras", "parametros": {"ruta": "/portal"}, "depende_de": ["recon"]}
  ]
}
```

```powershell
python -B -m red orquestar --config config/red.toml.example --plan .local/plan.json --ahora 2026-12-21T12:00:00Z
```

`programar` lee un horario JSON externo con `version: 1` y entre 1 y 32 `trabajos` (`id`, `activo`, `capacidad`, `cada_minutos` de 1 a 10080, `parametros`, `agente`, `motivo`, `recurso`). Cada trabajo se ejecuta en su ranura determinista; un reclamo atómico en `<datos>/programacion/turnos/` impide repetir la misma ranura, y el historial redactado queda en `<datos>/programacion/historial.jsonl`. La salida incluye `metricas` por estado y activo. Si la ventana no está vigente o la parada está activa, no se reclama ninguna ranura ni se ejecuta nada.

```json
{
  "version": 1,
  "trabajos": [
    {"id": "cabeceras", "activo": "lab-web", "capacidad": "web.cabeceras", "cada_minutos": 60, "parametros": {"ruta": "/portal"}}
  ]
}
```

```powershell
python -B -m red programar --config config/red.toml.example --horario .local/horario.json --ahora 2026-12-21T12:00:00Z
```

`orquestar` devuelve `0` si el plan se completa (o queda parcial por una dependencia no continuable) y `2` si se rechaza o detiene; `programar` devuelve `0` si ejecuta o deduplica, `2` si bloquea/detiene y `1` si un trabajo termina en error. Ambos devuelven `1` ante archivos inválidos o ausentes. No hay tarea programada del sistema operativo: la ejecución periódica se invoca explícitamente desde el planificador del entorno autorizado.

## Pruebas

```powershell
python -B -m compileall -q red
python -B -m unittest tests.test_red_base tests.test_red_fase1 tests.test_red_fase2 tests.test_red_fase3 tests.test_red_fase4 tests.test_red_fase6 -v
```

`ejecutar` devuelve `0` si la acción se ejecuta (incluido un resultado `sin_datos`), `2` si el guardián, la aprobación o la parada la bloquean, y `1` ante error del adaptador, timeout o argumentos. La salida es JSON redactado con decisión, resultado, evidencia y cupo restante. `verificar` recalcula la huella del informe y comprueba la bitácora encadenada y los manifiestos; devuelve `2` si algo no cuadra.

`planificar` sigue disponible para evaluar alcance sin ejecutar y devuelve `0` si el guardián autoriza y `2` si deniega. Cada planificación o ejecución queda en `<datos>/auditoria.jsonl` con huella encadenada. El registro de práctica incluye adaptadores para las capacidades indicadas arriba; cualquier otra capacidad se bloquea por falta de adaptador.

## Reglas de seguridad del sistema Red

1. **Autorización primero.** Sin acta, ventana vigente y activo allowlist, no se planifica ni ejecuta nada.
2. **Deny-by-default.** Un activo, patrón de acción, host o recurso no listado se deniega.
3. **Escalera de modos.** `simulacion` solo laboratorio; `lectura` solo capacidades de lectura; `validacion` requiere aprobación en acciones marcadas; `ataque_controlado` es el único modo que admite explotación.
4. **No destructivo por defecto.** Sin DoS, sin exfiltración real, sin persistencia, sin borrado y sin ataques a terceros. Las pruebas usan cuentas y datos de prueba.
5. **Evidencia mínima y redactada.** Los secretos y credenciales nunca entran en configuración, prompts, logs ni Git.
6. **Trazabilidad.** Cada acción deja auditoría con actor, activo, capacidad, resultado y huella.
7. **Revisión humana.** Los hallazgos se validan de forma independiente y el responsable decide el cierre.

Ver [PLAN.md](PLAN.md) para el orden de construcción y [ARQUITECTURA.md](ARQUITECTURA.md) para los contratos.
