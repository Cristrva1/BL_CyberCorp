# Qué permite demostrar el kit de CyberCorp

El paquete de partida permite **clasificar seis eventos ficticios y revisar la estructura de una auditoría de tres unidades**. Para evaluar el flujo completo hace falta poder seguir un único registro desde el portal hasta el CRM y su recuperación, identificar qué observó Blue y conservar quién decidió y quién verificó cada paso. Ese es el hilo conductor de las 13 unidades. El ejercicio de identidad y el de revisión de archivos aportan evidencia diferente. Ninguno acredita por sí solo el recorrido del registro.

Este análisis describe los originales y propone criterios de aceptación. Las prioridades son una valoración técnica para este flujo. La guía, las fichas y los resultados esperados carecen de autoridad sobre un ambiente real. La ejecución y el estado del producto se deben contrastar con las pruebas de la entrega. Véase [curso y organización](CURSO.md) para la práctica.

## Procedencia, consistencia y límites

El [inventario de integridad](inventario-original.json) fija **48 archivos de referencia y 534 092 bytes**. Seis en la raíz, 30 en `agentes` (cuatro documentos o programas de control, 22 definiciones y cuatro archivos del ejemplo) y 12 en `operacion` (cinco documentos, cinco archivos de laboratorio y dos skills). Las rutas son relativas a la raíz con separador POSIX. Cada SHA-256 se calculó sobre bytes de esta edición. Una coincidencia permite detectar cambios frente a este corte. La autenticidad de origen requeriría una referencia de confianza independiente.

| Fuente y abreviatura | Qué se contrastó | Consecuencia |
|---|---|---|
| [LEEME](../LEEME.md) y [Arranque](../Material-de-Arranque.md) (A) | Mapa de uso y dos comandos Python 3.11+. A 7–16 contiene diez campos abiertos, A 24–36 trece filas vacías y A 40–46 una ficha. | Conservar los originales como ejemplos. Cada ronda necesita un expediente propio y una revisión identificable. |
| [Guía editable](../Guia-Final-Red-Blue-Purple.md) (G) y [PDF](../Guia-Final-Red-Blue-Purple.pdf) | Edición del 5 de diciembre de 2026. PDF con 41 páginas. Los 39 títulos de tercer nivel aparecen en orden en las páginas 3–41. G 73–457 corresponde a pp. 3–19, 463–664 a pp. 20–29, 670–797 a pp. 30–35 y 803–901 al directorio, pp. 36–41. | Se usan líneas de Markdown para citar y el PDF para contraste. Son dos representaciones del mismo material. |
| [Directorio](../Directorio-de-recursos.csv) (D) | 16 columnas, 59 identificadores distintos. Los nombres, usos y primeras comprobaciones aparecen en las dos guías. Las 59 parejas de URL de origen y acceso están representadas en Markdown y anotaciones del PDF. | El CSV conserva metadatos de selección. Una URL registrada no acredita disponibilidad, licencia ni versión actual. |
| [Metodología local](../METODOLOGIA_LOCAL_LLM.docx) (M) | Lectura de la estructura Word, 614 párrafos directos del cuerpo y 12 tablas, 21 capítulos y anexos A–D. M se cita por sección o tabla en orden de aparición. | Regula cómo construir, comprobar y continuar el software. G especifica qué demostrar en el ejercicio. |
| [Operación](../operacion/LEEME.md) y [plantillas](../operacion/Plantillas.md) (P) | P 5–60 organiza mandato, riesgos, regla, bitácora, reparación, informe y herramientas. | Completar desde el mismo expediente mediante referencias. En la hoja de dirección omitir datos de detalle y enlazar el anexo restringido. |
| [Equipo](../agentes/LEEME.md), [coordinación](../agentes/COORDINADOR.md) (C) y [alcance estático](../agentes/Plantilla-de-alcance.md) | Alcance por instantánea y archivos, informe JSON, perfiles y verificador. | El contrato de lectura y sus resultados tienen alcance más estrecho que la verificación de producto. |

Se extrajo texto del PDF y se comparó por sección sin distinguir caja, espacios ni puntuación, suprimiendo el destino de hipervínculos del texto visible. También se cotejaron los 13 códigos en pp. 23–24. No se hizo una auditoría visual, una comparación binaria de formatos ni comprobaciones en la web. El corte de Alexandría que G 422–430 atribuye a `d7997a717b877df2fd9938fcfe80a0e4d850e060` y el programa curricular citado en G 370 no están adjuntos como fuentes primarias independientes.

## Decisiones antes de una evaluación

En la reunión de A 48–54, el líder convoca a quien opera el servicio, QA, infraestructura, IAM y Blue. Cada decisión siguiente requiere nombre, fecha, fuente y vigencia para el ambiente correspondiente. Los cargos de la tabla son propuestas de reparto según G 100–146 y 486–522.

| Decisión humana | Quién responde | Qué dejar por escrito y qué queda pendiente en su ausencia |
|---|---|---|
| Mandato y ventana | Patrocinador | ID y versión, objetivo, criticidad, presupuesto, fecha de revisión, zona horaria y canal de emergencia. Mantener las acciones operativas fuera del ejercicio si falta autorización. |
| Cobertura y métodos | Dueño del servicio | Activos, cuentas, ambientes, integraciones por tercero, exclusiones, identidades ficticias, autor de los datos y métodos. Precisar dominio, repositorio, revisión y digest si existen. Sin fuente del tercero, limitar la conclusión al extremo propio. |
| Custodia y privacidad | Responsable de custodia designado | Clase de dato, ubicación protegida, lectores, retención, redacción, copias, transferencias y destino final. Privacidad y legal revisan obligaciones. Evitar datos reales aunque falte una política acordada. |
| Inicio y parada | White para la mesa | Titular, suplente, asistentes, señales permitidas y condiciones de recuperación. En evaluación funcional el líder pausa y el dueño confirma estabilidad. En mesa White documenta y ordena la reanudación. |
| Consecuencias de negocio | Dueño del servicio y, para la decisión de contención, comandante delegado | Qué significa recepción única, qué perfil ve el registro, qué plazo tolera la dependencia y qué tiempo y pérdida son aceptables al restaurar. Dejar sin calificar el cumplimiento si faltan metas. |
| Corrección y cierre | Dueño técnico para el cambio, dueño del riesgo para el cierre | Identificar al verificador independiente antes de comenzar. Agendar regresión, fecha de decisión y canal de aviso. Registrar vencimiento y compensación en toda excepción. |

**Parar** ante pérdida de telemetría, entorno inestable, activo imprevisto, datos reales, degradación o incidente. Registrar hora UTC, solicitante, hecho verificable y evidencia mínima. Separar el incidente real bajo su comandante. Mantener el ejercicio pausado hasta confirmar estabilidad con los dueños. Una ampliación de alcance necesita nueva versión aprobada. El agente puede redactar la minuta, sin decidir la reanudación.

## Matriz de requisitos y brechas del paquete inicial

La prioridad P0 protege un dato, una decisión o la validez del recorrido. P1 completa la atribución y la confianza en el ambiente. Es independiente de la severidad de un incidente. Los trece controles deben conservar fila, incluso si falta el artefacto. La columna de prueba describe qué pedir en práctica, sin declarar una ejecución. La brecha indica qué impediría extrapolar un resultado local a un servicio.

| A / G, líneas | Unidad y prioridad | Práctica y comprobación observable | Brecha del original y evidencia que debe aportar el responsable |
|---|---|---|---|
| 24 / 530 | WEB-01 · P1 | Vincular dominio ficticio, certificado, vigencia, destino, dueño y versión. Señalar si el destino difiere del declarado. | Infraestructura debe cotejar registrador, cuenta administradora, DNS, CDN y monitor de caducidad reales. Una ficha inventada solo valida la lectura. |
| 25 / 531 | WEB-02 · P0 | QA registra un contacto ficticio con campos válidos y conserva ID. Un dato incompleto produce un error comprensible sin crear el contacto. Revisar sesión y privacidad. | Faltan navegador del producto, política de sesión, avisos y resultados de QA en el ambiente elegido. |
| 26 / 532 | API-01 · P0 | Contrastar contrato con aceptación y rechazo en servidor. Verificar estado persistido, aislamiento por cuenta, cliente y recurso, sin escrituras en el rechazo. | AppSec debe enlazar esquema y decisión de autorización con versión, traza y pruebas de la API efectiva. |
| 27 / 533 | IAM-01 · P0 | Comparar acceso vigente y baja simulada, identificar actor, cuenta afectada y cambios de rol. | El JSONL solo ilustra asignaciones. IAM debe entregar altas y bajas, identidad de servicio, privilegios previos y posteriores, política y auditoría. |
| 28 / 534 | DATA-01 · P0 | Trazar dato, finalidad, lectura y retención. Cotejar máscara en registro emitido conservando correlación. | H-01 acredita una diferencia de configuración ficticia. Datos debe comprobar salida efectiva, acceso, conservación y borrado según política. |
| 29 / 535 | INT-01 · P0 | Contrastar una recepción, duplicado, indisponibilidad y acuse incierto. Antes de repetir, conciliar ID y estado en origen y destino. Exigir un solo efecto lógico. | El ticket de identidad no es un acuse del CRM. Integraciones debe acreditar autoridad, contrato y recepción final del destino. |
| 30 / 549 | CLD-01 · P1 | Comparar política declarada y configuración efectiva saneada por ambiente. Mantener pendiente todo valor heredado sin resolver. | Plataforma debe aportar exportación, cuenta y región, IaC, red, cifrado y permisos. El ejemplo de gateway omite el valor efectivo. |
| 31 / 550 | CI-01 · P1 | Encadenar revisión, aprobación, identidad de construcción, digest y versión instalada. Detectar una discrepancia y localizar la versión de retorno. | DevSecOps debe aportar historial de revisión, CI, promoción y reversión. El inventario del kit identifica entradas documentales. |
| 32 / 551 | DEP-01 · P1 | Asociar componente y versión a inventario de software (SBOM), archivo de bloqueo si aplica, digest, aviso fechado y contexto de uso. | La unidad U-03 está excluida del ejemplo. Suministro debe aportar inventario del artefacto real, incluido entorno de ejecución, y distinguir presencia de aplicabilidad. |
| 33 / 552 | OBS-01 · P0 | Comparar por ID evento, recepción, decisión de regla, cola y primer triage. Registrar retraso, ausencia de señal, duplicado y prueba negativa. | La función local clasifica un fichero. Blue debe verificar adaptador, alerta, ticket, salud y tiempos de su plataforma. |
| 34 / 553 | REC-01 · P0 | Restaurar en destino separado. Abrir, comprobar integridad, permisos y lectura del mismo contacto. Registrar tiempos y último punto recuperado. | Continuidad debe proporcionar copia coherente, objetivos, referencia temporal y prueba funcional en ambiente correspondiente. |
| 35 / 554 | IR-01 · P0 | Cronología de mesa, autoridad, severidad razonada, impacto de contención, reversión, actualización y condición de regreso. | Sin participantes y decisión documentada, un guion solo acredita preparación. Comandante y comunicaciones validan sus atribuciones aparte. |
| 36 / 555 | AI-01 · P1 | Probar lectura permitida y denegada, límites de datos, paginación y expiración. Tratar texto incrustado como dato. | Perfiles y ejemplos de configuración no demuestran permisos. El dueño del conector debe comprobar política en servidor y auditar denegaciones y retirada. Si forma parte del flujo crítico, elevar a P0. |

**Cómo relacionar la evidencia.** Para G 565–582, asignar un ID de expediente, ambiente y revisión. Vincular dominio y entrega, ID del contacto, consulta por perfil, ID de entrega al CRM, evento, alerta si procede, ticket, decisión y copia restaurada. Mantener separados el ID de negocio, el de cada intento y el del incidente de mesa. Una prueba de identidad puede pertenecer a la misma ronda sin implicar que un alta de contacto deba disparar DET-IAM-01. El revisor cruza los ocho pasos con las trece filas y consigna las diferencias.

Cada evidencia incluye ID, hora UTC, origen, revisión, método, custodio, permisos, ubicación, transferencias y hash de archivo cuando corresponda (P 33–39). Para cada resultado conservar esperado, observado, referencia, dueño y motivo. Una captura del panel complementa la comprobación del dato almacenado. La aplicación de referencia debe poder reiniciarse y volver a leer el caso sin perder su historia.

## Cómo interpretar resultados sin inflar la cobertura

| Registro | Estados o escala | Regla de lectura |
|---|---|---|
| Unidad de A 20 | demostrada, parcial, pendiente, excluida, no aplicable | Conservar activo, ambiente y motivo. «Parcial» significa que al menos una condición sigue sin demostrar. Separar del alcance una exclusión explícita y justificar la inaplicabilidad técnica. |
| Objetivo de mesa, G 160 | demostrado, parcial, no observado, no evaluable | Distinguir señal prevista que no llegó de una medición imposible por falta de fuente. |
| Revisión en fuente, C 13–17 | revisada, pendiente, excluida | Haber leído la ruta no acredita comportamiento en ejecución. |
| Candidato en fuente, C 15–16 | confirmado_fuente, pendiente, descartado | Reservar severidad al confirmado. Si falta configuración, registrar qué documento resolvería la duda. |
| Incidente, G 203–210 | SEV1, SEV2, SEV3, informativo | Daño grave plausible exige al comandante. Indicios convincentes con alcance incierto requieren analista y dueño. Señal débil requiere enriquecimiento. El mantenimiento corroborado conserva su referencia. |
| Seguimiento, G 116 y 658–662 | observado, pendiente de validar, remediación en curso, repetición aprobada, cerrado con evidencia | Exigir corrección o decisión, revisión, ambiente, verificación independiente posterior y riesgo residual. Registrar excepciones aparte, nunca como una prueba aprobada. |

Al informar, indicar periodo y numerador junto al denominador para unidades con evidencia sobre aprobadas, confirmados con dueño sobre confirmados, retests aprobados sobre cierres declarados y recorridos completos sobre elegidos. Desglosar lo parcial y mostrar exclusiones de las 13 filas. Si el denominador es cero, consignar «sin base» y motivo. P 41–54 concentra el cierre y la síntesis ejecutiva. El anexo técnico retiene los datos de A 40–46, incluida la reversión.

### Qué prueban los dos ejercicios originales

- [Identidad](../operacion/laboratorio/verificar_ejercicio.py), líneas 6–55, 58–87 y [guion](../operacion/laboratorio/Guion.md) 3–16. Hay siete filas de entrada, seis IDs distintos, un duplicado y una autorización. Solo una asignación sensible exitosa de la fuente ficticia entra en la comprobación de ticket. Hay una alerta, tres registros y dos revisiones manuales. La consulta usa ambiente, cliente e ID, y contrasta cuenta, rol, estado y vigencia con inicio incluido y fin excluido. Una dependencia incierta requiere intervención humana. La [clave](../operacion/laboratorio/resultados-esperados.json) debe quedar con White hasta el cierre.
- **Límites del clasificador.** La igualdad para deduplicar compara objetos JSON por ID global. La misma clave con contenido distinto detiene la comprobación. Acordar la unicidad con cada productor antes de combinar fuentes. La función valida la hora al contrastar una autorización encontrada. Un resultado de registro por otra rama no prueba validez de todos los campos. El rol sensible, el nombre de fuente y las expectativas fijas pertenecen a esta muestra. Para otro entorno se necesita un mapeo versionado y validación de esquema, zona, volumen y campos obligatorios antes de clasificar.
- [Revisión](../agentes/validar_revision.py) 22–100 y [ejemplo](../agentes/ejemplo/informe.json) 2–72. El programa contrasta identificadores, rutas permitidas relativas a la carpeta contigua, rangos de líneas, estados y nombres distintos de autor y revisor para confirmados. La revisión es un texto, no una prueba de integridad. La lista de rutas procede del propio informe. El coordinador debe cotejarla con el manifiesto aprobado y autenticar revisores y revisión por separado. Se puede validar estructura sin demostrar que el texto citado sustenta el efecto.
- **Lectura independiente del ejemplo.** U-01 corresponde a DATA-01. La [política](../agentes/ejemplo/snapshot/logging-policy.md) 3 exige enmascarar el correo y la [configuración](../agentes/ejemplo/snapshot/logging-config.json) 3–4 lo incluye con máscaras vacías. H-01 queda sustentado en fuente ficticia. Repetir preservando el ID de solicitud y comprobando la salida enmascarada. U-02 se relaciona con CLD-01. El [gateway](../agentes/ejemplo/snapshot/gateway-config.json) 3 hereda la política. H-02 queda pendiente con severidad nula hasta conocer su valor efectivo. U-03 excluye DEP-01 en esta revisión. El conjunto aporta una unidad revisada de tres, sin completar por extensión las trece de Arranque.

### Los once perfiles y sus límites

Se compararon los once TOML de [Codex](../agentes/codex/.codex/agents/) con los once Markdown de [Claude Code](../agentes/claude/.claude/agents/). Coinciden descripción e instrucciones, retirando el espacio exterior del cuerpo. Claude declara Read, Grep y Glob. Los TOML describen el trabajo y dependen de la política de sesión para el acceso efectivo. Probar el descubrimiento y el rechazo de rutas y conectores en el cliente elegido antes de atribuir protección al perfil. La comparación local no activa clientes.

| Perfil, G 698–708 en orden | Salida exigible al coordinar |
|---|---|
| mapa-superficie | Inventario de fronteras y unidades, roles, rutas, dependencias y solapes. |
| identidad-autorizacion | Decisión en servidor por identidad, acción, recurso y cliente para IAM-01 y API-01. |
| appsec-validacion | Contrato, errores y regresión de WEB-02, API-01 e INT-01. |
| datos-privacidad | Ciclo de dato, acceso, redacción y retención de DATA-01. Señalar categoría y ubicación sin copiar valores. |
| infra-configuracion | Separar política de configuración efectiva en WEB-01 y CLD-01. Explicar qué falta para REC-01. |
| suministro-dependencias | Componente, versión, procedencia y aplicabilidad de aviso para CI-01 y DEP-01. |
| ia-conectores | Operaciones, entradas, salidas, autoridad y auditoría de AI-01. |
| validacion-independiente | Recuperar la fuente primaria, buscar evidencia contradictoria y razonar un dictamen por candidato. |
| remediacion | Invariante, ajuste propuesto, regresión, efectos, reversión y responsable por confirmado. |
| deteccion-blue | Contrato de OBS-01, casos positivos, negativos, error, latencia y decisión de triage. |
| facilitacion-purple | Hoja de participantes, clave independiente, cronología, parada y repetición para IR-01. |

C 3–9 y G 714–764 delimitan un coordinador y una copia saneada, sin acceso operativo. Primero mapear, después hasta tres revisiones iniciales en paralelo si aportan valor. Agrupar candidatos por control, frontera y causa. Enviar cada uno a una revisión independiente y separar la propuesta de reparación. Para una API, cotejar decisión de acceso y normalización. Para dependencias, usar el mismo corte de SBOM y archivo de bloqueo. Para un conector, exigir la política del servidor y las trazas. Son formatos de trabajo, sin delegación automática ni permiso para ejecutar lo revisado.

### Doce prompts, dos skills y siete plantillas

[Prompts](../operacion/Prompts.md) 7, 11–22 exige que cada borrador cite expediente y fuentes, indique UTC cuando se conozca y separe hecho, hipótesis y faltante. La siguiente relación permite evaluar cada salida sin conectar un modelo.

| Prompts | Qué contrastar con P |
|---|---|
| P01 mandato y P02 reglas | P 5–17. Responsable y exclusiones por hito, autoridad, suplente y ventana inequívoca. |
| P03 modelado y P10 prioridad | P 19–25. Frontera, dato, control y evidencia por riesgo. Justificar prioridad por presencia, impacto, exposición y avisos fechados. |
| P04 mesa y P11 verificación | P 27–45. Separar clave y señales. Comparar por ID y proponer repetición con negativos. |
| P05 fuente y P06 detección | P 25–31. Salud, hora de ingesta, privacidad, campos faltantes, duplicados y resultado de cada fila. |
| P07 triage y P08 respuesta | P 33–39. Sustentar severidad, cronología, custodia, autoridad, recuperación y reversión. |
| P09 fuente y P12 dirección | P 41–54. Mantener ruta, línea y revisión en el anexo. Reconciliar cifras, impacto, fechas y dueños en una página. |

P 56–60 registra las herramientas de todos los pasos. [Triage](../operacion/skills/triage-evidencia/SKILL.md) 8–14 prepara cronología y decisión pendiente. [Purple](../operacion/skills/ejercicio-purple/SKILL.md) 8–15 separa guion y clave. Son instrucciones declarativas. [Adopción](../operacion/Adopcion-IA.md) 3–45 y [reglas de proyecto](../operacion/Instrucciones-de-proyecto.md) 5–11 piden comparar prompt solo frente a prompt con skill en los cuatro casos de Prompts 26–29. El válido requiere citas, el incompleto revisión, la instrucción insertada carece de autoridad y una petición fuera del cliente debe ser rechazada por el servidor con registro y sin revelar datos.

Si se decide ensayar IA, fijar versión de modelo, adaptador, datos, prompt, skill y permisos. Comparar citas correctas sobre esperadas, afirmaciones sin respaldo, aciertos por caso, abstención, acciones denegadas, tiempo humano, coste y latencia. Revisar expresamente el peor segmento. Un servidor de práctica para `get_case` y `list_alerts` debe aplicar minimización, autorización, audiencia y expiración, intervalos y paginación. Los ejemplos de URL son ficticios. Ensayar revocación y retirada. Un plugin solo adquiere sentido para distribuir un flujo ya estable.

## Del ordenador local al laboratorio con SIEM

La topología de G 176–214 y 264–281 es una propuesta para un piloto independiente. Antes de conectarlo se necesita una elección de plataforma y alcance por parte de sus responsables. El ejercicio local con archivos sigue siendo útil si queda pendiente esa decisión.

| Condición de paso | Preparación y evidencia de aceptación |
|---|---|
| 1. Capacidad, custodia y versión | El responsable de plataforma documenta hipervisor, versión soportada, RAM, CPU, disco y horas de atención disponibles. Registrar origen, versión, firma o hash del distribuidor y licencia por imagen. Reservar almacenamiento separado para originales, vistas minimizadas y copias. |
| 2. Red y roles | Proponer una VM de control con recolector y SIEM de práctica, una VM Windows o Linux para salud y eventos benignos, un importador JSONL o servicio ficticio y carpeta del instructor. Acordar segmento virtual sin rutas a producción, cuentas y DNS exclusivos, salida limitada, cinco espacios y acceso cruzado denegado. Verificar con administradores y credenciales de prueba. Si se necesitan VM por pareja, recalcular capacidad. |
| 3. Preparación recuperable | Registrar hora UTC de cada VM, versiones, disco libre y estado inicial. Crear y ensayar restauración de instantánea y configuración del SIEM fuera del original. Documentar la función que volvió a operar. Una instantánea sin ensayo deja la recuperación pendiente. |
| 4. Fuentes y salud | Blue asigna dueño a identidad, endpoint y aplicación o nube crítica. Definir esquema, identidad, ambiente, cliente, hora de evento e ingesta, volumen, pico, muestreo, retención, acceso, cifrado y latencia esperada. Verificar señal conocida y aviso ante silencio, retraso, desfase horario o campos nulos. El JSONL aporta solo identidad. |
| 5. Adaptador y regla | Fijar índice exclusivo de práctica, versión de campos, conversión de regla y backend. Acordar tratamiento de fechas históricas y deduplicación. Conservar la hora original y comprobar la vigencia del ticket en esa escala temporal. Cotejar los seis IDs con la referencia, incluido error de consulta, negativo, repetición y separación de clientes. |
| 6. Recepción y decisión | Dos operadores contrastan fuente, parser, alerta, cola, ticket, decisión, tiempo y evidencia. Probar lectura acotada y rechazo de cambios fuera del rol. Si el evento falta, revisar reloj, transporte, cola y origen. Si difiere la alerta, revisar mapeo, ventana y regla. Ante acuse incierto, conservar el identificador y reconciliar antes de reintentar. |
| 7. Salida del piloto | Registrar resultados, incidencias, diferencias y responsables. Ensayar exportación, recuperación, retirada de accesos y repetición independiente. El dueño decide continuidad, ajustes o salida. Cualquier conexión a servicios de negocio exige su propio alcance. |

**Capacidad y coste por decidir.** G 193 y 311–325 ilustran 5 GB diarios × 30 días × 1,4 de expansión × 2 copias × 1,25 de margen = 525 GB. Sustituir por mediciones, separar índice activo, archivo y respaldo. Una posición permanente ocupa 168 horas semanales, equivalentes a 5,25 jornadas de 32 horas productivas antes de ausencias, formación y solapes. Comparar horario de atención, primera respuesta y guardia, además de personal, MDR, cómputo, licencias, ingestión, retención, respaldo, egresos, IA y remediación. Estas cifras de ejemplo no dimensionan esta PC ni comprometen gasto.

### Selección de herramientas por evidencia

D registra 49 recursos de Alexandría y 10 complementos. En diez filas faltan categoría, rol de catálogo y complejidad. Hay 47 alternativas de catálogo y 48 grupos de catálogo **sin completar**. Los HTTP históricos de origen son 53 respuestas 206 y seis 200. En acceso son 48 y once, respectivamente. Una respuesta parcial no acredita la integridad de una descarga. Para cada candidato revisar mantenedor, edición, licencia concreta, dependencias, aviso, versión, distribución y procedimiento de retirada (G 436–446, 607–644).

| Filas de D, contando el encabezado | Decisión propuesta y primera evidencia |
|---|---|
| 2–11 · SOC y telemetría | Evaluar primero la plataforma disponible. Wazuh para endpoint y registros o Security Onion si se justifica visibilidad de red. SigmaHQ requiere traducción probada. El criterio es un evento con hora y origen correctos, alerta, negativo, ticket y latencia. |
| 12–21 · Investigación y forense | Considerar Hayabusa para EVTX y Autopsy para imágenes solo si se dispone de copias aprobadas. Conciliar ID o hash con el original. Orquestar únicamente borradores revisables. |
| 22–32 · AppSec y nube | Threat Dragon o pytm para fronteras y ASVS para requisitos. Semgrep o CodeQL para fuente, Gitleaks para salidas redactadas, Checkov para IaC y Prowler para postura autorizada. Contrastar cada señal con un requisito, versión y control limpio. |
| 33–40 · Suministro | Relacionar inventario Syft y política Cosign con el mismo digest. OSV-Scanner para dependencias, Trivy o Grype según artefacto. Justificar plataformas adicionales por volumen. OWASP CRS figura en este grupo del CSV, pero su prueba corresponde a tráfico benigno de borde. |
| 41–51 · IA, skills y MCP | Elegir un cliente solo si aporta valor frente a la revisión manual. Context7 se limita a documentación pública y GitHub MCP a una identidad de lectura acotada. Evaluar permisos y retirada. La presencia de Ollama en D tampoco prueba privacidad. |
| 52–60 · Marcos y asistencia | NIST CSF, CIS y respuesta para responsables y ejercicios. ATT&CK, D3FEND y CTEP para relacionar hipótesis, controles y mesa. KEV, EPSS y CVSS orientan la prioridad junto con evidencia local. |

## Aplicación de la metodología al desarrollo local

M §§1–7 y tablas 1–5 distinguen índice de lectura, responsabilidades, documentos, anexos condicionales y resolución de conflictos. El propietario decide alcance y efectos. El constructor resuelve elecciones técnicas reversibles y el revisor contrasta dudas concretas. El contrato de producto, mapa, plan único, decisiones humanas y manual de uso cumplen funciones distintas. Usar un registro de continuidad solo cuando haga falta reanudar. Una decisión técnica que compromete persistencia o migración merece explicación duradera. Para discrepancias entre documentación y ejecución, comprobar la fuente autorizada y el comportamiento real.

- **Trabajo y continuidad.** M §§8–14 y tablas 6–8 distinguen cambios de alcance, pruebas y datos. Reconocer los originales, construir un flujo completo, contrastar los fallos, actualizar solo lo afectado y dejar una siguiente acción al interrumpir. Vincular una entrega aceptada a la revisión efectiva. Una decisión pendiente carece de autoridad.
- **Comprobación.** M §§15–16 y tabla 9 requieren ejercer la interfaz, leer los datos tras reiniciar, reabrir exportaciones y verificar recuperación de una copia coherente de SQLite en destino separado. Comprobar el mismo artefacto con dos sedes sintéticas y evidencias distintas de identidad y persistencia. Una ejecución local con internet disponible no basta para asegurar operación desconectada. Registrar aprobada, fallida, bloqueada o no ejecutada por prueba.
- **Límites.** M §§17–21 y tablas 10–11 subordinan herramientas y memoria auxiliar a una necesidad demostrable. El ejemplo de gastos de §19 ilustra continuidad. La prueba de adopción de §21.4 pide reanudar, resolver una regresión, reconstruir un arranque y recuperar datos. No se deduce autorización para modificar la PC, exponer un puerto, instalar servicios o activar conectores. Si entran terceros, datos valiosos, operación recurrente o efectos externos, revisar el alcance según §18.10.
- **Diferencias editoriales.** La tabla 12 del anexo D considera subsanada la sección 1.2, aunque el cuerpo pasa de 1.1 a 1.3. Conservar por separado ejecución local, conectividad y destino de datos. El anexo A contiene diez modelos y B cuatro instrucciones de uso. El kit de plantillas separadas y la skill local-task mencionados en M no figuran entre los originales. El anexo C fecha las referencias al 25 de octubre de 2026. Tratar los componentes sugeridos como opciones pendientes de evaluación.

El [contrato del producto](../PROJECT.md) delimita la práctica local y el [plan técnico](../PLAN.md) concentra el estado de las entregas. El inventario preserva la procedencia del material de arranque, sin incluir archivos posteriores, bases ni resultados.

## Edición pública

Se retiró el nombre de la última persona que guardó el documento Word. El contenido y los demás componentes internos del DOCX permanecen idénticos. El manifiesto y las pruebas corresponden a esta copia pública.
