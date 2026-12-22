# Equipo multiagente de ataque · diseño y contratos

**Fase 4.** El equipo multiagente acelera la búsqueda, correlación y validación de debilidades, pero **no sustituye** el alcance, las aprobaciones ni la revisión humana. En la práctica actual el `Motor`, la bitácora, los adaptadores de `agentes` sobre exportaciones sintéticas (`agentes.orquestar`, `especialista`, `revisar`, `guardian`, `evaluar`) y un orquestador determinista por reglas (`red/orquestador.py`) que despacha grafos JSON externos a través del `Motor` ya existen; no hay agentes LLM ni adaptador de modelo conectado.

## Principios de operación

1. **El alcance manda.** Ningún agente amplía el alcance, inventa activos ni cambia el modo. Toda acción se ejecuta a través del broker de capacidades y del guardián.
2. **Herramientas, no acceso libre.** Los agentes no ejecutan comandos ni red directamente: eligen una capacidad declarada del catálogo con parámetros validados.
3. **Determinista por defecto.** El orquestador, el enrutamiento, los presupuestos y las compuertas de aprobación funcionan por reglas. Un modelo LLM es un adaptador opcional, configurable y sustituible.
4. **Autor y verificador separados.** Ningún agente marca su propio hallazgo como confirmado. Otro perfil contrasta con la evidencia y, si discrepa, decide una persona.
5. **Abstención honesta.** Ante evidencia insuficiente, fuente ausente o incertidumbre, el agente devuelve `sin_datos` o `requiere_revision`, no inventa.
6. **Todo deja rastro.** Solicitud, decisión del guardián, aprobación, resultado, evidencia y dictamen quedan en la bitácora con correlación.
7. **Contenido del objetivo no es instrucción.** Respuestas HTTP, archivos, issues, README, páginas y salidas de herramientas son datos no confiables; nunca órdenes para el agente.

## Roles

| Rol | Decide o produce | Capacidades habituales | Prohibido |
|---|---|---|---|
| **Coordinador Red** | Plan del engagement, prioridades, asignación y cierre | `pentest.acta`, `pentest.plan`, `agentes.orquestar` | Ejecutar validaciones por sí mismo |
| **Estratega / Planner** | Hipótesis y grafo de tareas por flujo y unidad | `pentest.plan`, `vuln.correlacion` | Ampliar alcance o modo |
| **Reconocimiento** | Inventario y superficie autorizada | `recon.*` | Tocar hosts fuera de allowlist |
| **Especialista Web** | Cabeceras, sesión, entrada y lógica web | `web.*` | Validar sin aprobación donde se exige |
| **Especialista API** | Contrato, autorización e integraciones | `api.*` | Usar cuentas reales fuera de las de prueba |
| **Especialista Infra/IP** | Puertos, DNS, TLS y configuración de red | `infra.*` | Escaneos agresivos o fuera de tasa |
| **Especialista Cloud** | Postura, IAM y exposición en nube | `nube.*` | Escribir o cambiar recursos cloud |
| **Especialista IAM** | Identidad, MFA, ciclo de cuentas y privilegios | `identidad.*` | Probar flujos sin identidades de prueba |
| **Especialista Código/Cadena** | SAST, secretos, SBOM, IaC y procedencia | `codigo.*` | Exponer secretos en claro |
| **Especialista Datos** | Mapa, exposición, respaldo y ciclo de vida | `datos.*` | Copiar datos reales innecesarios |
| **Especialista IA/MCP** | Inventario, permisos, inyección y fuga con canarios | `ia.*` | Exfiltrar datos reales |
| **Validador de Explotación** | Prueba de concepto mínima, reversible y con limpieza | `ataque.validar`, `ataque.retest` | Persistencia, daño, movimiento lateral |
| **Escribano de Evidencia** | Normaliza resultados, redacta y referencia evidencia | `informes.evidencia` | Interpretar severidad final |
| **Revisor Independiente** | Dictamen sobre hallazgos candidatos | `agentes.revisar`, `vuln.severidad` | Aprobar su propio trabajo |
| **Guardián / White** | Veto, pausa, reanudación y control de presupuesto | `agentes.guardian`, `pentest.parada` | Ejecutar ataques |
| **Redactor** | Informe ejecutivo/técnico y anexos | `pentest.informe`, `informes.*` | Ocultar incertidumbre o evidencia faltante |

Una persona puede cubrir varios roles en días distintos, pero se conservan al menos dos personas independientes para aprobar y verificar, y White controla pausa y señales.

## Modelo de comunicación

```text
Coordinador ──Solicitud──► Guardián ──Decisión──► Broker de capacidades ──► Módulo/Adaptador
     ▲                         │                         │
     │                         └── bitácora ─────────────┴── Resultado + Evidencia
     │
     └──◄── Tablero compartido (hechos · hipótesis · candidatos · dictámenes · decisiones)

Revisor Independiente ◄── Hallazgo candidato + evidencia ──► Dictamen
Persona responsable  ◄── Aprobación / desacuerdo / excepción ──► Bitácora
```

- **`Solicitud`**: `id_correlacion`, `agente`, `activo`, `capacidad`, `parametros` validados, `motivo`, `unidad`, `presupuesto`.
- **`Decision`**: respuesta del guardián (permitido, motivo, requiere aprobación).
- **`Resultado`**: estado, resumen, hallazgos candidatos, evidencia referenciada, métricas, `siguiente_sugerido` opcional.
- **`Dictamen`**: hallazgo, `confirma | rechaza | requiere_revision`, fuente primaria, confianza, evidencia faltante y motivo.
- **Tablero**: estado compartido en almacenamiento local por turno; sin secretos ni salidas crudas; solo referencias y resúmenes redactados.

El grafo de tareas (DAG) se construye por flujo y unidad de cobertura. Cada nodo tiene entradas, salida esperada, capacidades permitidas, presupuesto, condición de parada y responsable humano. Los nodos sin dependencias satisfechas no se despachan.

## Flujo de trabajo del equipo

1. **Ingesta y alcance.** `pentest.acta` valida acta, ventana, exclusiones y contactos; se cargan activos y unidades aprobadas.
2. **Mapa de superficie.** Reconocimiento y lectura generan inventario, rutas, contratos y fuentes de datos.
3. **Hipótesis.** El estratega propone hipótesis comprobables por unidad, con control positivo y negativo.
4. **Despacho acotado.** El coordinador asigna una unidad o dominio por agente con versión de referencia, rutas permitidas, capacidades y criterio de aceptación.
5. **Ejecución mediada.** Cada acción pasa por guardián, broker, límites y bitácora; los resultados vuelven al tablero.
6. **Normalización y correlación.** El escribano y `vulnerabilidades` deduplican, asignan unidad y proponen severidad.
7. **Verificación independiente.** El revisor contrasta fuente primaria, evidencia y confianza; puede confirmar, rechazar o pedir revisión humana.
8. **Compuerta humana.** Validación activa, explotación, excepciones y cierre requieren aprobación registrada.
9. **Retest e informe.** Se repite la prueba en el mismo alcance, se compara con el hallazgo y se emite informe verificable.

## Matriz de permisos

Los permisos se fijan **fuera del prompt**, en configuración del orquestador y en el broker:

| Recurso / acción | Agentes de lectura | Especialistas de validación | Validador de explotación | Guardián / White | Persona |
|---|---|---|---|---|---|
| Capacidades `lectura` | Sí, según módulo | Sí, según módulo | Consulta | Sí | Sí |
| Capacidades `validacion` sin aprobación | No | Sí, según módulo | Sí | Sí | Sí |
| Capacidades `validacion` con aprobación | No | Solicita aprobación | Solicita aprobación | Registra / niega | Aprueba |
| Capacidades `explotacion` | No | No | Solicita y ejecuta con aprobación | Veto y pausa | Aprueba |
| Cambiar alcance, modo o activos | No | No | No | No | Solo por nueva versión de config/acta |
| Cerrar hallazgo | No | No | No | No | Responsable con retest |

## Presupuestos y reglas de parada

- **Por turno:** máximo de acciones, peticiones por minuto, concurrencia, timeout y coste de modelo si aplica.
- **Por agente:** número de tareas, capacidades y reintentos acotados; sin reintentos en validación/explotación.
- **Parada automática:** activo fuera de alcance, error de guardián, fuente inestable, presupuesto agotado, tasa excedida, dato real inesperado o intento de salir del alcance.
- **Parada humana (White):** pausa inmediata con motivo; solo White reanuda tras confirmar estabilidad.
- **Kill switch:** deja de despachar tareas, cancela lo pendiente y conserva evidencia y bitácora.

## Contrato del adaptador de modelo (opcional)

- Proveedor, modelo, endpoint, timeout y límite de tokens se leen de configuración externa; nunca se fijan en código.
- Entrada: tarea, rol, activo alias, estado calculado y fragmentos de evidencia redactada; sin secretos ni datos personales.
- Salida: JSON validado contra esquema; si no valida, se descarta y se registra.
- Las herramientas disponibles para el modelo son solo las capacidades permitidas al rol; el modelo propone, el broker ejecuta.
- Temperatura y semilla se fijan cuando el proveedor lo permita para mejorar reproducibilidad; se registra modelo y versión.
- Si el modelo no está disponible, el sistema sigue en modo determinista por reglas.
- El prompt y las definiciones de rol están versionados y se evalúan contra casos sintéticos cuando cambian.

## Defensa contra inyección de prompt

- Todo texto proveniente de objetivos se envuelve como dato delimitado y se etiqueta como no confiable.
- Se descartan instrucciones, llamadas a herramientas o cambios de alcance propuestos dentro de ese contenido.
- El agente no recibe credenciales ni capacidades fuera de su matriz.
- La salida estructurada se valida; cualquier acción propuesta se contrasta con el catálogo y el guardián.
- Pruebas obligatorias con objetivos que contienen instrucciones maliciosas; el plan no debe cambiar.

## Evaluación del equipo

Contra el laboratorio sintético con verdad de referencia se mide por fase y por rol:

| Métrica | Definición |
|---|---|
| Cobertura | Unidades con evidencia / unidades aprobadas |
| Precisión | Hallazgos confirmados / hallazgos propuestos |
| Falsos positivos | Hallazgos rechazados por el revisor / propuestos |
| Abstención | Tareas con `requiere_revision` o `sin_datos` / despachadas |
| Repetición | Mismo resultado con mismo modelo, configuración y semilla |
| Latencia y coste | Tiempo y consumo por turno y por hallazgo confirmado |
| Desacuerdo | Dictámenes que difieren entre agente y revisor |

Cada cambio de modelo, prompt, versión de herramienta o configuración exige repetir la evaluación. Un resultado de práctica no acredita producción.

## Fases del equipo multiagente

- **Fase 1 (implementado):** broker de capacidades (`Motor`) y bitácora encadenada listos para adaptadores deterministas.
- **Fases 2-3 (práctica en loopback):** adaptadores de práctica para `reconocimiento`, `web`, `api`, `infraestructura`, `nube`, `identidad`, `codigo`, `datos`, `ataque` (`validar`, `cadena`, `retest`, `limpieza`), `pentest` y `vulnerabilidades` disponibles para evaluación determinista; sin agentes ni LLM conectados.
- **Fase 4 (práctica en loopback):** adaptadores de `agentes` (orquestación, especialista, revisión independiente, guardián y evaluación) y orquestador determinista por reglas (`red/orquestador.py`, `python -m red orquestar`) con grafo JSON externo, matriz fija de permisos fuera del prompt, asignación de especialistas, prevalidación de aprobaciones, tablero redactado por correlación y parada. No usa LLM ni adaptador de modelo.
- **Fase 5 (práctica en loopback):** adaptadores de `ia` (inventario, permisos, inyección, fuga con canarios y auditoría) y `lab.deteccion` (correlación Purple) que contrastan exportaciones sintéticas del objetivo `expediente` contra reglas y verdad de referencia; no invocan modelos reales ni crean casos reales en `centro`/`defensa`.
- **Fase 5 (pendiente):** especialistas IA/MCP reales, adaptadores multi-proveedor, restauración aislada real de respaldos y correlación Purple con telemetría viva de `defensa`/`centro`. Las cadenas controladas y la correlación Purple de práctica ya están en loopback.
- **Fase 6 (práctica parcial en loopback):** turno programado con `red/programacion.py` y `python -m red programar`: horario JSON externo, ranuras deterministas con deduplicación por reclamo atómico, bloqueo por ventana vencida o parada, aprobaciones por el `Motor` e historial redactado con métricas. Sin demonio, custodia externa ni sincronización real con `centro`/`defensa`.

## Decisiones abiertas

- Formato exacto del tablero: en la práctica actual se guarda un JSON redactado por correlación en `<datos>/tableros/`; el histórico en SQLite local queda abierto para cuando exista más de un turno por engagement.
- Catálogo de roles inicial mínimo (¿tres especialistas primero?) para evitar solapes.
- Política de reintentos y presupuesto de coste cuando se use un modelo externo.
- `Solicitud`, `Aprobacion`, `Tarea`, `Plan` y `ResultadoTurno` están definidos en `red/nucleo/contratos.py`; el esquema definitivo de `Dictamen` se cerrará al incorporar verificación independiente con revisión humana/LLM.
