# Plan de construcción por fases · CyberCorp Red

El objetivo es una capa Red **genérica** (cualquier app, SaaS, API, IP, host, nube, identidad, repositorio, datos o agente), **modular** y **supervisada por personas**, que permita descubrir, validar y documentar debilidades sobre activos propios autorizados. Cada fase deja artefactos verificables y no adelanta trabajo de la siguiente.

## Resumen de fases

| Fase | Nombre | Resultado principal | Estado |
|---|---|---|---|
| 0 | Gobierno, contrato y bases | Modelo, alcance, bitácora, catálogo de módulos, CLI y pruebas | **Bases creadas** |
| 1 | Núcleo ejecutable y laboratorio sintético | Ejecutor con presupuesto, parada y evidencia; objetivos vulnerables aislados | **Implementada (práctica en loopback)** |
| 2 | Módulos de lectura y descubrimiento | 8 superficies en modo lectura con adaptadores y hallazgos normalizados | **Práctica en loopback (adaptadores en las 8 superficies sobre exportaciones sintéticas)** |
| 3 | Validación controlada, pentest y vulnerabilidades | Validación aprobada, ciclo de engagement, ciclo de vida del hallazgo y retest | **Práctica en loopback (ataque, pentest y vulnerabilidades con adaptadores)** |
| 4 | Equipo multiagente de ataque | Orquestador, especialistas, revisor independiente y guardián | **Práctica en loopback (adaptadores sobre exportaciones sintéticas y orquestador determinista por reglas; sin LLM)** |
| 5 | Cobertura avanzada: IA/MCP, nube, cadenas y Purple | Pruebas de IA/MCP, nube multi-proveedor, cadenas controladas y correlación Blue | **Práctica en loopback (IA/MCP, nube, cadenas y Purple sobre exportaciones; proveedores reales y restauración aislada pendientes)** |
| 6 | Operación continua y adopción | Ejecución programada autorizada, custodia, métricas y aceptación en infraestructura | **Práctica en loopback (turno programado con deduplicación, bloqueo por pausa/vencimiento e historial de métricas)** |

## Fase 0 · Gobierno, contrato y bases

**Objetivo.** Fijar el lenguaje común, los límites de seguridad y el esqueleto de todos los componentes sin ejecutar acciones ofensivas.

**Entregables.**
- Plan, arquitectura, diseño multiagente, catálogo de módulos y ADR 0001.
- Paquete `red/` con modelo de dominio genérico y configuración TOML estricta.
- Guardián de alcance con ventana UTC, allowlist, exclusiones, modos y aprobación humana.
- Bitácora JSONL encadenada y redacción de campos sensibles.
- 15 módulos separados con capacidades declarativas y estado `base`.
- CLI de consulta y planificación sin ejecución.
- Pruebas de configuración inválida, alcance, modos, evidencia y CLI.

**Criterio de aceptación.** Las pruebas pasan; no hay código de red ni ejecución de ataques; la configuración inválida se rechaza; toda planificación denegada o permitida queda auditada; el contrato del aula y la CI pública no se modifican.

## Fase 1 · Núcleo ejecutable y laboratorio sintético

**Estado: implementada como práctica en loopback.** Ver `docs/red/README.md` y `tests/test_red_fase1.py`.

**Objetivo.** Tener un ejecutor confiable y un blanco propio, aislado y medible, antes de tocar activos reales.

**Entregables.**
- `red/nucleo/`: `Motor` mediado con `Solicitud`, `Aprobacion`, `Tarea`/`Plan`, `ResultadoTurno`, presupuesto de acciones, límite de tasa por ventana deslizante, concurrencia máxima, timeout por hilo, interruptor de parada persistente (`PARADA.json`) y puerta de aprobación humana (acta vigente, sin autoaprobación, vencimiento comprobado).
- Almacén de evidencia (`AlmacenEvidencia` en `red/evidencia.py`): artefactos `ev-<huella>` redactados, referencias `{id, sha256}` y manifiesto de ejecución por correlación con huella.
- `red/informes.py`: informe JSON canónico con huella SHA-256, HTML autocontenido con el JSON embebido, guardado sin sobrescritura y verificación con detección de alteración.
- `laboratorio` sintético en `red/modulos/laboratorio/`: dos objetivos HTTP en loopback (`portal` con `/portal` y `/portal/sano`; `api` con `/api/notas/<id>` y `/api/sanas/notas/<id>`) y `verdad.json` con casos positivos y controles negativos. Se ejecutan como servidores locales en proceso, sin red externa ni datos reales.
- Adaptadores de práctica: `web.cabeceras` (lectura) y `api.autorizacion` (validación con aprobación), con allowlist de rutas y verificación de loopback.
- CLI: `ejecutar`, `parar`, `reanudar` y `verificar`, además de los comandos de Fase 0; configuración de ejemplo con `lab-web` y `lab-api`.

**Criterio de aceptación.** Ejecución solo en loopback/laboratorio; el kill switch detiene el turno; la evidencia se verifica; un caso conocido produce el hallazgo esperado y un control negativo no produce falso positivo; pruebas deterministas y sin red externa.

**Comprobado en Fase 1.** Los criterios anteriores se cubren en `tests/test_red_fase1.py`: verdad de referencia de portal y API (positivo con hallazgo `WEB-02`/`API-01`, negativo sin hallazgo), host fuera de loopback rechazado, parada persistente y parada durante un plan, presupuesto, tasa, concurrencia, timeout, aprobación válida e inválida, redacción, manipulación de evidencia/manifiesto/informe y comandos CLI. El aislamiento por contenedores con imagen fijada por digest queda reservado para cuando el laboratorio ejecute herramientas reales; los objetivos de Fase 1 no abren sockets fuera de `127.0.0.1` ni usan red externa.

## Fase 2 · Módulos de lectura y descubrimiento

**Estado: práctica en loopback.** Implementados los adaptadores de práctica de `reconocimiento`, `web`, `api`, `infraestructura`, `nube`, `identidad`, `codigo` y `datos` (`tests/test_red_fase2.py` y `tests/test_red_fase4.py`, y casos añadidos a `verdad.json` para portal/API). Las superficies nuevas operan sobre exportaciones sintéticas servidas por el objetivo `expediente` en loopback; no usan herramientas ni proveedores externos.

**Objetivo.** Cubrir el inventario y la postura observable sin explotar nada. Es la base de cualquier pentest y la entrada para los agentes.

**Alcance por módulo.**
- `reconocimiento`: inventario normalizado, superficie declarada, huella pasiva, TLS, OSINT acotado.
- `web`: cabeceras de seguridad, cookies, CSP, CORS y configuración observable.
- `api`: ingesta de contrato OpenAPI/GraphQL/gRPC y revisión de configuración.
- `infraestructura`: inventario IP/host, puertos autorizados con tasa limitada, DNS/correo, configuración de red.
- `nube`: inventario, IAM de lectura, exposición, línea base/IaC y auditoría.
- `identidad`: inventario, MFA, ciclo de altas/bajas y análisis de privilegios.
- `codigo`: SAST, secretos, SBOM/dependencias, IaC/contenedores/CI y procedencia.
- `datos`: mapa, cifrado, ciclo de vida y postura de respaldo (sin restauración aún).

**Entregables.** Contrato de adaptador de herramienta, conectores de lectura por proveedor, normalización a `Hallazgo`, estados separados `sin_hallazgo`, `sin_datos` y `no_aplicable`, fixtures y pruebas positivas/negativas, documentación de límites y licencias.

**Criterio de aceptación.** Cada capacidad de lectura declarada tiene adaptador o devuelve `no_aplicable` con motivo; toda petición pasa por el guardián; no hay secretos en evidencia; cada módulo tiene pruebas con datos ficticios y un caso de fuente ausente.

**Comprobado en Fase 2 (práctica en loopback).** `recon.inventario`, `recon.superficie` y `recon.huella` tienen adaptador; `recon.tls` y `recon.osint` devuelven `no_aplicable` con motivo. Las cinco capacidades de `web` (`cabeceras`, `sesion`, `autorizacion`, `entrada`, `logica`) y las cinco de `api` (`contrato`, `configuracion`, `autorizacion`, `entrada`, `integraciones`) tienen adaptador, caso positivo, control negativo y caso en la verdad de referencia; las que exigen aprobación la siguen exigiendo en el Motor. `infraestructura` (`inventario`, `servicios`, `dns`, `configuracion`, `acceso`), `nube` (`inventario`, `iam`, `exposicion`, `configuracion`, `auditoria`), `identidad` (`inventario`, `mfa`, `ciclo`, `flujos`, `permisos`), `codigo` (`estatico`, `secretos`, `dependencias`, `iac`, `cadena`) y `datos` (`mapa`, `exposicion`, `cifrado`, `respaldo`, `ciclo`) tienen adaptadores que leen exportaciones sintéticas del objetivo `expediente` (variantes vulnerable y `sana`), con hallazgos `INF-01..INF-04`, `CLD-01`, `IAM-01`, `INT-01`, `CI-01`, `DEP-01`, `DATA-01`, `REC-01` y `OBS-01`. `codigo.secretos` guarda solo ruta, línea y huella del secreto ficticio, nunca su valor. Se prueban además `sin_datos` con superficie incompleta y fuente ausente (puerto cerrado), el rechazo de rutas fuera de `ubicacion.rutas`, la denegación por falta de aprobación (`infra.acceso`, `identidad.flujos`, `datos.exposicion`, `datos.respaldo`) y la evidencia redactada sin valor de cookie. Las herramientas reales y proveedores externos quedan para sus fases.

## Fase 3 · Validación controlada, pentest y vulnerabilidades

**Estado: práctica en loopback.** Implementados `ataque.validar`, `ataque.retest`, `ataque.limpieza` y `ataque.cadena` (cadena controlada de 1 a 5 pasos, solo en modo `ataque_controlado`, con aprobación por paso y validación completa previa). `pentest` (`acta`, `plan`, `ejecutar`, `parada`, `informe`) y `vulnerabilidades` (`ingesta`, `correlacion`, `severidad`, `seguimiento`, `metricas`) tienen adaptadores sobre exportaciones sintéticas del objetivo `expediente`; `datos.respaldo` valida la postura y la restauración aislada declarada en la exportación, sin montar respaldos reales. Ver `tests/test_red_fase3.py` y `tests/test_red_fase4.py`.

**Objetivo.** Convertir candidatos en hallazgos verificados y gestionar el ciclo completo con aprobación humana.

**Entregables.**
- `ataque`: validación mínima, reversible y con limpieza; control de radio de impacto; aprobación explícita; modo `ataque_controlado`.
- `pentest`: ciclo de engagement (`acta → plan → ejecución aprobada → parada/reanudación → informe`) y plantillas de las 13 unidades de cobertura.
- `vulnerabilidades`: ingesta multipropósito, deduplicación, severidad con CVSS e impacto, responsable, excepción con vencimiento y retest.
- `datos`: restauración de respaldo en entorno aislado y verificación de integridad.
- Informe ejecutivo/técnico y cadena de custodia.

**Criterio de aceptación.** Ninguna validación se ejecuta sin aprobación; toda prueba tiene rollback o limpieza verificada; un hallazgo no cierra sin retest y verificador independiente; los playbooks no pueden salir del alcance; informes verificables por huella.

**Comprobado en Fase 3 (práctica en loopback).** `ataque.validar` exige modo `ataque_controlado` y aprobación humana, reejecuta el adaptador de origen solo tras reautorizarlo con `Alcance.autorizar()` y devuelve el hallazgo `confirmado` (`ATQ-01`) o `sin_hallazgo`; un origen que exige aprobación no se ejecuta con la sola aprobación de `ataque.validar`. `ataque.retest` distingue persistente (`hallazgo` con estado `retest`, `ATQ-02`) y remediado (`sin_hallazgo` con `remediado: True`). `ataque.limpieza` verifica y revierte los artefactos sintéticos de los objetivos (hallazgo `ATQ-03` si quedan residuales; estado cero si se limpian). `ataque.cadena` valida y reautoriza toda la cadena antes del primer paso, compone entre 1 y 5 capacidades no-`ataque.*` con adaptador, acumula hallazgos y se detiene si un paso devuelve un estado no continuable; rechaza pasos sin adaptador (`no_aplicable` sin ejecutar nada), capacidades fuera de allowlist o sin su aprobación propia. También se cubren CLI con parámetros JSON, informe verificable, evidencia redactada y bitácora encadenada. El ciclo de engagement, el ciclo de vida de vulnerabilidades y la correlación Purple quedan en las fases siguientes.

## Fase 4 · Equipo multiagente de ataque

**Estado: práctica en loopback.** Los adaptadores de `agentes` (`orquestar`, `especialista`, `revisar`, `guardian`, `evaluar`) evalúan exportaciones sintéticas de orquestación, permisos, revisión independiente, guardián y métricas contra verdad. Además, `red/orquestador.py` implementa un orquestador determinista por reglas (sin LLM): valida un DAG JSON externo de hasta 32 tareas, asigna especialistas por regla, aplica la matriz fija de permisos antes del primer despacho, exige aprobaciones humanas válidas (sin autoaprobación), despacha cada tarea únicamente a través del `Motor`, guarda un tablero redactado en `<datos>/tableros/<correlacion>.json` y se detiene ante parada, bloqueo o error. Ver `tests/test_red_fase4.py` y `tests/test_red_fase6.py`.

**Objetivo.** Escalar la búsqueda de vulnerabilidades con especialistas que proponen, ejecutan mediante el broker de capacidades y se revisan entre sí, sin saltarse el alcance.

**Entregables.**
- Orquestador de grafo de tareas (DAG) y tablero compartido (hechos, hipótesis, candidatos, evidencia, decisiones).
- Roles: coordinador, estratega, especialistas por superficie, validador, escribano de evidencia, revisor independiente, guardián/White con veto y redactor.
- Matriz de permisos por agente y capacidad; presupuestos por tarea; salida JSON validada.
- Modo determinista por reglas y adaptador opcional de modelo (proveedor/modelo por configuración, nunca fijos en código).
- Evaluación contra el laboratorio sintético: precisión, cobertura, falsos positivos, abstención, latencia y desacuerdo.

**Criterio de aceptación.** Un agente no puede invocar herramientas fuera de su matriz ni ampliar alcance; ningún agente aprueba su propio hallazgo; desacuerdos y baja confianza van a revisión humana; toda decisión es reproducible y auditada; pruebas de inyección de prompt sobre contenido del objetivo no cambian el plan.

**Comprobado en Fase 4 (orquestador).** `red/orquestador.py` y `python -m red orquestar` validan un plan JSON externo (claves y tamaños acotados; 1-32 tareas; dependencias sin ciclos ni duplicados), rechazan el plan completo antes del primer despacho si un rol no existe, la capacidad no está en su matriz o falta una aprobación válida (acta, vencimiento y aprobador distinto del agente), y ordenan el DAG de forma determinista. Cada tarea se ejecuta con `Motor.ejecutar()`; las tareas dependientes no se despachan si una dependencia devuelve un estado no continuable, la parada activa (antes o durante el turno) cancela lo pendiente, y un bloqueo o error detiene el resto. El tablero resultante no incluye contenido crudo del objetivo, redacta parámetros sensibles, referencia evidencia verificable y se guarda en `<datos>/tableros/`; la bitácora registra el evento `orquestar`. Las pruebas incluyen DAG positivo, control de permisos, aprobaciones, dependencia `no_aplicable`, parada, plan inválido, reproducibilidad byte a byte del tablero con el mismo plan/instante y texto de inyección tratado como dato. Detalles en `tests/test_red_fase6.py` y ADR 0005.

## Fase 5 · Cobertura avanzada: IA/MCP, nube, cadenas y Purple

**Estado: práctica en loopback (parcial).** `ia` (`inventario`, `permisos`, `inyeccion`, `fuga`, `auditoria`) evaluúa exportaciones sintéticas con casos de inyección y canarios; `nube` amplía inventario, IAM, exposición, configuración y auditoría. `ataque.cadena` ya ejecuta cadenas controladas de práctica y `lab.deteccion` correlaciona la exportación Purple (ataque sintético → telemetría → alerta → caso en `defensa`/`centro`) con cobertura, latencia y brechas, usando una variante vulnerable y un control sano. Siguen pendientes los adaptadores multi-proveedor reales, la restauración aislada real de respaldos y la correlación Purple con telemetría viva de `defensa`/`centro`. Ver `tests/test_red_fase3.py` y `tests/test_red_fase4.py`.

**Objetivo.** Cubrir superficies emergentes y conectar el ataque con la detección defensiva.

**Entregables.**
- `ia`: inventario de modelos/agentes/MCP, permisos y aislamiento, inyección directa/indirecta con casos sintéticos, fuga con canarios, auditoría y guardrails.
- `nube`: adaptadores multi-proveedor con permisos de solo lectura por defecto; exposición e IAM profundos; contraste con IaC.
- `datos`: exposición con objetos de prueba, retención, borrado y evidencias minimizadas.
- `ataque`: cadenas multi-paso controladas, con canarios, sin persistencia ni daño, aprobación por paso y limpieza.
- Correlación Purple: ataque sintético → telemetría → alerta → caso en `centro`/`defensa`; métricas de detección.

**Criterio de aceptación.** Producción exige configuración explícita, modo adecuado y aprobación humana; ninguna prueba deja datos reales exfiltrados; los canarios permiten detectar fuga sin exponer secretos; las cadenas se revierten y documentan; benchmarks del laboratorio se repiten.

## Fase 6 · Operación continua y adopción

**Estado: práctica en loopback (parcial).** `red/programacion.py` y `python -m red programar` procesan un horario JSON externo de hasta 32 trabajos con el `Motor`: bloquean todo el turno si la ventana no está vigente o la parada está activa, reclaman cada ranura `(trabajo, periodo)` con creación exclusiva antes de ejecutar para deduplicar turnos, exigen aprobaciones humanas por capacidad cuando corresponde, detienen el turno si un trabajo queda bloqueado o falla, y guardan reclamos e historial redactado en `<datos>/programacion/`. La agregación histórica devuelve registros, ejecutados, duplicados, bloqueados, errores, hallazgos, tasa de ejecución y desglose por estado y activo. No hay demonio ni tarea programada del sistema operativo: cada invocación es un turno explícito. Siguen pendientes la sincronización real de hallazgos con `centro`/`defensa`, la custodia externa, la retención/borrado aprobados, la revocación de accesos y la aceptación en infraestructura.

**Objetivo.** Operar la capa Red con el mismo rigor que la defensa: programación autorizada, deriva, custodia y mejora medible.

**Entregables.**
- Ejecuciones programadas solo sobre alcance vigente y aprobado, con deduplicación de turnos y bloqueo por pausa/vencimiento.
- Sincronización de hallazgos con `centro` (expedientes) y `defensa` (controles), conservando denominadores separados.
- Custodia externa de evidencia, retención, borrado aprobado y revocación de accesos.
- Métricas: cobertura por unidad, hallazgos confirmados, tasa de falsos positivos, tiempo a remediación, retest aprobados.
- Formación de mesa Purple y aceptación en infraestructura aislada del cliente.

**Criterio de aceptación.** El mismo artefacto se verifica en dos sedes; la evidencia se custodia y recupera; la revocación de claves y permisos se prueba; las métricas tienen denominador y periodo; un responsable humano firma la aceptación.

**Comprobado en Fase 6 (práctica en loopback).** `tests/test_red_fase6.py` cubre ejecución de un horario con trabajo positivo y control, deduplicación por ranura incluso con reclamo previo o ejecución en el mismo periodo, avance a una ranura nueva, bloqueo por ventana futura o vencida sin reclamar ranuras, bloqueo por parada preexistente y parada activada durante el turno, bloqueo por falta de aprobación con reintento deduplicado, aprobación válida, horario inválido y fuente ausente, métricas históricas con denominadores y CLI `programar`/`orquestar`. Los reclamos y el historial viven fuera de Git en `<datos>/programacion/`; no se modifican `centro`, `defensa`, el contrato del aula ni la CI pública.

## Trabajo transversal

| Área | Qué se exige en todas las fases |
|---|---|
| Gobierno | Acta versionada, alcance, ventana, exclusiones, contacto de emergencia, pausa y cierre |
| Seguridad de la plataforma | Credenciales fuera de Git, mínimo privilegio, aislamiento de ejecutores, dependencias fijadas y revisadas |
| Datos | Minimización, redacción, retención, evidencias fuera del repositorio público |
| Pruebas | Objetivos ficticios y dobles; nunca red externa en CI pública; casos negativos y de fuente ausente |
| Documentación | Cada módulo actualiza su README, su contrato y la fase en la tabla de estado |
| Agentes | Autor y verificador separados; salida estructurada; abstención ante evidencia insuficiente |

## Definición de terminado por módulo

Un módulo pasa de `base` a implementado cuando: (1) su README describe contrato, límites y evidencia; (2) cada capacidad tiene adaptador o `no_aplicable`; (3) el guardián cubre sus acciones y pruebas; (4) existen pruebas positivas, negativas y de fuente ausente; (5) la evidencia se redacta y verifica; (6) se documentan versión, licencia y dueño de herramientas; (7) un revisor independiente contrasta un caso de laboratorio.

## Riesgos y mitigaciones

| Riesgo | Mitigación |
|---|---|
| Escape de alcance o activo no autorizado | Guardián deny-by-default, allowlist, exclusiones, validación en cada acción, pruebas de bypass |
| Acción destructiva o pérdida de servicio | Modos, aprobación humana, límites de tasa, ventana, kill switch, cero payloads destructivos |
| Fuga de secretos o datos reales | Redacción, canarios, evidencia mínima, fixtures sintéticos, revisión de logs y prompts |
| Agente manipulado por contenido del objetivo | Contenido no confiable delimitado, sin instrucciones del objetivo, broker de herramientas, permisos fijos fuera del prompt |
| Dependencia de herramienta o modelo | Adaptadores intercambiables, versión fijada, alternativa local, proveedor/modelo por configuración |
| Falsos positivos o cierre prematuro | Verificación independiente, estados explícitos, retest, excepciones con vencimiento |

## Fuera de alcance de la práctica actual (Fases 0-6)

No se implementan todavía: escaneo de red, peticiones HTTP fuera de objetivos de práctica en loopback, explotación fuera del laboratorio, persistencia, evasión, movimiento lateral, exfiltración, credenciales reales, cadenas multi-paso fuera de los adaptadores de práctica, agentes LLM conectados, integración con proveedores externos ni programación automática en un demonio del sistema operativo (la Fase 6 se invoca explícitamente con `python -m red programar`). Los adaptadores de postura (infraestructura, nube, identidad, código, datos, pentest, vulnerabilidades, agentes, IA, Purple) leen exportaciones sintéticas servidas en loopback por el objetivo `expediente`, no herramientas ni APIs reales; `ataque.cadena` solo compone esos adaptadores en loopback. Tampoco hay custodia externa de evidencia, sincronización real con `centro`/`defensa`, restauración aislada real de respaldos ni aceptación firmada en infraestructura de cliente. Cualquier ampliación sigue el orden de fases y requiere revisión de arquitectura y de seguridad.
