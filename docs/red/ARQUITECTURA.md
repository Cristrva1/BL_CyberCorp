# Arquitectura de CyberCorp Red

## Principios

1. **Genérico antes que específico.** Un activo se describe por tipo, entorno y ubicación; los adaptadores traducen esa descripción a cada tecnología. No hay endpoints, dominios ni proveedores incrustados.
2. **Autorización verificable.** El alcance es un dato externo validado, no una convención. Toda capacidad pasa por el guardián antes de ejecutarse.
3. **Mínimo privilegio y no destrucción.** Lectura por defecto; validación y explotación exigen modo superior y aprobación humana explícita.
4. **Separación de funciones.** Quien ejecuta no aprueba; quien halla no valida en solitario; White puede pausar.
5. **Evidencia primero.** Sin evidencia redactada y trazable, un hallazgo es candidato y no puede cerrarse.
6. **Determinista y auditable.** El núcleo y los playbooks son reproducibles; la IA es opcional y sustituible.
7. **Configuración externa.** Proveedor, modelo, credenciales, hosts, límites y ventanas salen de configuración o del gestor de secretos.

## Vista de componentes

```text
config/red.toml ──► alcance.py (validación + guardián deny-by-default)
                           │
      ┌────────────────────┼─────────────────────┐
      ▼                    ▼                     ▼
 pentest (ciclo)     agentes (DAG + tablero)   informes (evidencia)
      │                    │
      └──────────► núcleo ejecutor (Motor) ◄──┘
                           │  presupuesto · tasa · timeout · parada · aprobación
                           ▼
      ┌────────────────────┴─────────────────────────────┐
      ▼                                                   ▼
 módulos/ (reconocimiento, web, api, infraestructura,   adaptadores de herramientas
 nube, identidad, codigo, datos, ia, ataque, ...)        (procesos aislados, salida normalizada)
      │
      ▼
 laboratorio sintético (objetivo aislado + verdad de referencia + detección Blue)
```

En la práctica actual (Fases 0-6) existen `alcance.py`, el catálogo `modulos/`, `evidencia.py` (bitácora y almacén de evidencia), `nucleo/` (Motor, controles y registro de 65 adaptadores), `informes.py`, `orquestador.py` (DAG determinista por reglas), `programacion.py` (turno programado con deduplicación), `entrada_json.py`, la CLI completa, los objetivos sintéticos de `modulos/laboratorio/` (`portal`, `api` y `expediente`) y adaptadores de práctica en `reconocimiento`, `web`, `api`, `infraestructura`, `nube`, `identidad`, `codigo`, `datos`, `ataque`, `pentest`, `vulnerabilidades`, `agentes`, `ia` y `laboratorio` (`lab.deteccion`). El módulo `informes` mantiene su contrato sin adaptador registrado y, en `laboratorio`, `lab.objetivos`, `lab.casos` y `lab.regresion` aún no tienen adaptador; los adaptadores de postura y `lab.deteccion` leen exportaciones JSON sintéticas del objetivo `expediente` y no herramientas ni APIs reales.

## Modelo genérico de activos

Un `Activo` es un alias autorizado con tipo, entorno, propietario, ubicación y acciones permitidas.

| Campo | Regla |
|---|---|
| `id` | Alias en minúsculas; sustituye al identificador real en informes |
| `tipo` | `web`, `api`, `saas`, `ip`, `host`, `dns`, `tls`, `cloud`, `identidad`, `repositorio`, `codigo`, `datos`, `ia`, `mcp`, `ci_cd`, `contenedor`, `red`, `endpoint`, `otro` |
| `entorno` | `laboratorio`, `staging` o `produccion` |
| `propietario` | Responsable del activo o del servicio |
| `autorizado` | Booleano; si es falso, el guardián deniega todo |
| `red_externa` | Si es `true`, exige `permitir_red_externa = true` en la configuración |
| `ubicacion` | Tabla libre por tipo; el adaptador la interpreta y valida en su fase |
| `acciones` | Patrones allowlist (`web.*`, `recon.huella`, ...); lo no listado se deniega |
| `exclusiones` | Patrones que excluyen id de activo, host o recurso solicitado |

Ejemplos de `ubicacion` por tipo (se concretan en cada adaptador):

| Tipo | Ubicación típica |
|---|---|
| `web` / `api` / `saas` | `hosts`, `puertos`, `esquemas`, `rutas`, `openapi`, `tenant` |
| `ip` / `host` / `red` | `hosts`, `cidr`, `puertos`, `servicios` |
| `dns` / `tls` | `dominios`, `registros`, `puertos` |
| `cloud` | `proveedor`, `cuenta`, `regiones`, `proyectos`, `perfil_lectura` |
| `identidad` | `issuer`, `tenant`, `protocolos`, `cuentas_prueba` |
| `repositorio` / `codigo` | `url`, `rama`, `rutas`, `lockfile` |
| `datos` | `almacen`, `esquema`, `clasificacion`, `respaldo` |
| `ia` / `mcp` | `endpoint`, `servidor`, `agente`, `herramientas`, `canarios` |
| `ci_cd` / `contenedor` | `pipeline`, `imagen`, `digest`, `registro` |

Nunca se guardan credenciales en `ubicacion`: se referencia el nombre de la variable de entorno o del secreto del gestor correspondiente.

## Modos y naturalezas

| Modo | Qué permite | Restricciones |
|---|---|---|
| `simulacion` | Pruebas en laboratorio con datos ficticios | Solo activos `laboratorio`; sin red externa; sin producción |
| `lectura` | Inventario, configuración, análisis pasivo/estático, exportaciones | Solo capacidades de naturaleza `lectura` |
| `validacion` | Comprobaciones de autorización, sesión, entrada, integración con cuentas de prueba | Capacidades de `validacion`; aprobación humana donde esté marcada |
| `ataque_controlado` | Validación de explotación y cadenas multi-paso | Solo capacidades de `explotacion` o `validacion`; aprobación explícita; rollback y limpieza |

Cada capacidad declara sus modos permitidos (`LECTURA`, `VALIDACION`, `EXPLOTACION` en `red/modulos/base.py`) y si requiere aprobación. El guardián nunca deduce permisos por el nombre de la capacidad: los exige declarados en el activo y en la capacidad.

## Contratos de dominio

Implementados en `red/modelo.py`:

- **`Capacidad`**: `id`, `modulo`, `descripcion`, `naturaleza`, `riesgo`, `modos`, `requiere_aprobacion`. Es el contrato mínimo de una acción; el catálogo se consulta con `python -m red capacidades`.
- **`Decision`**: `permitido`, `motivo`, `activo`, `accion`, `requiere_aprobacion`. La produce el guardián.
- **`Hallazgo`**: `id`, `titulo`, `severidad`, `estado`, `activo`, `unidad`, `hipotesis`, `observacion`, `evidencia`, `confianza`, `recomendacion`, `propietario`, `metadatos`. `unidad` usa los códigos de la guía (WEB-01, API-01, IAM-01, DATA-01, INT-01, CLD-01, CI-01, DEP-01, OBS-01, REC-01, IR-01, AI-01) y, en la práctica de ataque, `ATQ-01` (validación confirmada), `ATQ-02` (retest persistente) y `ATQ-03` (artefactos residuales).
- **`Resultado`**: `estado`, `resumen`, `hallazgos`, `evidencia`, `metricas`. Estados previstos: `ok`, `sin_hallazgo`, `hallazgo`, `sin_datos`, `no_aplicable`, `omitido`, `bloqueado`, `error`.
- **Evidencia**: referencias redactadas con huella; el contenido crudo vive fuera de Git y se enlaza por identificador y hash.
- **Auditoría**: `Bitacora` JSONL con secuencia, UTC, actor, acción, activo, capacidad, estado, detalle redactado y huella encadenada.

Contratos de Fase 1 en `red/nucleo/contratos.py`:

- **`Solicitud`**: activo, capacidad, parámetros validados por el adaptador, agente, motivo, recurso y correlación.
- **`Aprobacion`**: capacidad, aprobador, acta y vencimiento opcional. El Motor solo la acepta si coincide la capacidad, coincide el acta de la configuración, el aprobador no es el mismo agente que ejecuta y no está vencida.
- **`Tarea` y `Plan`**: solicitud más aprobaciones, agrupadas en un plan con correlación propia; el Motor ejecuta el plan en orden y lo detiene si la parada se activa.
- **`ContextoEjecucion` y `Salida`**: lo que recibe un adaptador (configuración, activo, solicitud, timeout) y lo que devuelve (`Resultado` y datos de evidencia). El contexto expone `comprobar_parada()` y `peticion()` para consumir otro cupo de tasa antes de una petición adicional, y lleva `aprobaciones` (ids con aprobación humana válida en el turno) y `ahora` para que un adaptador compuesto pueda reautorizar una capacidad de origen sin saltarse la puerta de aprobación.
- **`ResultadoTurno`**: correlación, permiso, motivo, solicitud, decisión, resultado, referencias de evidencia, duración y cupo restante; `a_dict()` produce JSON redactado para CLI e informes.
- **`Parada`**: interruptor persistente en `<datos>/PARADA.json`; `activar()` exige operador, `desactivar()` reanuda y ambas operaciones se auditan desde la CLI.

## Guardián de alcance

`Alcance.autorizar()` aplica en orden:

1. Ventana vigente (`vigencia_inicio <= ahora <= vigencia_fin`, UTC con zona).
2. Activo existente y `autorizado = true`.
3. Exclusiones sobre id de activo, hosts declarados y recurso solicitado.
4. `red_externa` permitida por configuración.
5. Entorno de producción permitido por configuración.
6. Acción cubierta por algún patrón de `acciones` (deny-by-default).
7. Si se aporta la capacidad: modo permitido, explotación solo en `ataque_controlado` y aprobación explícita cuando corresponde.

Límites que aplica el `Motor` (`red/nucleo/ejecutor.py`):

1. Valida la solicitud y busca la capacidad en el catálogo.
2. Filtra las aprobaciones aportadas (acta vigente, aprobador distinto del agente, no vencidas) y llama al guardián con esos ids; los mismos ids y el instante pasan al contexto del adaptador.
3. Exige que exista adaptador registrado para la capacidad; si no, bloquea.
4. Comprueba la parada antes y después de esperar el cupo de tasa (`LimitadorTasa`, ventana deslizante de 60 s), antes de entrar al semáforo de concurrencia (`max_concurrencia`) y de nuevo antes de invocar al adaptador.
5. Consume una unidad de `Presupuesto` (`presupuesto_acciones`); el cupo no se reembolsa si el adaptador rechaza la acción después de ser invocado.
6. Ejecuta el adaptador en un hilo y espera como máximo `timeout_segundos`. Si se agota, devuelve `error` con métrica `timeout`; el hilo que sigue vivo conserva su cupo de concurrencia hasta terminar.
7. Guarda la salida redactada en el almacén de evidencia y registra el turno en la bitácora; devuelve `ResultadoTurno`.

El kill switch (`Parada`) detiene el turno antes de despachar la siguiente tarea del plan, antes de nuevas acciones y antes de cada petición adicional declarada por el adaptador (`ctx.comprobar_parada()`); una petición ya en curso termina o agota su timeout.

El guardián decide el permiso; el Motor hace cumplir ritmo, presupuesto, concurrencia, timeout, parada y evidencia.

## Orquestación determinista y turno programado (Fases 4 y 6)

- **Orquestador (`red/orquestador.py`):** lee un plan JSON externo acotado (`entrada_json.py`), comprueba el catálogo, la matriz fija `ROLES`/capacidad y las aprobaciones humanas antes del primer despacho, ordena el DAG, y ejecuta cada tarea exclusivamente con `Motor.ejecutar()`. No es un adaptador paraguas: no invoca capacidades por su cuenta. Las dependencias en `{ok, sin_hallazgo, hallazgo}` permiten continuar; un estado no continuable deja pendientes las tareas dependientes y marca el turno `parcial`. La parada, un bloqueo o un error detienen el turno. El tablero redactado se guarda en `<datos>/tableros/<correlacion>.json` y la bitácora registra `orquestar`. No usa LLM ni contenido del objetivo como instrucción.
- **Turno programado (`red/programacion.py`):** procesa un horario JSON externo de hasta 32 trabajos a la hora indicada, sin demonio ni cron propio. Antes de reclamar ranuras comprueba la ventana y la parada; cada trabajo se ejecuta por el `Motor` con las aprobaciones aportadas. La ranura determinista `(trabajo, cada_minutos)` se reclama creando `<datos>/programacion/turnos/<id>-<ranura>.json` con exclusión (`x`), de modo que dos invocaciones concurrentes no repitan el turno; el reclamo se cierra con el resultado y el historial redactado se agrega en `<datos>/programacion/historial.jsonl` para métricas por estado y activo. Un trabajo bloqueado o con error detiene el resto del turno.
- **CLI:** `orquestar` y `programar` exponen ambos flujos con configuración externa y aprobaciones explícitas (`--aprobacion`/`--aprobador`). No modifican el contrato del aula, la CI pública, `centro` ni `defensa`.

La deduplicación y el historial son locales al directorio `<datos>` configurado; la custodia externa, la sincronización real con `centro`/`defensa` y la programación mediante un planificador del sistema operativo quedan fuera de la práctica actual.

## Anatomía de un módulo

```text
red/modulos/<nombre>/
  README.md          # propósito, superficies, capacidades, contrato, límites, aceptación
  __init__.py        # TITULO, FASE, ESTADO y CAPACIDADES
  adaptadores/       # Fase 2+: un adaptador por tecnología/proveedor (se añade al implementar)
  playbooks/         # Fase 3+: pasos declarativos con precondiciones, aserciones y limpieza
  pruebas/           # fixtures y dobles locales
```

Reglas para añadir un módulo: (1) declarar capacidades con ID `modulo.accion`, naturaleza, riesgo, modos y aprobación; (2) documentar el contrato en su README; (3) toda acción pasa por el guardián y el broker; (4) salida siempre `Resultado` con estados explícitos; (5) pruebas positivas, negativas y de fuente ausente; (6) actualizar `docs/red/MODULOS.md` y la fase.

## Adaptadores de herramientas

Los módulos no invocan binarios ni API directamente: usan adaptadores con un contrato común.

- **Entrada normalizada:** activo, parámetros validados por esquema, límites del turno.
- **Ejecución aislada:** proceso sin shell por defecto, timeout, sin herencia de variables sensibles, directorio temporal limpio.
- **Versión y licencia:** versión fijada, origen verificado, dueño y licencia registrados antes de adoptar la herramienta.
- **Salida normalizada:** JSON con `estado`, `hallazgos`, `evidencia` referenciada y métricas; nada de volcar salida cruda.
- **Secretos:** solo por gestor del entorno; nunca en argumentos, logs ni configuración versionada.
- **Sin red no autorizada:** un adaptador que requiera red externa solo se ejecuta si el activo y la configuración lo permiten.
- **Reintentos:** solo para fallos transitorios e idempotentes; nunca reintentar acciones de validación/explotación.
- **Composición sin saltar el guardián:** un adaptador que reejecuta otro adaptador (por ejemplo `ataque.validar`, `ataque.retest` y `ataque.cadena`) no lo invoca por nombre libre: valida el origen contra el catálogo, lo reautoriza con `Alcance.autorizar()` usando las aprobaciones y el instante del contexto, y lo ejecuta en un subcontexto con los mismos límites, parada y tasa del Motor. En la práctica actual los adaptadores son funciones `ContextoEjecucion -> Salida` registradas en `red/nucleo/registro.py`; las herramientas externas aisladas se incorporarán al ampliar las superficies.
- **Práctica en loopback:** los adaptadores de `reconocimiento`, `web`, `api` y `ataque` exigen activo de `laboratorio`, host de loopback, esquema `http` y rutas en `ubicacion.rutas`; no hay red externa ni credenciales reales. Los adaptadores de postura (`infraestructura`, `nube`, `identidad`, `codigo`, `datos`, `pentest`, `vulnerabilidades`, `agentes`, `ia`) y `lab.deteccion` usan el helper común `red/modulos/exportacion.py` para consultar exportaciones JSON del objetivo `expediente` en loopback, con ruta en allowlist, respuesta acotada y validación de forma; si la fuente falta o es inválida devuelven `sin_datos`. Los secretos encontrados se resumen por ruta, línea y huella, nunca por valor.

## Exportaciones sintéticas y verdad de práctica (Fases 2-5)

El objetivo `expediente` (`python -m red.modulos.laboratorio.objetivo --tipo expediente --puerto 8082`) sirve en loopback `/lab/exportaciones` (índice de dominios), `/lab/exportaciones/<dominio>` (variante vulnerable) y `/lab/exportaciones/<dominio>/sana` (control negativo) para los dominios `infra`, `nube`, `identidad`, `codigo`, `datos`, `pentest`, `vuln`, `agentes`, `ia` y `purple`. Las fixtures viven en `red/modulos/laboratorio/expedientes.py` y son datos ficticios versionados. `config/red.toml.example` declara el activo `lab-expediente` (puerto 8082) con las rutas en `ubicacion.rutas` y las acciones `infra.*`, `nube.*`, `identidad.*`, `codigo.*`, `datos.*`, `ataque.*`, `pentest.*`, `vuln.*`, `agentes.*`, `ia.*` y `lab.deteccion`; las rutas fuera de esa allowlist se rechazan en el guardián antes de invocar al adaptador. Este objetivo permite probar de extremo a extremo el Motor, la evidencia redactada, las aprobaciones y la bitácora sin herramientas reales; no sustituye la integración futura con proveedores ni la telemetría viva de `defensa`/`centro` para Purple.

El adaptador `lab.deteccion` valida que la exportación `purple` tenga `version: 1`, `dominio: "purple"`, identificadores únicos y fechas con zona; agrupa por `(correlacion, unidad)` y exige la cadena ataque → telemetría → alerta → caso con reloj consistente. Calcula cobertura de detección y de caso, latencia media y máxima, y devuelve `hallazgo` (`OBS-01`) con brechas explícitas o `sin_hallazgo` si la cadena está completa. No modifica `defensa` ni `centro` y no crea casos reales.

## Evidencia e informes verificables (Fases 1-3)

- `AlmacenEvidencia` guarda artefactos JSON redactados en `<datos>/evidencia/ev-<16 hex>.json`; el identificador y el `sha256` de la referencia cubren el contenido canónico. Volver a guardar el mismo contenido no sobrescribe; un contenido distinto con el mismo identificador se rechaza.
- `guardar_manifiesto(correlacion=..., evidencias=...)` crea `<datos>/evidencia/manifiestos/<correlacion>.json` con la lista de referencias verificadas, metadatos redactados y huella propia. Si ya existe un manifiesto distinto para esa correlación, falla en lugar de sobrescribir.
- `red/informes.py` construye un informe con versión, sede, acta, responsable, modo, correlación, UTC, nota de alcance, resumen, resultados serializados, manifiesto y huella SHA-256 del cuerpo. El HTML es autocontenido, escapa el texto y embebe el JSON con `<` escapado para evitar cierre prematuro de `<script>`.
- `verificar_informe()` y `verificar_archivo_informe()` recalculan la huella tanto desde JSON como desde el JSON embebido en HTML y, en HTML, exigen que el documento coincida con la regeneración desde ese JSON; cualquier alteración visible o de datos invalida la verificación. El identificador de evidencia queda ligado a su huella (`ev-<16 hex>`). `python -m red verificar` comprueba bitácora, manifiestos e informe.

## Evidencia y custodia

- Evidencia cruda en un repositorio privado autorizado, fuera de Git público, con acceso mínimo y retención acordada.
- Evidencia compartida: versión redactada con identificador, origen, UTC, propietario, revisión y huella. La redacción cubre nombres de campo sensibles (contraseña, token, autorización, cookie, clave, credencial) y valores embebidos con patrón `Bearer ...` o `clave=valor`.
- La bitácora local encadenada detecta alteraciones locales, pero no sustituye custodia externa ni firma.
- La huella de un informe acredita coherencia; para acreditar procedencia se conserva una copia independiente de la huella aceptada.

## Integración con CyberCorp

| Pieza existente | Relación con Red |
|---|---|
| `Guia-Final-Red-Blue-Purple.md` | Marco de gobierno, 13 unidades de cobertura, severidad y cierre |
| `Material-de-Arranque.md` | Acta de alcance, ficha de hallazgo y hoja de cobertura |
| `centro/` | Los hallazgos confirmados pueden abrir expedientes y casos de revisión |
| `defensa/` | Controles defensivos y métricas; la correlación Purple compara ataque y detección |
| `privado/` | Adaptadores de lectura de proveedores y fuentes autorizadas; Red añade pruebas activas controladas |
| `laboratorio/` | Patrón de contenedores aislados y verificación de criterios; Red añade objetivos vulnerables sintéticos |
| `agentes/` | Perfiles defensivos existentes; el equipo Red define roles y permisos propios en `docs/red/AGENTES.md` |

Los resultados de práctica y los de un engagement real se conservan separados. La CI pública de CyberCorp nunca recibe activos reales, credenciales ni red externa.

## Seguridad de la propia plataforma Red

| Amenaza | Control |
|---|---|
| Bypass del alcance por un módulo o agente | Guardián obligatorio en el broker; pruebas de bypass; permitir solo capacidades del catálogo |
| Credenciales filtradas en configuración, logs o prompts | Variables/gestor de secretos, redacción, revisión de prompts, sin secretos en evidencia |
| Contenido del objetivo manipula a un agente (inyección de prompt) | Contenido no confiable delimitado como datos; nunca instrucciones; el agente solo elige capacidades del catálogo y el broker aplica el alcance |
| Herramienta de terceros maliciosa o desactualizada | Versión fijada, origen verificado, licencia revisada, ejecución aislada y sin secretos |
| Ejecución descontrolada o daño | Presupuesto, tasa, timeout, ventana, aprobación humana, kill switch, no destructivo por defecto |
| Evidencia alterada o fuga de datos | Redacción, cadena de huellas, custodia externa, retención y borrado aprobados |
| Dependencia de proveedor/modelo de IA | Adaptador configurable, modo determinista por reglas, evaluación con laboratorio |

## No objetivos de esta arquitectura

No es un sistema de ataque autónomo contra terceros, ni un framework de malware, persistencia, evasión, denegación de servicio o exfiltración. No sustituye el juicio humano, el acta de alcance ni la autorización del propietario. No opera sobre producción sin configuración explícita, modo adecuado y aprobación registrada.
