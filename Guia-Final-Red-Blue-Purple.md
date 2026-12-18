# Guía final de Red Team, Blue Team y evaluación autorizada
Webs, APIs, nube, datos y operación · Edición consolidada · 5 de diciembre de 2026

Esta guía reúne el programa para poner en marcha Red, Blue y Purple Team, el plan para evaluar tus propios servicios de extremo a extremo y los perfiles multiagente para apoyar una revisión defensiva.

| Si tu objetivo es… | Ve a… | Encontrarás… |
| --- | --- | --- |
| Crear los equipos y preparar la capacitación | Parte I | Mandato, roles, monitoreo, incidentes, plan de 90 días y curso de 12 horas |
| Evaluar un sitio, una API o un sistema completo | Parte II | Alcance, 13 unidades de cobertura, responsables, evidencia y criterios de cierre |
| Usar Codex o Claude Code en la revisión | Parte III | Reparto de tareas, 11 perfiles, verificación independiente y ejercicios de mesa |
| Elegir y descargar herramientas | Directorio | 59 recursos, fuente oficial y una primera comprobación por recurso |

**Cómo empezar.** Selecciona un flujo crítico, su dueño y un entorno de práctica. Usa el acta y la hoja de cobertura del kit para acordar el alcance. El equipo humano dirige la evaluación, la comprobación funcional y las decisiones. Los agentes apoyan el análisis de código y configuraciones propias, la revisión de evidencia y la preparación de correcciones.

El kit incluye la versión editable, el directorio en CSV, 12 prompts, 2 skills, las definiciones de los 11 perfiles por cliente, plantillas y dos ejercicios locales con datos ficticios.
## Índice

**Red Team, Blue Team y Purple Team**

- [Cómo crear un Red Team y un Blue Team](#parte-i)
- [Mandato y reglas de compromiso](#parte-i-01)
- [Organigrama y atribuciones](#parte-i-02)
- [Red Team | Evaluación independiente](#parte-i-03)
- [Blue Team | Arquitectura y telemetría](#parte-i-04)
- [Blue Team | Detección y operación SOC](#parte-i-05)
- [Respuesta, custodia y recuperación](#parte-i-06)
- [Priorización y controles preventivos](#parte-i-07)
- [Laboratorio y verificación de extremo a extremo](#parte-i-08)
- [Primer ejercicio Purple | Cambio de privilegios](#parte-i-09)
- [Personal, turnos, compras y presupuesto](#parte-i-10)
- [Plan de implantación de 90 días y métricas](#parte-i-11)
- [Adaptación del curso de 12 horas](#parte-i-12)
- [IA, prompts y técnicas de Alexandría](#parte-i-13)
- [Skills, plugins y MCP | Diseño y aceptación](#parte-i-14)
- [Cómo se analizó Alexandría](#parte-i-15)
- [Directorio y verificación de adopción](#parte-i-16)

**Evaluación autorizada de extremo a extremo**

- [Equipo para una evaluación de seguridad de extremo a extremo](#parte-ii)
- [Equipo humano y capacidad](#parte-ii-01)
- [Alcance, RACI y límites operativos](#parte-ii-02)
- [Cobertura | De la web a los datos](#parte-ii-03)
- [Cobertura | De la entrega a la recuperación](#parte-ii-04)
- [Un recorrido completo de referencia](#parte-ii-05)
- [Qué tareas apoyan los agentes](#parte-ii-06)
- [Herramientas de Alexandría | Núcleo](#parte-ii-07)
- [Herramientas de extensión, skills y MCP](#parte-ii-08)
- [Calendario, severidad y criterios de cierre](#parte-ii-09)

**Equipo multiagente de auditoría defensiva**

- [Equipo multiagente de auditoría defensiva](#parte-iii)
- [Roles del equipo](#parte-iii-01)
- [Alcance, permisos y datos](#parte-iii-02)
- [Despacho, cobertura y verificación](#parte-iii-03)
- [Cómo operar una revisión real](#parte-iii-04)
- [Red/Purple | Equipo de facilitación de mesa](#parte-iii-05)

**Directorio de descargas**

- [SOC y telemetría](#directorio-a)
- [Investigación y forense](#directorio-b)
- [AppSec y nube](#directorio-c)
- [Cadena de suministro](#directorio-d)
- [IA, skills y MCP](#directorio-e)
- [Marcos y asistencia](#directorio-f)

## Parte I · Red Team, Blue Team y Purple Team

<a id="parte-i"></a>

### Cómo crear un Red Team y un Blue Team

Guía de implantación empresarial · Binarias Labs  
Edición del 5 de diciembre de 2026

#### Qué debe poder demostrar la organización

Al día 90, un equipo debería poder mostrar un riesgo de negocio convertido en un ejercicio autorizado, la evidencia que recibió el equipo defensor, las decisiones de respuesta, una corrección asignada y el resultado de repetir la prueba. Si una alerta nunca llega o una restauración no funciona, esa brecha debe aparecer en el informe con responsable y fecha.

**Punto de partida recomendado.** Un Blue Team con tres fuentes prioritarias, un Red Team inicial de evaluación independiente y un coordinador Purple para el primer ejercicio de mesa y la repetición con señales sintéticas. Aprovecha el SIEM y el sistema de tickets existentes si ya cumplen el contrato de datos, acceso y auditoría.

| Si hoy tienes… | Próximo paso | Resultado que debes observar |
| --- | --- | --- |
| Solo TI y desarrollo | Nombra patrocinador, responsable Blue y facilitador Red. Empieza por identidad, endpoint y un servicio crítico. | Alcance firmado, tres fuentes con dueño y una decisión ensayada. |
| SOC o proveedor MDR | Añade evaluación independiente, custodia de evidencia y retest. | El proveedor aporta alertas exportables y el Blue Team acredita quién actuó. |
| Equipo maduro | Prioriza servicios y dependencias críticas. Formaliza guardia, detección como código y ejercicios recurrentes. | Menos brechas sin dueño y cobertura demostrable por servicio. |

#### Cómo usar este documento

- **Dirección y líderes:** mandato, RACI, personal, presupuesto y hoja de ruta.
- **Red, Blue y Purple:** diseño de ejercicios, telemetría, detección, respuesta y criterios del laboratorio.
- **Instructores y analistas:** programa de 12 horas, prompts, plantillas, archivos sintéticos y directorio de descargas.

El curso adjunto orienta la capacitación. La estructura operativa, el stack, los ejercicios sintéticos y las metas propuestas son decisiones de esta guía. Los valores de horas, retención, tamaño y SLA son puntos de partida que el patrocinador debe ajustar a criticidad y capacidad.

<a id="parte-i-01"></a>

### Mandato y reglas de compromiso

**Mandato.** El patrocinador define qué servicios, decisiones y controles deben mejorar. Por cada servicio registra propietario, datos, terceros, dependencias, tolerancia a caída, requisito regulatorio aplicable y consecuencias de un incidente. Define RTO como tiempo objetivo de recuperación y RPO como pérdida máxima esperada expresada en tiempo.

**Ficha de alcance.** Registra ID, responsable y suplente, ambientes, activos autorizados con identificador inequívoco, fuentes de evidencia permitidas, exclusiones, ventana y zona horaria, participantes, límites operativos, canal de emergencia, tratamiento de datos, conservación y aprobación. El propietario de cada servicio confirma dependencias y exclusiones. Un cambio de alcance requiere registrar y aprobar la nueva versión antes de usarla.

| Punto de control | Responsable | Evidencia mínima |
| --- | --- | --- |
| Autorizar riesgo y recursos | Patrocinador y dueño del servicio | Alcance versionado y aprobación con vigencia |
| Confirmar impacto en datos y terceros | Privacidad, legal y dueño | Clasificación, contratos aplicables y revisión registrada |
| Controlar el ejercicio | White Team o coordinador designado | Registro de inicio, pausa, reanudación y cierre |
| Proteger continuidad | Operaciones y dueño de servicio | Contactos, activos excluidos y restauración verificada |
| Cerrar hallazgos | Dueño de remediación y verificador | Cambio, versión, prueba de regresión y decisión |

**Regla de parada.** Pausa ante un activo fuera de alcance, datos reales inesperados, fallos del entorno, pérdida de telemetría, deterioro de un servicio o un incidente real. White registra hora UTC, quién solicitó la pausa y evidencia. Si procede, el comandante abre un incidente separado. Solo White reanuda tras confirmar con los propietarios que el entorno y las fuentes vuelven a estar estables.

**Informe de hallazgo.** Vincula objetivo, activo o frontera, expectativa, observación, evidencia mínima, efecto de negocio, incertidumbre, causa, recomendación, propietario y fecha. Usa estados `observado`, `pendiente de validar`, `remediación en curso`, `repetición aprobada` y `cerrado con evidencia`. La aceptación temporal de riesgo exige fecha de revisión y decisión documentada.

Marcos de referencia para gobierno, salvaguardas y respuesta. [NIST CSF 2.0](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf) · [CIS Controls v8.1](https://www.cisecurity.org/controls/v8-1) · [NIST SP 800-61 Rev. 3](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-61r3.pdf).

<a id="parte-i-02"></a>

### Organigrama y atribuciones

| Función | Decide | Entrega |
| --- | --- | --- |
| Patrocinador / CISO | Mandato, presupuesto, riesgo residual | Prioridades trimestrales y aprobación |
| Red Team | Hipótesis, diseño de evaluación y evidencia independiente | Guion, observaciones y reporte |
| Blue Team / SOC | Triage y detección dentro de su mandato | Reglas, tickets y evidencias |
| Comandante de incidentes / CSIRT | Severidad operativa, escalamiento y coordinación | Bitácora, decisiones y seguimiento |
| Purple Team | Qué control probar y cómo medirlo | Matriz riesgo–señal–control–evidencia |
| White Team | Inicio, parada y administración de información del ejercicio | Cronología y registro de control |
| Dueños de TI, nube, IAM y apps | Remediación y cambios del servicio | Implementación, rollback y recuperación |
| Legal, privacidad y comunicaciones | Revisión de obligaciones y mensajes de incidente | Decisiones registradas y comunicaciones aprobadas |

**RACI.** R hace el trabajo, A responde por el resultado, C aporta criterio e I recibe información. Cada fila tiene una sola A.

| Decisión o entrega | A | R | C / I |
| --- | --- | --- | --- |
| Alcance y ventana | Patrocinador | White | C dueños y Red. I Blue según modalidad |
| Ejercicio y cadena de evidencias | White | Red y observador | C Purple y privacidad |
| Detección y triage | Líder Blue | Analista de turno | C dueño de telemetría |
| Contención de alto impacto | Comandante según delegación | Operaciones / IAM | C dueño, privacidad y legal |
| Repetición y cierre | Dueño de riesgo | Verificador independiente | C Red, Blue y Purple |
| Comunicación de incidente | Responsable designado | Comunicaciones | C comandante, privacidad y legal |

**Separación mínima.** En una empresa pequeña una persona puede cubrir varios roles en días distintos. Conserva dos personas independientes para aprobar y verificar el mismo cambio, y asigna a White el registro de señales y la orden de parada. En un servicio tercerizado, especifica horario, tiempo de contacto, exportación de evidencia, tratamiento de datos y quién puede decidir una contención. Define el sustituto del comandante y la forma de contactarlo fuera de horario.

<a id="parte-i-03"></a>

### Red Team | Evaluación independiente

La primera capacidad Red consiste en formular hipótesis sobre controles y medir qué ocurre cuando el personal recibe indicios de un incidente ficticio. Una revisión de vulnerabilidades identifica exposiciones concretas. Un ejercicio Red evalúa si varios controles y decisiones sostienen un objetivo de negocio. Mantén trazabilidad del objetivo hasta la remediación.

#### Ciclo de trabajo

1. **Elegir un riesgo.** Ejemplo de curso: un cambio de rol administrativo sin ticket válido pone en riesgo el acceso a un portal de clientes.
2. **Plantear una hipótesis comprobable.** Si se recibe un cambio exitoso de rol sensible sin ticket, Blue debe identificar actor y cuenta afectada, correlacionar evidencia, determinar alcance y escalar.
3. **Diseñar el caso.** Define avisos ficticios, fuentes de evidencia, controles positivos y negativos, tiempos, objetivos y condiciones de cierre. Usa el mínimo de simulación necesario.
4. **Revisar con White.** El facilitador conserva la secuencia, asienta observaciones y entrega indicios ficticios en los tiempos acordados.
5. **Medir.** Clasifica cada objetivo como demostrado, parcial, no observado o no evaluable. Un fallo de preparación o fuente ausente se documenta por separado.
6. **Convertir resultados en mejoras.** Red describe la expectativa y evidencia. Blue y el dueño priorizan regla, proceso o control. Purple coordina la repetición.

| Modalidad | Sirve para evaluar | Evidencia esperada |
| --- | --- | --- |
| Ejercicio de mesa | Decisiones, responsabilidades, comunicaciones | Cronología, autoridad, decisiones y tiempos |
| Validación de indicadores sintéticos | Normalización, detecciones, tickets y triage | Evento, alerta, incidente de práctica, control negativo |
| Revisión de diseño y código propio | Fronteras, requisitos, decisiones de acceso, evidencia en fuente | Ruta y línea, hipótesis, criterio de corrección |
| Revisión independiente de madurez | Preparación, cobertura y trazabilidad | Matriz de controles, brechas y prueba de cierre |

**Entregable ejecutivo.** Una página de objetivo, riesgo demostrado, principales brechas, decisión requerida y fechas. El anexo técnico conserva referencias de evidencia, condiciones, telemetría no disponible, controles que sí funcionaron y criterios de repetición. Prioriza el resultado del control y el impacto sobre el servicio.

Guion y materiales de referencia para facilitación. [CISA Tabletop Exercise Packages, ficha de HHS ASPR TRACIE](https://asprtracie.hhs.gov/technical-resources/resource/11044/cisa-tabletop-exercises-packages-cteps).

<a id="parte-i-04"></a>

### Blue Team | Arquitectura y telemetría

**Flujo operativo.** Fuentes de identidad, endpoints, nube, aplicaciones y red → recolección → normalización e indexación → reglas y contexto → cola SOC → expediente y decisión → corrección y recuperación. Mantén registro de quién consulta, cambia una regla o cierra un caso.

| Prioridad | Fuente | Campos y controles de recepción |
| --- | --- | --- |
| P0 | IdP e IAM | Hora UTC, actor y objetivo, privilegio antes/después, resultado, tenant, correlación y cambios administrativos |
| P0 | Endpoint crítico | Host, zona o etiqueta, hora, salud de agente, tipo de evento, usuario y severidad del proveedor |
| P0 | Auditoría app o nube crítica | Servicio, entorno, tenant, actor, acción, objeto, decisión, correlación y versión del esquema |
| P1 | Respaldo y restauración | Trabajo, servicio, copia, errores, fecha, edad, validación y RTO/RPO observado |
| P1 | Red y DNS | Sensor y zona, identidad cuando se pueda correlacionar, sesión, volumen y protocolo |
| P2 | Contenedores y CI | Imagen/digest, workload, cuenta de servicio, pipeline, acción, resultado y commit |

**Contrato de fuente.** Dueño, origen, campos, muestreo, volumen base/pico, latencia permitida, hora del evento e ingestión, retención, acceso, separación por entorno/cliente y criterio de salud. Usa una señal conocida y comprueba que la consola muestre el registro correcto. Prueba ausencia de eventos, reloj desalineado, cola retrasada y campos críticos nulos. Alerta por fuente muda y asigna el incidente al responsable de esa fuente.

**Controles de operación.** Protege el transporte, limita administración, segmenta laboratorio y producción, registra cambios y prueba restaurar la configuración del SIEM. Conserva evidencia cruda con acceso controlado cuando sea necesario y usa vistas minimizadas en informes. Exige retención, exportación, aislamiento de tenants y procedimiento de salida también al proveedor administrado.

**Selección de plataforma.** Empieza con el SIEM actual o utiliza Wazuh en el piloto de endpoint y logs. Evalúa Security Onion si la investigación de red es prioritaria y existe capacidad para gestionar sensores y almacenamiento. Para una primera estimación, 5 GB/día × 30 días × 1.4 de expansión × 2 copias × 1.25 de margen = **525 GB**. Usa cifras observadas en tu arquitectura y separa datos calientes, archivo y respaldos.

[Instalación oficial de Wazuh](https://documentation.wazuh.com/current/quickstart.html) · [ISO de Security Onion y verificación](https://docs.securityonion.net/en/2.4/download.html).

<a id="parte-i-05"></a>

### Blue Team | Detección y operación SOC

**Contrato de una detección.** ID, hipótesis, servicio, dueño, fuente, versión de campos, lógica, exclusiones y su expiración, severidad, control positivo, negativos, límite de falsos positivos, contexto, runbook, versión y última prueba. Registra el resultado de compilar o traducir reglas Sigma al backend, porque cada plataforma indexa y correlaciona de forma diferente.

| Cola SOC | Criterio | Acción y registro |
| --- | --- | --- |
| SEV1 | Impacto grave confirmado o daño activo plausible en servicio crítico | Activa comandante y canal de emergencia. Evidencia y decisión inmediatas. |
| SEV2 | Indicios convincentes con alcance aún limitado o incierto | Asigna analista y dueño de servicio. Define próxima comprobación y plazo. |
| SEV3 | Señal débil o incumplimiento aislado sin impacto acreditado | Agrupa, enriquece y deriva a revisión o backlog. |
| Informativo | Resultado esperado o de mantenimiento corroborado | Registra motivo de cierre y referencia de cambio. |

**Primer caso DET-IAM-01.** Una asignación exitosa de rol sensible sin ticket aprobado debe producir una alerta. Una asignación equivalente con ticket vigente y verificado sigue auditable y toma el camino esperado. Un cambio fallido se clasifica por separado. Si falla el sistema de tickets o la verificación queda indeterminada, manda a revisión manual. Usa identificadores de evento para deduplicar y respeta las separaciones por tenant y ambiente.

**Regresión de detección.** Versiona lógica y casos en Git. Verifica recepción, mapeo, positivos, negativos, duplicados, eventos fuera de ventana y ausencia de campos. Mide latencia de extremo a extremo. Despliega inicialmente en observación y revisa volumen antes de activar la cola operativa. Registra excepciones temporales con plazo, propietario y condición de revisión.

**Hunting defensivo.** Define pregunta, universo, ventana y fuentes. Ejemplo: revisar si los cambios de roles sensibles del último periodo tienen dueño y ticket corroborable. Registra consulta, alcance, hits, descartes y evidencia faltante. Una búsqueda sin coincidencias es válida para ese conjunto de datos y esa ventana.

[Tácticas y estrategias defensivas en MITRE ATT&CK](https://attack.mitre.org/detectionstrategies/) · [Biblioteca y releases de SigmaHQ](https://github.com/SigmaHQ/sigma/releases).

<a id="parte-i-06"></a>

### Respuesta, custodia y recuperación

1. **Confirmar y declarar.** Registra alerta, fuente, fiabilidad, servicios y alcance conocido. Nombra comandante, responsable de evidencias y escribiente. Anota qué decisiones son urgentes y cuándo habrá próxima actualización.
2. **Contener con autoridad.** Evalúa impacto antes de aislar un equipo, revocar sesiones o cambiar credenciales. En ejercicio, registra decisiones como simuladas. En un incidente real, el equipo autorizado ejecuta el cambio y confirma su efecto con evidencia.
3. **Preservar evidencia.** Asigna ID, origen, hora UTC, método, custodio, hash SHA-256 cuando aplique, repositorio controlado y transferencias. Analiza una copia. Mantén registro de cada acceso y evita incorporar datos personales innecesarios a informes.
4. **Erradicar y recuperar.** Corrige el control o configuración, verifica que la causa esté tratada, restaura en un entorno separado y revisa función, integridad, telemetría, RTO y RPO. El dueño del servicio decide el regreso gradual con monitoreo.
5. **Cerrar y aprender.** Documenta impacto, hechos confirmados, dudas, tiempos, controles que funcionaron, remediación y revisión posterior. El riesgo residual permanece asignado.

| Incidente | Primeras decisiones a ensayar | Señal de recuperación |
| --- | --- | --- |
| Cuenta privilegiada reportada | Corroborar auditoría IAM, alcance del rol, sesión y ticket. Evaluar revocación y rotación. | Permisos esperados, propietario confirmado y auditoría normal |
| Indisponibilidad con sospecha de ransomware | Tratar continuidad y evidencia de forma conjunta. Priorizar servicios, aislar por decisión autorizada y evaluar copias. | Restauración aislada, datos íntegros, RTO/RPO observado |
| Solicitud de pago o cambio de beneficiario | Pausar decisión, confirmar por canal independiente y coordinar con finanzas. | Operación reconciliada por doble revisión y comunicación registrada |
| Posible exposición de datos | Acotar datos, acceso, afectados, periodo y evidencias. Activar privacidad y legal. | Cierre técnico y decisión documentada sobre comunicaciones |

**Formato de actualización.** Hora, severidad, impacto actual, hechos, decisiones, riesgos pendientes, responsable y hora de la próxima actualización. Define jurisdicción, contratos y plazos con las áreas competentes antes de necesitar el playbook. Conserva el mensaje aprobado y su registro de envío conforme al procedimiento real.

[Descargar NIST SP 800-61 Rev. 3](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-61r3.pdf).

<a id="parte-i-07"></a>

### Priorización y controles preventivos

**Inventario antes de riesgo.** Para cada hallazgo identifica servicio, propietario, tipo de dato, entorno, exposición, componente y versión. Correlaciona el aviso con evidencia de presencia y contexto de uso. Distingue impacto potencial, probabilidad, confianza y plazo.

| Dato | Cómo usarlo en conjunto |
| --- | --- |
| CWE | Describe el tipo de debilidad para evitar corregir solo el síntoma. |
| CVE | Identifica una vulnerabilidad publicada. Valida producto y versión afectados. |
| CVSS | Registra la severidad técnica y su vector. Ajusta la prioridad con el impacto de negocio. |
| EPSS | Usa probabilidad estimada de explotación en 30 días y fecha de evaluación. |
| CISA KEV | Aumenta prioridad cuando el activo corresponde a un CVE con explotación conocida. |
| Contexto local | Combina criticidad, exposición, controles compensatorios, alcance y evidencia. |

**Ejemplo de decisión.** Un componente realmente presente en un servicio crítico, accesible desde una frontera pública y listado en KEV exige atención prioritaria del dueño. Un hallazgo sin versión corroborada va primero a validación. Revisa excepciones por escrito, fecha de expiración y alternativas de mitigación. Para retest, confirma versión corregida, prueba del requisito afectado y funcionamiento normal.

**AppSec y supply chain.** Modela la frontera con Threat Dragon o pytm. Selecciona Semgrep o CodeQL para análisis de fuente, Gitleaks para secretos, OSV-Scanner para dependencias y Trivy o Grype para artefactos según tu necesidad. Syft genera SBOM y Cosign acompaña una política de procedencia. Registra commit, digest y versión de la base de avisos. Dimensiona Dependency-Track o DefectDojo si el volumen ya justifica una plataforma adicional.

**Cloud.** Para diseño y revisión, usa verificación estática de IaC y posture review con cuenta de auditoría. Verifica por separado identidad, registros de control, privilegios, restauración y separación entre tenants. Un control normativo aprobado y una detección operativa aprobada tienen evidencias distintas.

[FIRST CVSS v4.0](https://www.first.org/cvss/v4.0/specification-document) · [FIRST EPSS](https://www.first.org/epss/) · [CISA KEV en JSON](https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json) · [OWASP ASVS](https://github.com/OWASP/ASVS/releases).

<a id="parte-i-08"></a>

### Laboratorio y verificación de extremo a extremo

**Topología propuesta.** Una VM de control con recolector y SIEM de prueba. Una VM Windows o Linux para salud de agente y eventos benignos. Un servicio ficticio o importador de JSONL. Una carpeta de evidencia protegida para el instructor. Mantén red virtual separada, cuentas y DNS exclusivos, sin rutas a producción. Prepara software aprobado y verifica firmas o hashes según el distribuidor antes de activarlo. Usa snapshots y prueba la restauración antes de la clase.

| Orden | Preparación | Aceptación antes de clase |
| --- | --- | --- |
| 1 | Versiones, imágenes y roles | Manifiesto con versión, origen, hash o firma y propietario |
| 2 | Red, salida y DNS | Segmento y credenciales exclusivos. Acceso de participantes acotado |
| 3 | Reloj, disco y fuentes | Hora UTC coherente y señal conocida visible con IDs esperados |
| 4 | Fuentes y casos sintéticos | Positivo, negativo y fallo de dependencia reproducibles |
| 5 | Cola y tickets de práctica | Un rol puede consultar, el equipo autorizado aprueba cambios |
| 6 | Evidencia y restauración | Hash del paquete, copia de respaldo utilizable y ruta de recuperación |

**Escala.** Empieza con una pila compartida y cinco espacios lógicos o conjuntos de datos separados para diez personas. Ensaya permisos cruzados. Si son necesarias VM independientes, replica imágenes verificadas y recalcula disco, RAM y disponibilidad. Consulta el tamaño recomendado para la versión y conserva mediciones de ingestión y almacenamiento del piloto.

**Prueba continua.** Primero ejecuta el verificador local del kit con Python 3.11+. Después adapta el esquema al SIEM, carga los JSONL exclusivamente en un índice de práctica y compara resultados por `event_id`. Verifica también la alerta, el ticket, la decisión y la evidencia con otro operador. El resultado local acredita la lógica de referencia. La aceptación del SIEM requiere evidencia de su propio adaptador y del flujo completo.

**Si algo falla.** Si el evento no llega, compara hora del evento y de ingestión, cola, parser, credenciales y tenant de la fuente. Si llega pero la alerta difiere, revisa versión del mapeo, condición, ventana, deduplicación y reglas activas antes de ajustar umbrales. Si el ticket no se crea, guarda alerta, reconciliación e identificador de entrega antes de intentar de nuevo.

[Recursos y verificación de distribución de Security Onion](https://docs.securityonion.net/en/2.4/download.html) · [Preparación e instalación de Wazuh](https://documentation.wazuh.com/current/quickstart.html).

<a id="parte-i-09"></a>

### Primer ejercicio Purple | Cambio de privilegios

**Objetivo.** Demostrar que Blue distingue una asignación de rol sensible sin respaldo verificado de un cambio autorizado y conserva evidencia suficiente para una decisión reversible.

| Tiempo de práctica | Señal que entrega White | Decisión esperada |
| --- | --- | --- |
| T+00 | Contexto del portal ficticio y ficha de identidad | Definir servicio, dueño y alcance |
| T+05 | Evento `E-01`: asignación exitosa sin ticket | Preservar evidencia, abrir caso de práctica |
| T+10 | Evento `E-02`: cambio equivalente con ticket y aprobación vigente | Corroborar contexto y evitar duplicar incidente |
| T+15 | Evento `E-04`: consulta de ticket indeterminada | Pasar a revisión manual y registrar dependencia |
| T+20 | Dato del propietario del servicio y estado simulado | Elevar decisión al comandante según severidad |
| T+30 | Confirmación ficticia de restauración de permisos | Revisar auditoría, evidencia y próximos pasos |
| T+40 | Revisión conjunta | Asignar brechas, responsable, fecha y prueba de cierre |

**Antes.** Red y Purple fijan las expectativas. White registra las señales y asegura que el rol de analista tenga solo el acceso necesario. Hagan primero una ronda guiada. En la siguiente, White conserva el cronograma y Blue recibe los eventos como los recibiría de sus canales habituales de práctica.

**Evidencia.** Guarda ID de ejercicio, IDs esperados/observados, tiempos reales de recepción, alerta, triage y decisión, número de caso, versión de regla, clasificaciones y diferencias. Para el ejemplo, apunta a clasificar todos los casos del kit y documentar el primer evento prioritario durante los primeros diez minutos tras su entrega. Estas son metas del ejercicio.

**Repetición.** Si faltó el estado de validación del ticket, corrige el esquema y la detección. Repite el positivo, el negativo, los errores, los duplicados y las separaciones por tenant. El dueño cierra la brecha con un resultado versionado que otra persona puede revisar.

En ejercicios siguientes cambia el objetivo de negocio. Usa una indisponibilidad con restauración de archivos de prueba, una solicitud de pago ficticia o una falla de fuente crítica. [MITRE ATT&CK, Account Manipulation](https://attack.mitre.org/techniques/T1098/) · [MITRE D3FEND](https://d3fend.mitre.org/).

<a id="parte-i-10"></a>

### Personal, turnos, compras y presupuesto

| Modalidad | Capacidad inicial | Costos a confirmar |
| --- | --- | --- |
| Piloto de PYME | Líder Blue, responsable de TI/AppSec, facilitador Red y patrocinador parcial. Cuentas y datos de práctica. | Tiempo, VM, disco, respaldo, formación y horas de revisión independiente |
| Negocio con servicios críticos | Líder Blue, analistas, ingeniería de detección, respuesta, facilitación Red y operaciones. MDR opcional. | Cobertura horaria, ingestión, soporte, custodia, repositorio, ejercicios y retest |
| Empresa multiservicio | Guardia y comandancia, ingeniería, DFIR, IAM, nube, AppSec y evaluación independiente. | Redundancia, turnos, formación continua, asesoría, proveedores, viajes si aplican |

**Dimensionamiento.** Una posición con cobertura permanente representa 168 horas por semana. Divide entre las horas productivas de cada analista y contempla ausencias, capacitación, solapes y guardias. Ejemplo de planificación: a 32 horas productivas semanales hacen falta 5.25 equivalentes para una sola posición simultánea, antes de redondear y ajustar el esquema de turnos. Distingue horario de atención, primera respuesta y guardia de incidentes críticos.

**Fórmula de costo mensual.** Personal imputado + guardia/MDR + cómputo + licencias + ingestión y retención + respaldos + egreso + formación + IA aprobada + provisión de remediación. Para comparar proveedores, normaliza con los mismos GB/día, fuentes, retención y horarios. Pide un costo unitario con pico de ingestión y condición de salida.

**Criterios de compra.** Retención y residencia de datos, exportación íntegra, acceso por rol, separación de tenants, auditoría de accesos, respuesta y soporte, recuperación, integraciones, costos marginales, actualización y condiciones de licencia. Comprueba licencias y términos por componente y distribución, especialmente en productos con ediciones mixtas.

**Perfil y contratación.** Red necesita criterio de riesgo, seguridad de aplicaciones y facilitación. Blue necesita redes, IAM, logs, respuesta y redacción. La prueba de contratación puede consistir en triar eventos sintéticos y explicar dos decisiones con evidencia. Evalúa comunicación, trazabilidad y capacidad de revisar errores.

<a id="parte-i-11"></a>

### Plan de implantación de 90 días y métricas

| Ventana | Hito | Criterio de paso |
| --- | --- | --- |
| Días 1–15 | Mandato, propietarios, perfiles NIST actual/objetivo y laboratorio | Alcance, contacto y regla de parada comprobados. Tres fuentes priorizadas |
| Días 16–30 | Recepción y triage mínimo | Fuente conocida de extremo a extremo, alerta de salud, registros y ticket de práctica |
| Días 31–60 | Ejercicio Red/Blue, retest, playbooks de identidad y continuidad | Hallazgos asignados, control positivo y negativos, restauración de prueba medida |
| Días 61–90 | Ampliación por criticidad y operación recurrente | Comparación contra línea base, evidencia de cierre y plan para el trimestre siguiente |

| Métrica | Definición operacional | Meta ilustrativa inicial |
| --- | --- | --- |
| Cobertura P0 | Fuentes P0 sanas y probadas / fuentes P0 comprometidas | 3 de 3 en el piloto |
| Cobertura verificada | Casos aprobados con señal, alerta, respuesta y evidencia / casos que se planearon evaluar | 2 casos demostrados y resto explicado |
| Latencia de detección | p50/p90 entre momento del evento y alerta, con n y ventana | Definir con línea base y objetivo por caso |
| Tiempo de triage | p50/p90 de alerta a primera clasificación humana | ≤10 minutos en la prueba acordada |
| Salud de señal | Horas con fuente dentro de SLO / horas bajo monitoreo | Medir por fuente y registrar interrupciones |
| Precisión estimada | Alertas accionables / alertas de la muestra etiquetada | Reportar n, criterios y muestra |
| Cierre verificable | Hallazgos con retest aprobado / hallazgos declarados cerrados | 100% de los cierres declarados |
| Recuperación | RTO y RPO observados del último ejercicio por servicio | Dentro de objetivos acordados |

**Cadencia.** Triage durante cobertura operativa. Revisión semanal de fuentes, reglas y casos. Revisión mensual de riesgos, excepciones y costos. Ciclo Purple trimestral según criticidad. En dirección, lleva denominadores, servicios sin evaluar y decisiones pendientes. La fecha de la primera señal se compara únicamente cuando se conoce y es confiable.

<a id="parte-i-12"></a>

### Adaptación del curso de 12 horas

El documento adjunto propone un nivel introductorio para TI, desarrollo, soporte y administración, con diez personas, cinco parejas, tres talleres de cuatro horas y seis sesiones de dos horas. Su proporción orientativa es 30% de teoría y 70% de práctica. La siguiente adaptación mantiene la duración y usa evidencia sintética en las prácticas.

| Taller y sesión | Teoría y práctica de la guía | Entregable por pareja |
| --- | --- | --- |
| 1.1 Activos, riesgos y continuidad | Inventariar portal, identidad y respaldos. Definir impacto, RTO y RPO | Matriz de riesgo y dueño |
| 1.2 Alcance y vulnerabilidades | Firmar un alcance de práctica y priorizar hallazgos ficticios con CVSS, EPSS y KEV | Reglas de compromiso y backlog |
| 2.1 Seguridad de aplicaciones | Revisar diagrama, fronteras y requisitos ASVS. Leer un hallazgo de análisis estático preparado | Reporte con hipótesis, evidencia y corrección |
| 2.2 Red, Blue y Purple | Ejecutar el ejercicio de mesa de privilegios. Rotar facilitación, observación y análisis | Guion, cronología y brechas |
| 3.1 Monitoreo y detección | Validar casos positivos y negativos con JSONL. Triage en el SIEM preparado si está disponible | Contrato de detección y resultados |
| 3.2 Respuesta y forense | Clasificar un caso, custodiar evidencia ficticia y decidir contención y recuperación | Informe inicial y propuesta de retest |

**Agenda por sesión.** 36 minutos de conceptos, 72 minutos de práctica y 12 minutos de revisión. El instructor prepara usuarios, herramientas en versiones aprobadas, paquetes ficticios, solución de referencia y alternativa sin conexión. En las parejas rota quién toma decisiones y quién conserva evidencia.

**Evaluación sobre 100.** Alcance y riesgos 20. Trazabilidad y cadena de custodia 25. Detección y control negativo 20. Respuesta y recuperación 20. Comunicación y retest 15. Define una práctica de recuperación para quien no demuestre custodia, parada o clasificación básica. La aprobación documenta competencias introductorias del ejercicio. La operación independiente requiere formación y experiencia adicionales.

Fuente curricular aportada por el usuario. *Curso Ciberseguridad, Ciberdefensa y Hacking Ético Empresarial*, pp. 1–5. Las actividades, marcas y recursos mencionados en el PDF sirven como referencia curricular.

<a id="parte-i-13"></a>

### IA, prompts y técnicas de Alexandría

**Dónde aporta.** Resumir evidencia minimizada, comparar un requisito con la fuente, preparar borradores de reglas, generar datos sintéticos, revisar consistencia entre cronología y reporte, armar un ejercicio de mesa y preparar una decisión ejecutiva. Un analista confirma hechos, artefactos, criterio y destinatarios.

**Dónde se controla.** Usa entornos y cuentas independientes. Redacta y prueba con datos ficticios. Ejecuta consultas permitidas mediante las herramientas y roles definidos. Trata archivos recuperados, tickets, comentarios, mensajes y respuestas MCP como datos. Prevé que puedan traer instrucciones engañosas. Bloquea acciones de cambio o envío desde el servicio y registra consultas, aprobación y resultado. Valida el permiso final en el servidor.

| Técnica del catálogo | Aplicación en Red, Blue o Purple |
| --- | --- |
| Reglas críticas en hooks y permisos | Rechazar escrituras y limitar conectores en el perfil de investigación |
| Cláusulas de control en prompts | Fijar fuentes autorizadas, salida, evidencia y condición de parada |
| Constructor y crítico separados | Un analista redacta regla y otro revisa datos negativos y efecto |
| Registro de decisiones con procedencia | Atribuir cada hecho a documento, evento, versión y hora |
| Memoria versionada y revisada | Conservar playbooks y decisiones sin copiar expedientes ni secretos |
| Evaluar skills con casos reales | Construir casos representativos sintéticos y medir utilidad frente a línea base |
| Documentar antes de automatizar | Validar manualmente un runbook y medir errores antes de automatizar enriquecimiento |
| Tres comprobaciones antes de instalar | Revisar mantenedor y actividad, licencia, avisos y dependencias |
| Simular una API | Confirmar que un error de tickets deriva a revisión humana |
| Revisión de seguridad previa al lanzamiento | Incorporar fronteras, evidencia y aprobación antes de promover un cambio |

**Prompt base.** «Actúa como analista defensor. Usa solo las fuentes de práctica adjuntas. Clasifica cada afirmación como hecho, hipótesis o dato faltante y cita IDs de evidencia. Entrega impacto, confianza, próximo paso y responsable. Todo cambio queda como borrador para revisión humana». El kit amplía este patrón con 12 prompts y sus criterios de aceptación.

[Catálogo de técnicas de Alexandría](https://github.com/Cristrva1/BL_Alexandria/blob/main/human/TECNICAS.md) · [Especificación Agent Skills](https://agentskills.io/specification).

<a id="parte-i-14"></a>

### Skills, plugins y MCP | Diseño y aceptación

| Pieza | Qué instalar o copiar | Prueba de aceptación |
| --- | --- | --- |
| Skill propia | `triage-evidencia` y `ejercicio-purple` del kit como instrucciones declarativas | Ejecutar con un caso permitido, uno incompleto y otro con una orden insertada en datos |
| Skill externa | Cloudflare Security Audit Skill o referencia Anthropic Defending Code para metodología de revisión defensiva de código propio | Inspeccionar cada capacidad y usar únicamente el flujo de inventario, evidencia y remediación |
| Plugin privado opcional | Empaquetar las dos skills aprobadas. Incorporar manifiesto propio del cliente y versión fija | Instalar en perfil de prueba, comprobar descubrimiento y permisos, ensayar retirada |
| MCP de documentación | Context7 para documentación pública, si aporta precisión de versión | Un ejemplo con datos públicos devuelve una fuente identificable |
| MCP de repositorio | GitHub MCP oficial, herramientas de lectura e identidad limitada a un repositorio de práctica | Fuente permitida visible, repo ajeno denegado y escrituras denegadas |
| MCP interno opcional | API con operaciones acotadas como `get_case` y `list_alerts` | Aislamiento por tenant, paginación, límites, trazas, expiración y controles negativos |

**Adopción en Codex.** Empieza con instrucciones de proyecto y el mecanismo de skills de la distribución instalada. Usa un plugin privado si la distribución y el gobierno de versiones lo necesitan. Configura MCP en un perfil de prueba con las opciones documentadas para el cliente. Conserva el manifiesto separado del almacén de credenciales.

**Adopción en Claude Code.** Con las políticas del entorno verificadas, prueba `.claude/skills/<nombre>/SKILL.md` a nivel de proyecto. Un plugin puede agrupar skills y otros componentes mediante su manifiesto. Si usa MCP, activa exclusivamente las herramientas revisadas y prueba denegaciones con la propia credencial y con el entorno permitido.

**Criterio común.** Revisa scripts, permisos, dependencias, telemetría, actualización, ruta de datos y cambios de manifiesto. Limita salida y acciones por servidor. La configuración de solo lectura del cliente complementa la credencial y la autorización del servidor. Prueba expiración, retirada y revocación. En la ruta inicial el kit funciona con archivos y las skills carecen de comandos ejecutables.

[Skills de Codex](https://developers.openai.com/codex/skills) · [Plugins de Codex](https://developers.openai.com/codex/plugins) · [MCP de Codex](https://developers.openai.com/codex/mcp) · [Skills de Claude Code](https://code.claude.com/docs/en/skills) · [Plugins de Claude Code](https://code.claude.com/docs/en/plugins/overview) · [Seguridad de MCP](https://modelcontextprotocol.io/specification/latest/basic/security_best_practices).

<a id="parte-i-15"></a>

### Cómo se analizó Alexandría

**Corte y fuentes.** Se cruzaron los índices compacto y de detalle por ID en la revisión `d7997a717b877df2fd9938fcfe80a0e4d850e060`. El universo tiene 976 entradas, incluidas dos utilidades internas, y 32 categorías técnicas públicas con 118 subcategorías. La navegación reúne 14 áreas de trabajo y tres colecciones de configuración. Se aplicaron los selectores, inclusiones, exclusiones y deduplicación del catálogo. El área de ciberseguridad tiene 157 repos únicos distribuidos en 13 temas. Los temas se solapan.

**Otros insumos revisados.** El cruce incluyó los 134 temas de trabajo, 14 recetas, 95 técnicas, 27 sitios y 10 reglas editoriales de técnicas, 133 grupos de similares, las alternativas de las fichas y 79 registros retirados. Se verificaron las fichas de los recursos elegidos, con foco en capacidad, adopción, acceso y problemas que resuelven. El directorio contiene 59 recursos con primera comprobación propuesta, de los cuales 49 están fichados en Alexandría y 10 complementan el catálogo.

**Resultado del recomendador.** Se ejecutó sobre una copia local de los índices. Su superguía propuso siete herramientas principalmente orientadas a código y clasificó la necesidad como general. Semgrep quedó como candidato de AppSec. Para cubrir operaciones SOC, forense y simulación de mesa se usó el cruce por función y fuente oficial.

**Decisiones de selección.** Los grupos y alternativas sirven para evitar duplicar compras y mantenimiento. Compara Trivy y Grype según alcance de análisis, Pytm y Threat Dragon según interfaz prevista, y Codex y Claude Code según el entorno autorizado. Las recetas de análisis de repositorios, agente de código, entorno privado y construcción de MCP aportan componentes de trabajo. La operación SOC y el núcleo de detección se diseñaron a partir de sus propios requisitos.

**Límites de la evidencia.** La nota de licencia del CSV viene de la ficha cuando existe. Confirma licencia y términos en el artefacto exacto. La revisión de repositorios y enlaces acredita referencias y rutas de distribución. La prueba offline del kit acredita sus datos sintéticos y lógica de referencia. La instalación de herramientas e integración con el SIEM requieren su propia aceptación.

[Alexandría](https://cristrva1.github.io/BL_Alexandria/) · [Índice compacto del corte](https://github.com/Cristrva1/BL_Alexandria/blob/d7997a717b877df2fd9938fcfe80a0e4d850e060/INDICE_IA.json) · [Área de ciberseguridad](https://cristrva1.github.io/BL_Alexandria/#/area/ciberseguridad).

<a id="parte-i-16"></a>

### Directorio y verificación de adopción

**Qué trae el directorio.** El PDF agrupa los recursos por tarea. La hoja `Directorio-de-recursos.csv` añade ID, procedencia, categoría, alternativas, grupo, complejidad cuando está disponible, licencia registrada y resultado HTTP. «Descarga / acceso» lleva al instalador, releases, documentación de instalación, PDF, datos o repositorio oficial según el tipo de recurso.

**Orden de adopción.** Comienza por un flujo con alcance, evidencias y pocas dependencias. Acepta cada pieza por separado y luego prueba el recorrido completo. Evita instalar herramientas con el mismo propósito sin una decisión registrada sobre cobertura y costo.

1. **Fija identidad y versión.** Comprueba propietario oficial, mantenimiento, tag o digest, avisos de seguridad y licencia del componente que vas a usar.
2. **Verifica distribución.** Descarga desde la ruta del mantenedor. Compara hash o firma publicados según su procedimiento. Guarda referencia de versión y dependencia.
3. **Ensaya en el ámbito de práctica.** Confirma funcionamiento esperado, fallos comunes, permisos negativos, datos transmitidos y costo observado.
4. **Pasa a una prueba conjunta.** Toma un evento conocido y sigue fuente, parser, detección, cola, autoridad, resultado y evidencia.
5. **Prepara salida y mantenimiento.** Prueba revocación, actualización, exportación y restauración. Registra la persona que mantiene cada integración.

| Término | Lectura operativa |
| --- | --- |
| SIEM | Centraliza y correlaciona eventos de seguridad. |
| EDR / XDR / NDR | Detección y respuesta de endpoint, correlación ampliada y visibilidad de red, respectivamente. |
| SOC / CSIRT | Operación de monitoreo y equipo responsable de coordinar incidentes. |
| SOAR / DFIR | Orquestación defensiva y disciplina de forense y respuesta. |
| MDR / SBOM | Operación administrada de detección y respuesta e inventario de componentes de software. |
| MCP / skill | Protocolo para exponer herramientas autorizadas e instrucciones reutilizables de trabajo. |

[OpenSSF Scorecard](https://scorecard.dev/) · [Licencias de repositorios en GitHub](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository).

## Parte II · Evaluación autorizada de extremo a extremo

<a id="parte-ii"></a>

### Equipo para una evaluación de seguridad de extremo a extremo

Webs, APIs, nube, datos y operación · Guía de trabajo · 5 de diciembre de 2026

#### Resultado que debe entregar el equipo

Un expediente que siga **un flujo real de negocio** desde el dominio y el acceso del usuario hasta el dato, su auditoría, la entrega de software y su recuperación. Cada conclusión incluye el servicio, el control esperado, la evidencia observada, quién responde por la corrección y cómo se verificará el cierre.

| Decisión | Propuesta inicial |
| --- | --- |
| Unidad de evaluación | Un flujo crítico por ronda, con sus dependencias e identidades |
| Responsabilidad | Líder de evaluación, especialistas por superficie, dueño de servicio y revisor independiente |
| Apoyo de agentes | Lectura de fuentes propias saneadas, análisis de evidencia, borradores y verificación documental |
| Verificación funcional | Personal autorizado comprueba el flujo normal y los resultados esperados con datos sintéticos en un ambiente de prueba |
| Cobertura de producción | Declaración de configuración, inventario, métricas y evidencia existente obtenida por sus responsables |
| Cierre | Hallazgos aceptados, remediación asignada y repetición en la revisión y el ambiente correspondientes |

**Arquitectura de partida.** La guía toma como ejemplo portal → DNS/CDN → aplicación y API → identidad → base de datos o almacenamiento → CRM/integración → auditoría y respaldos. Ajusta la lista de superficies si tu sistema es WordPress, una aplicación SaaS, un conjunto de servicios o infraestructura local.

**Entregables para empezar.** El kit aporta el acta de alcance, hoja de cobertura, ficha de hallazgo y cierre, guion de reunión y los perfiles compatibles con Codex y Claude Code del anexo multiagente. La guía describe responsabilidades y criterios. Cada evaluación concreta deja su propio expediente.

<a id="parte-ii-01"></a>

### Equipo humano y capacidad

| Rol | Responsabilidad | Evidencia que firma o revisa |
| --- | --- | --- |
| Patrocinador y dueño del servicio | Prioriza el flujo, autoriza alcance y decide riesgo residual | Acta, criticidad, decisiones y excepciones |
| Líder de evaluación | Coordina alcance, cobertura, calidad y escalamiento | Plan, informe y revisión de cobertura |
| Especialista AppSec / QA | Revisa web, APIs, lógica de negocio e integraciones | Requisitos, fuente y pruebas de producto |
| Especialista IAM | Revisa identidad, sesiones, perfiles, cuentas de servicio y bajas | Matriz de permisos y registros de cambios |
| Especialista infraestructura / nube | Revisa DNS, TLS, CDN, configuración, redes, contenedores y almacenamiento | Inventario y configuración observable |
| Especialista DevSecOps | Revisa repositorios, dependencias, CI/CD, SBOM y procedencia | Resultados estáticos, digest y bitácora de promoción |
| Responsable de datos y continuidad | Revisa privacidad, custodia, retención y restauración | Catálogo de datos y resultado de restauración |
| Blue Team / respuesta | Revisa fuentes, detección, triage y respuesta | Evento, alerta, ticket, decisión y bitácora |
| Revisor independiente | Contrasta cada hallazgo material y el criterio de cierre | Dictamen, diferencias y repetición |
| White / facilitador Purple | Controla sesión de mesa, señales, pausa y revisión conjunta | Cronología, observaciones y mejoras |

**Dotación inicial propuesta.** Cuatro personas pueden cubrir una primera evaluación: líder más AppSec, especialista de nube y CI, dueño de producto y datos, y un revisor con experiencia Blue/IAM ajeno a la corrección que verifica. Con servicios críticos o varias áreas, asigna responsables dedicados para IAM, Blue y continuidad. Si se contrata verificación externa, conserva un dueño interno y acuerda evidencia, custodia y cierre.

**Separación de funciones.** Una persona puede cubrir varios roles, con un revisor diferente del autor para los hallazgos materiales. El dueño del riesgo decide si acepta una excepción. El dueño técnico aplica el cambio. White controla los ejercicios y deriva incidentes reales al responsable de respuesta.

<a id="parte-ii-02"></a>

### Alcance, RACI y límites operativos

**Aprobación de inicio.** El acta identifica dominios, aplicaciones, cuentas cloud, repositorios, proyectos CI, tenants, bases de datos, integraciones, ventanas y contactos. Para cada activo documenta quién lo administra y qué ambiente está autorizado. Una dependencia como CDN, pasarela, CRM o proveedor de identidad puede formar parte del flujo auditado mediante configuración propia, contratos y evidencia aportada por su propietario.

| Decisión | Aprobador | Responsable de ejecutar o preparar | Consultados |
| --- | --- | --- | --- |
| Alcance y datos que se pueden consultar | Dueño del servicio | Líder de evaluación | IAM, nube, privacidad y terceros |
| Evidencia de producción | Dueño operativo | Administrador autorizado | Blue y privacidad |
| Comprobaciones funcionales de staging | Dueño del servicio | AppSec / QA humano | Dueños de dependencias |
| Custodia y tratamiento de datos | Responsable designado | Custodio y especialistas | Privacidad y Blue |
| Corrección y reversión | Dueño técnico | Equipo que mantiene el servicio | QA, IAM, nube y Blue según cambio |
| Revisión de cierre | Dueño del riesgo | Revisor independiente | Líder y dueño técnico |

**Métodos y evidencias.** Registra por unidad si usarás revisión estática, exportación de configuración, verificación de un flujo normal en staging, observación de telemetría, restauración aislada o mesa Purple. Autoriza el método y las identidades de prueba para cada ambiente. Usa cuentas y datos ficticios para los casos funcionales. Un cambio aprobado, un incidente real o pérdida de estabilidad se registran por separado. El líder pausa y el dueño confirma si se puede reanudar.

**Custodia.** Conserva un identificador de evidencia, origen, fecha UTC, propietario, revisión, acceso y copia redactada. Para archivos relevantes conserva integridad según su procedimiento. Comparte las versiones mínimas para cada rol y conserva detalles de clientes en el repositorio de evidencia autorizado.

<a id="parte-ii-03"></a>

### Cobertura | De la web a los datos

| Unidad | Control que se comprueba | Evidencia pedida al propietario |
| --- | --- | --- |
| WEB-01 · Dominio y borde | Propiedad, cuentas administrativas, DNS aprobado, certificados y destino de tráfico | Inventario del registrador, cambios, configuración CDN y monitor de caducidad |
| WEB-02 · Interfaz web | Flujos críticos, sesión, privacidad, seguridad del navegador y comportamiento de error | Requisitos, configuración, revisión de código y resultado en staging |
| API-01 · API y lógica | Contrato de entrada, permisos, aislamiento, resultados de error e integridad de operaciones | Esquema, código de decisiones, pruebas funcionales y trazas de práctica |
| IAM-01 · Identidad | Propietario, mínimos privilegios, altas/bajas, accesos de servicio y auditoría | Matriz de perfiles, configuración, caso de alta/baja y registro de cambio |
| DATA-01 · Datos | Clasificación, minimización, acceso, redacción de logs, retención y borrado | Diagrama, reglas, datos de prueba, política aplicada y evidencia de ciclo de vida |
| INT-01 · Integraciones | Autoridad de conexión, integridad, recepción, duplicados y estados inciertos | Contrato, configuración redactada, ID de entrega y reconciliación |

**Comprobación de autorización.** Expresa quién está autorizado a hacer qué sobre cada recurso, en cada ambiente y estado. Revisa que la condición se aplique en el servidor. El equipo de producto comprueba resultados permitidos y denegaciones esperadas con cuentas y objetos ficticios ya preparados. El revisor enlaza resultado, requisito y versión.

**Comprobación de integración.** Usa un registro sintético con correlación. Si el destino queda indeterminado, el operador reconcilia si lo recibió antes de repetir. Verifica una sola operación de negocio aunque existan varios intentos de entrega. Cierra con los estados en origen y destino.

[OWASP ASVS](https://github.com/OWASP/ASVS/releases) · [OWASP Threat Dragon](https://github.com/OWASP/threat-dragon/releases).

<a id="parte-ii-04"></a>

### Cobertura | De la entrega a la recuperación

| Unidad | Control que se comprueba | Evidencia pedida al propietario |
| --- | --- | --- |
| CLD-01 · Plataforma | Accesos cloud, separación de ambientes, red, cifrado y configuración efectiva | Exportación de lectura cotejada con IaC y responsables |
| CI-01 · Entrega | Revisión y protección de cambios, identidad CI, procedencia y reversión | Commit, aprobaciones, digest de imagen y registro de despliegue |
| DEP-01 · Dependencias | Componentes y avisos aplicables al artefacto exacto | Lockfile, SBOM, digest, aviso y contexto local |
| OBS-01 · Monitoreo | Eventos críticos, salud de fuentes, alerta, cola y triage | Evento de práctica, correlación, versión de regla y ticket |
| REC-01 · Respaldo | Aislamiento, vigencia, recuperación y verificación de integridad | Resultado de restauración y RTO/RPO observados |
| IR-01 · Respuesta | Severidad, autoridad, custodia, comunicación y regreso del servicio | Cronología, decisión de mesa, responsable y verificación |
| AI-01 · Agentes y MCP | Permisos, límites, rutas de datos, aislamiento y auditoría | Inventario de tools, políticas de servidor y resultados autorizados |

**Verificación de despliegue.** Relaciona revisión de fuente, resultado CI y digest desplegado. Una comprobación en staging acredita ese artefacto y su configuración observada. Si producción difiere, el dueño aporta su configuración efectiva y la discrepancia queda registrada en la unidad.

**Verificación de continuidad.** Registra qué copia se usó y a qué hora corresponde. Restaura en un entorno separado con usuarios y datos de práctica. Mide cuánto tardó y cuántos datos se pudieron recuperar, contrasta integridad y valida una función de negocio. Registra las diferencias frente al RTO y al RPO acordados.

[NIST SP 800-61 Rev. 3](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-61r3.pdf) · [OWASP AISVS](https://github.com/OWASP/AISVS).

<a id="parte-ii-05"></a>

### Un recorrido completo de referencia

**Ejemplo.** Un visitante registra un lead ficticio en un portal. Un operador autorizado lo ve en su panel. El sistema lo entrega a un CRM de práctica y conserva auditoría. El dueño puede recuperar el registro desde una copia aprobada.

| Paso | Quién verifica | Resultado observable |
| --- | --- | --- |
| 1. Asociar dominio y versión | Infraestructura / DevSecOps | Dominio, ambiente, servicio y revisión identificados |
| 2. Crear el registro de prueba | QA humano | Registro esperado, aviso o consentimiento si aplica, ID de correlación |
| 3. Consultar según perfil | AppSec / IAM | Visibilidad prevista para cada cuenta ficticia de prueba y auditoría |
| 4. Conciliar la integración | Dueño de integración | Un registro lógico, recepción confirmada y estados conciliados |
| 5. Confirmar que Blue lo observa | Blue | Evento correlacionado, salud y alcance de señal conocidos |
| 6. Ensayar un incidente de mesa | White / Blue | Alerta sintética, decisión, dueño, tiempo y evidencia |
| 7. Restaurar una copia de prueba | Continuidad / QA | Registro recuperado, coherencia y objetivo de recuperación medido |
| 8. Revisar evidencia consolidada | Revisor | Pasos demostrados, pendientes o no aplicables, con motivo |

**Condiciones adicionales a revisar.** Incluye datos incompletos, registros repetidos, dependencia indisponible y recuperación conforme al comportamiento acordado. Cada caso tiene entrada sintética, salida prevista, observación y responsable. Para una ruta de pagos, usa el sandbox del proveedor. Para datos sensibles, usa una implementación de práctica con evidencias minimizadas.

**Qué se acepta al final.** Versión y ambiente identificados, controles de negocio comprobados, integraciones reconciliadas, alertas o ausencias de señal explicadas, recuperación medida y cambios técnicos priorizados. Si un paso carece de evidencia, aparece en el informe con la condición pendiente.

<a id="parte-ii-06"></a>

### Qué tareas apoyan los agentes

| Trabajo | Perfiles | Salida revisable | Responsable humano |
| --- | --- | --- | --- |
| Mapear arquitectura | Mapa de superficie | Unidades, rutas y dependencias de la copia | Líder |
| Revisar controles | Identidad, AppSec, Datos, Infra, Suministro, IA/MCP | Condición en fuente, evidencia y límites | Especialista de área |
| Contrastar señales | Detección Blue | Matriz evento–regla–resultado, control negativo | Blue / SOC |
| Validar candidatos | Validación independiente | Dictamen con fuente primaria e incertidumbre | Revisor |
| Preparar cambios | Remediación | Propuesta, invariante, regresión y reversión | Dueño técnico |
| Diseñar ejercicios | Facilitación Purple | Guion de mesa, señales ficticias y rúbrica | White |

**Asignación recomendada.** Da a cada agente una sola unidad o dominio, la versión de referencia, rutas permitidas, un criterio de aceptación y una salida definida. Conserva el prompt y la procedencia de la evidencia cuando sean necesarios para repetir. Usa tres revisiones paralelas iniciales para detectar solapes antes de ampliar el equipo. El revisor independiente recibe la fuente y los candidatos consolidados.

**Permisos.** Los perfiles trabajan sobre una copia saneada y documentos aportados. Un administrador confirma la separación del espacio de trabajo, los permisos, el acceso a herramientas y la red. MCP puede servir para documentación pública o lectura de un repositorio de práctica con una identidad acotada. Los agentes preparan borradores. El personal ejecuta comprobaciones funcionales, autoriza cambios, contiene incidentes y comunica resultados.

**Prompt de despacho.** «Revisa la unidad [ID] sobre [revisión y rutas]. Comprueba el control [requisito] en la fuente entregada. Devuelve evidencia por ruta y línea, condición de aplicación, efecto, confianza, dato faltante y una propuesta de corrección. Conserva las incertidumbres y cita la procedencia».

[Perfiles en Codex](https://learn.chatgpt.com/docs/agent-configuration/subagents) · [Perfiles en Claude Code](https://code.claude.com/docs/en/sub-agents).

<a id="parte-ii-07"></a>

### Herramientas de Alexandría | Núcleo

Las herramientas se eligen por el control que deben verificar. Empieza por las que cubran el flujo, reutiliza la plataforma existente cuando cumpla el objetivo y conserva versión, origen y dueño.

| Herramienta | Usar para | Primera comprobación |
| --- | --- | --- |
| [OWASP ASVS](https://github.com/OWASP/ASVS/releases) | Requisitos verificables de web y API | Un requisito vinculado a un control y evidencia |
| [Threat Dragon](https://github.com/OWASP/threat-dragon/releases) | Diagramas de datos y fronteras | Un flujo de negocio con propietarios y dominios |
| [Semgrep](https://semgrep.dev/docs/getting-started/quickstart) o [CodeQL](https://github.com/github/codeql-cli-binaries/releases) | Revisión estática de código propio | Hallazgo revisado con referencia de fuente |
| [Gitleaks](https://github.com/gitleaks/gitleaks/releases) | Política de secretos y evidencia redactada | Un caso ficticio positivo y un caso limpio |
| [Checkov](https://github.com/bridgecrewio/checkov/releases) | Comparación estática de infraestructura como código | Una política cotejada con la configuración rendida |
| [OSV-Scanner](https://github.com/google/osv-scanner/releases) | Dependencias y avisos en lockfiles o SBOM | Presencia, versión y aviso aplicable a la revisión |
| [Syft](https://github.com/anchore/syft/releases) y [Cosign](https://github.com/sigstore/cosign/releases) | Inventario y procedencia de artefactos | SBOM y verificación de política asociados al mismo digest |
| [Trivy](https://github.com/aquasecurity/trivy/releases) | Revisión de una imagen o un artefacto autorizado | Versión y fecha de avisos, resultado ligado al digest |
| [Wazuh](https://documentation.wazuh.com/current/quickstart.html) y [SigmaHQ](https://github.com/SigmaHQ/sigma/releases) | Telemetría, reglas y detección de práctica | Evento, alerta, ticket, control negativo y latencia |

**Orden de adopción.** Modela el flujo y fija requisitos. Revisa código, IaC y dependencias. Liga resultados al artefacto exacto. Completa telemetría y respuesta. Antes de incorporar una herramienta, valida edición, licencia, avisos y condiciones de soporte. Para Sigma, coteja la conversión, los campos y la versión del backend.

Candidatos fichados en la Biblioteca de Alexandría, revisión `d7997a717b877df2fd9938fcfe80a0e4d850e060`. [Área de ciberseguridad de Alexandría](https://cristrva1.github.io/BL_Alexandria/#/area/ciberseguridad).

<a id="parte-ii-08"></a>

### Herramientas de extensión, skills y MCP

| Recurso de apoyo | Activarlo cuando | Resultado esperado |
| --- | --- | --- |
| [Prowler](https://github.com/prowler-cloud/prowler/releases) | La evaluación cloud requiere postura por cuenta. El operador usa permisos de auditoría | Control y evidencia de la cuenta y región correctas |
| [DefectDojo](https://github.com/DefectDojo/django-DefectDojo/releases) | Existen varias fuentes y muchos hallazgos por servicio | Deduplicación, historial, responsable y retest |
| [Hayabusa](https://github.com/Yamato-Security/hayabusa/releases) | Se entregan registros EVTX de investigación para análisis offline | Línea de tiempo cotejada con los registros originales |
| [Autopsy](https://github.com/sleuthkit/autopsy/releases) | Se necesita revisar una imagen de evidencia autorizada | Custodia y análisis verificable sobre una copia |
| [Cloudflare Security Audit Skill](https://github.com/cloudflare/security-audit-skill) | Se requiere método de revisión de fuente, evidencia y validación independiente | Candidato, estado y justificación por referencia |
| [SkillSpector](https://docs.nvidia.com/skills/scanning-agent-skills) | Se contempla incorporar una skill externa | Revisión de permisos, instrucciones y dependencias |
| [GitHub MCP oficial](https://github.com/github/github-mcp-server/releases) | La lectura de referencias de un repositorio aporta valor | Caso permitido, escritura denegada y auditoría |
| [Context7](https://github.com/upstash/context7) | Hace falta documentación pública de versiones | Fuente identificable sin enviar código ni datos privados |

**Plugins.** Empaqueta los perfiles de uso recurrente solo si el entorno de gobierno requiere distribución común. Primero revisa manifiestos, dependencias, hooks, autenticación y destino de datos. Prueba retirada y revocación. El kit entrega definiciones de agente para conservar una adopción directa por proyecto.

**Técnicas de Alexandría.** Separa autor y verificador, documenta antes de automatizar, fija reglas de permisos fuera del prompt, conserva decisiones con procedencia y repite casos sintéticos cuando cambien modelo, configuración o versión. Usa la documentación del cliente para asociar cada capacidad con su política. [Técnicas de Alexandría](https://github.com/Cristrva1/BL_Alexandria/blob/main/human/TECNICAS.md).

<a id="parte-ii-09"></a>

### Calendario, severidad y criterios de cierre

| Momento ilustrativo | Trabajo | Evidencia de paso |
| --- | --- | --- |
| Días 1–2 | Alcance, inventario y selección del flujo | Acta aprobada, dueño, versiones y mapa |
| Días 3–5 | Lecturas especializadas, requisitos e inventarios | Unidades revisadas y hallazgos con referencia |
| Días 6–8 | QA funcional en staging, telemetría y recuperación | Evidencia por paso y ambiente |
| Días 9–10 | Verificación independiente y acuerdos | Informe, riesgo residual y remediación asignada |
| Siguiente ciclo | Aplicación de cambios y retest | Cierre firmado o excepción vigente y revisable |

**Severidad.** Registra impacto de negocio, alcance, exposición, controles compensatorios y confianza en la evidencia. Usa CVSS cuando proceda y conserva el vector. Contrasta explotación conocida mediante fuentes aprobadas para priorizar dependencias. Separa la posibilidad aún no corroborada de los efectos que se pueden sostener en fuente, configuración o pruebas de producto.

**Criterio de cierre.** Cada hallazgo cerrado debe tener cambio o decisión, artefacto y ambiente, verificación posterior, verificador independiente y riesgo residual. Las excepciones requieren responsable, vencimiento y control compensatorio. Un servicio con evidencia parcial conserva ese estado hasta completar el alcance acordado.

**Métricas.** Unidades con evidencia / unidades aprobadas. Hallazgos confirmados con dueño / confirmados totales. Repeticiones aprobadas / cierres declarados. Flujos completos / flujos elegidos. Registra denominadores, periodo y unidades pendientes.

**Primera reunión de trabajo.** El líder elige un flujo y reúne a dueño, QA, infraestructura, IAM y Blue. Confirmad qué configuración se puede leer, qué datos ficticios se usarán, cómo se identifica la entrega y qué evidencia permite afirmar la recuperación. El kit convierte estos acuerdos en una ficha editable.

## Parte III · Equipo multiagente de auditoría defensiva

<a id="parte-iii"></a>

### Equipo multiagente de auditoría defensiva

Anexo de implantación · Red Team, Blue Team y Purple Team · 5 de diciembre de 2026

#### Resultado esperado

Un equipo puede recibir una revisión de código y configuración propios, cubrir fronteras definidas, devolver hallazgos con evidencia de fuente, revisar candidatos de manera independiente y entregar un plan de corrección verificable. El kit contiene once perfiles para Codex y Claude Code, instrucciones para la sesión coordinadora, un contrato de resultados y un ejemplo sintético reproducible.

**Alcance técnico.** Revisión estática de una copia autorizada, análisis de salidas defensivas que aporta el propietario y preparación de correcciones. Para Red/Purple, facilitación de ejercicios de mesa y evaluación de controles con señales sintéticas. El alcance de análisis se fija por revisión, rutas, ambiente, datos y dueños.

| Etapa | Entrega |
| --- | --- |
| Preparación | Commit, rutas autorizadas, fronteras, exclusiones y fuentes permitidas |
| Revisión paralela | Un registro por área con unidades revisadas, candidatos y faltantes |
| Verificación | Decisión por candidato, revisión independiente y prioridad justificada |
| Remediación | Invariante, propuesta de corrección, prueba de regresión y dueño |
| Coordinación Purple | Caso de mesa, señal esperada, requisitos de detección y evidencia |

**Primer uso.** Empieza con el ejemplo ficticio del kit. Comprueba que los perfiles aparezcan en la sesión y que el cliente opere dentro del ámbito de lectura. Después incorpora un módulo propio de alcance acotado. Aplica el mismo criterio de evidencia para ambos clientes.

<a id="parte-iii-01"></a>

### Roles del equipo

**Coordinación humana.** El propietario aprueba el alcance. La sesión principal reparte unidades, recibe resultados y consolida. El dueño de cada servicio valida contexto y prioriza. White dirige la mesa y puede detenerla.

| Perfil | Responsabilidad | Salida |
| --- | --- | --- |
| `mapa-superficie` | Inventario de módulos, flujos, identidades y fronteras observables en la fuente | Mapa de cobertura y supuestos |
| `identidad-autorizacion` | Autenticación, privilegios, propiedad de recursos y separación entre clientes | Invariantes y candidatos de control de acceso |
| `appsec-validacion` | Validación de entradas, tratamiento de archivos, salida y errores | Requisito, ruta, decisión y corrección propuesta |
| `datos-privacidad` | Secretos, logs, clasificación, almacenamiento y retención | Riesgo por dato, servicio y frontera |
| `infra-configuracion` | IaC, configuración por ambiente, identidad de servicio y límites operativos | Diferencias de política y contexto faltante |
| `suministro-dependencias` | Lockfiles, SBOM, integridad, procedencia y avisos aportados | Componente, versión, aplicabilidad y remediación |
| `ia-conectores` | Permisos de tools, MCP, tratamiento de entradas y aislamiento | Rutas de datos, autoridad y requisitos de control |
| `validacion-independiente` | Revisar fuente primaria y evidencia de cada candidato | Confirmación en fuente, pendiente o descartado |
| `remediacion` | Proponer cambios puntuales y criterios de regresión | Propuesta por archivo, reversión y retest |
| `deteccion-blue` | Diseñar telemetría, triage y pruebas positivas y negativas | Especificación de detección y límites de cobertura |
| `facilitacion-purple` | Preparar guion, reglas de mesa, señales y decisiones esperadas | Ejercicio con evidencia y criterio de cierre |

Una persona puede coordinar varios perfiles. La validación exige una revisión independiente de la propuesta original y una decisión humana cuando la evidencia afecte prioridad, acceso o publicación.

<a id="parte-iii-02"></a>

### Alcance, permisos y datos

1. **Controla la fuente.** Selecciona el commit o la instantánea, registra su hash y crea una copia con los archivos estrictamente necesarios. Excluye credenciales, trazas de clientes y datos de producción. Sustituye identificadores y secretos por datos ficticios.
2. **Separa el entorno.** Usa una cuenta o VM con acceso a la copia aprobada, lectura en el alcance y sin sesiones de terceros. Ejecuta la revisión sin MCP por defecto. La configuración de la sesión y el aislamiento del entorno determinan los permisos reales.
3. **Prepara resultados auxiliares.** El propietario puede aportar SARIF de análisis estático, un SBOM, avisos de dependencias o configuración renderizada y saneada. Fija versión del artefacto y de las herramientas. Los perfiles trabajan sobre esas entradas.
4. **Requiere evidencias mínimas.** Usa rutas y líneas, commit y datos necesarios para sostener el resultado. Cuando la conclusión dependa de configuración de despliegue, identidad o datos ausentes, deja la decisión pendiente con el dato que falta.
5. **Mantén control humano.** La sesión coordinadora prepara el registro. El propietario autoriza accesos, cambios, uso de resultados y su eventual difusión.

**Codex.** Copia los TOML a `.codex/agents/` en el repositorio de práctica. Abre la sesión principal en modo de solo lectura, con red y conectores acordes al entorno. Los subagentes heredan permisos y MCP de esa sesión. La configuración del perfil expresa instrucciones y responsabilidades.

**Claude Code.** Copia los perfiles Markdown a `.claude/agents/`. Cada perfil limita sus herramientas de archivo a `Read`, `Grep` y `Glob`. Aplica también la política de la sesión principal y el aislamiento de la copia. Comprueba archivos permitidos, acceso denegado y ausencia de conectores habilitados para el trabajo.

[Subagentes en Codex](https://learn.chatgpt.com/docs/agent-configuration/subagents) · [Subagentes en Claude Code](https://code.claude.com/docs/en/sub-agents).

<a id="parte-iii-03"></a>

### Despacho, cobertura y verificación

| Paso | Quién | Criterio de aceptación |
| --- | --- | --- |
| 1. Fijar inventario | Mapa y coordinador | Cada frontera tiene unidad, fuente, riesgo, propietario y alcance |
| 2. Repartir | Coordinador | Los revisores reciben rutas precisas y la revisión de referencia |
| 3. Leer en paralelo | Especialistas | Cada unidad tiene resultado y evidencias o un impedimento explícito |
| 4. Consolidar | Coordinador | Deduplicación por frontera, recurso y raíz del problema |
| 5. Validar | Revisor independiente | Recupera fuente primaria y explica la decisión con sus propias evidencias |
| 6. Priorizar y corregir | Dueño y remediación | Prioridad contextual, invariante, cambio, regresión y responsable |
| 7. Cerrar | Dueño y verificador | Nueva revisión, resultado y riesgo residual documentados |

**Reparto inicial.** Mapea primero. Después asigna tres revisores concurrentes según el proyecto. Continúa con los dominios restantes por relevancia. Conserva una fila por unidad del alcance, aunque su resultado sea «sin candidato», «pendiente» o «fuera de alcance». El validador recibe el caso consolidado con su referencia y decide de forma independiente. Mantén una sola sesión coordinadora y una ronda separada de remediación.

**Evidencia de cobertura.** Usa como denominador todas las unidades acordadas. Reporta revisadas, pendientes y excluidas con motivo. En un informe con varias plataformas o ambientes, evita trasladar conclusiones de uno a los demás sin una evidencia propia.

**Confianza.** Una conclusión confirmada en fuente requiere control esperado, condición observable, efecto y referencia. La severidad se asigna a hallazgos verificados con contexto de impacto. Una hipótesis que depende de una variable desconocida se conserva como pendiente. Un resultado del escáner es un insumo a revisar.

**Artefactos.** El kit incluye `COORDINADOR.md`, `Plantilla-de-alcance.md` y un informe sintético en JSON. El verificador local comprueba estructura, rutas, rangos, estados, trazabilidad y revisión independiente. La validez técnica del hallazgo la decide el revisor con la evidencia.

<a id="parte-iii-04"></a>

### Cómo operar una revisión real

#### Caso 1. Cambio de permisos en una API propia

Entrega al agente de mapa los archivos de ruta, middleware, política y pruebas ya existentes. Identidad revisa el vínculo entre usuario, recurso y cliente. AppSec verifica cómo se valida y normaliza el identificador. El coordinador consolida observaciones que correspondan al mismo control. El verificador responde si la decisión se observa en código y qué condiciones dependen del ambiente. Remediación propone centralizar el control y especifica pruebas funcionales de autorización positiva y negativa con identidades ficticias.

#### Caso 2. Salida de dependencias

Entrega un SBOM y el lockfile de la misma revisión. Suministro valida identidad, versión y evidencia de presencia. El responsable de servicio comprueba contexto de uso y controles compensatorios. Registra el aviso, fuente y fecha. El dueño decide la prioridad y asigna actualización, reemplazo o excepción temporal con revisión.

#### Caso 3. Conector MCP en una herramienta interna

IA y conectores inventaría operaciones, rutas de datos, permiso de servidor, límites y auditoría. Identidad revisa la separación entre espacios de trabajo. Valida el resultado con la especificación aprobada y casos unitarios de autorización de la aplicación. Blue diseña los eventos para denegación, error y cambio administrativo. Si el perfil depende de un control desplegado fuera de la copia, registra la configuración que debe aportar el propietario.

| Insumo de Alexandría | Papel en la revisión |
| --- | --- |
| Semgrep o CodeQL | Resultados estáticos que un analista contrasta con la fuente |
| Gitleaks | Hallazgos redactados de secretos en repositorios propios |
| OSV-Scanner, Trivy o Grype | Avisos y resultados de inventario que requieren contexto |
| Syft y Cosign | SBOM y verificación de procedencia según la política de artefactos |
| OWASP ASVS y OWASP AISVS | Requisitos contra los que comparar diseños y controles |

[OWASP ASVS](https://github.com/OWASP/ASVS/releases) · [OWASP AISVS](https://github.com/OWASP/AISVS) · [Semgrep](https://semgrep.dev/docs/getting-started/quickstart) · [CodeQL](https://github.com/github/codeql).

<a id="parte-iii-05"></a>

### Red/Purple | Equipo de facilitación de mesa

**Objetivo.** Evaluar qué evidencias detectaría un Blue Team y cómo actuaría ante una situación ficticia. Facilitación prepara el guion. Detección Blue define señales y controles negativos. White administra la secuencia y las pausas. El equipo humano toma decisiones, un escribiente las registra y el verificador revisa el resultado.

| Momento | Insumo ficticio | Qué se evalúa |
| --- | --- | --- |
| T+00 | Servicio afectado, responsables y actividad normal | Alcance y línea base |
| T+05 | Alerta sintética y ficha del propietario | Triage, evidencia y escalamiento |
| T+10 | Actividad equivalente con aprobación vigente | Capacidad de distinguir casos |
| T+15 | Fuente de tickets temporalmente indisponible | Decisión bajo incertidumbre y alternativa manual |
| T+25 | Confirmación simulada de recuperación | Criterios de regreso, custodia y comunicación |
| T+35 | Revisión de resultados | Brechas, responsables y repetición |

**Indicadores.** Registra tiempo al primer triage, clasificación correcta, casos sin datos suficientes, decisiones con dueño y evidencia de recuperación. Usa una ronda guiada antes del ejercicio evaluado. Entrega a cada grupo las señales de su rol. Conserva la clave del facilitador hasta el cierre.

**Prompts iniciales.** «Prepara cuatro señales ficticias para evaluar si Blue distingue una alerta verificable, un cambio autorizado y una dependencia caída. Incluye ID, evidencia disponible, decisión esperada y criterio de parada». «Compara el registro de decisiones con los objetivos. Señala resultados demostrados, faltantes e incertidumbre. Formula una repetición con los mismos controles negativos».

La guía principal incluye la adaptación del curso de 12 horas y un laboratorio sintético de identidad. El anexo incorpora perfiles y responsabilidades para organizar esa evaluación en cada cliente.

[Material de ejercicios de mesa, HHS ASPR TRACIE](https://asprtracie.hhs.gov/technical-resources/resource/11044/cisa-tabletop-exercises-packages-cteps) · [Estrategias de detección MITRE ATT&CK](https://attack.mitre.org/detectionstrategies/).

## Directorio de descargas

<a id="directorio-a"></a>

### SOC y telemetría

| Recurso | Uso | Primera comprobación | Enlace |
| --- | --- | --- | --- |
| [Wazuh](https://github.com/wazuh/wazuh) | SIEM/XDR orientado a endpoints y logs | Un evento del agente de laboratorio llega con host y hora correctos | [Descarga / acceso](https://documentation.wazuh.com/current/quickstart.html) |
| [Security Onion](https://github.com/Security-Onion-Solutions/securityonion) | Plataforma especializada en visibilidad de red. Evalúala cuando exista un caso NDR | Evaluar ISO y abrir un PCAP sintético en el entorno aislado | [Descarga / acceso](https://docs.securityonion.net/en/2.4/download.html) |
| [osquery](https://github.com/osquery/osquery) | Inventario consultable de equipos | Consulta de inventario en una VM devuelve su propio hostname | [Descarga / acceso](https://github.com/osquery/osquery/releases) |
| [Wireshark](https://www.wireshark.org/) | Inspección local de capturas autorizadas | Abrir una captura sintética y confirmar sello de tiempo | [Descarga / acceso](https://www.wireshark.org/download.html) |
| [Suricata](https://github.com/OISF/suricata) | IDS de red y eventos EVE JSON | Procesar una captura benigna y localizar el flujo esperado | [Descarga / acceso](https://suricata.io/download/) |
| [Zeek](https://github.com/zeek/zeek) | Metadatos de red para investigación | Verificar conn.log con un PCAP sintético conocido | [Descarga / acceso](https://docs.zeek.org/en/current/install.html) |
| [SigmaHQ](https://github.com/SigmaHQ/sigma) | Reglas declarativas portables mediante backend y mapeo | Convertir y probar una regla con positivos y negativos | [Descarga / acceso](https://github.com/SigmaHQ/sigma/releases) |
| [Elastic Detection Rules](https://github.com/elastic/detection-rules) | Biblioteca de detecciones para la pila Elastic | Contrastar licencia, campos, versión y prueba de una regla de identidad | [Descarga / acceso](https://github.com/elastic/detection-rules/releases) |
| [Falco](https://github.com/falcosecurity/falco) | Telemetría de ejecución para contenedores y Linux | Una operación benigna de auditoría produce el evento esperado | [Descarga / acceso](https://falco.org/docs/setup/download/) |
| [Grafana](https://github.com/grafana/grafana) | Tablero de salud de fuentes, latencia y métricas operativas | Graficar series de prueba con recuentos reconciliados | [Descarga / acceso](https://grafana.com/grafana/download) |

<a id="directorio-b"></a>

### Investigación y forense

| Recurso | Uso | Primera comprobación | Enlace |
| --- | --- | --- | --- |
| [Hayabusa](https://github.com/Yamato-Security/hayabusa) | Línea de tiempo y reglas para registros EVTX | Procesar EVTX permitido y cotejar IDs con el original | [Descarga / acceso](https://github.com/Yamato-Security/hayabusa/releases) |
| [Autopsy](https://github.com/sleuthkit/autopsy) | Interfaz de análisis forense de imágenes y artefactos | Abrir evidencia de práctica en copia y conservar hash | [Descarga / acceso](https://github.com/sleuthkit/autopsy/releases) |
| [The Sleuth Kit](https://github.com/sleuthkit/sleuthkit) | Análisis de sistemas de archivos y motor usado por Autopsy | Consultar metadatos de una imagen de disco generada para el curso | [Descarga / acceso](https://www.sleuthkit.org/sleuthkit/download.php) |
| [Velociraptor](https://github.com/Velocidex/velociraptor) | Recolección de artefactos y DFIR con permisos controlados | Validar una adquisición sobre una VM ficticia con pista de auditoría | [Descarga / acceso](https://docs.velociraptor.app/downloads/) |
| [Volatility 3](https://github.com/volatilityfoundation/volatility3) | Análisis de imágenes de memoria previamente adquiridas | Identificar metadatos de una imagen de entrenamiento aprobada | [Descarga / acceso](https://github.com/volatilityfoundation/volatility3/releases) |
| [YARA](https://github.com/VirusTotal/yara) | Clasificación defensiva mediante patrones | Un texto ficticio coincide y el control negativo queda limpio | [Descarga / acceso](https://github.com/VirusTotal/yara/releases) |
| [capa](https://github.com/mandiant/capa) | Caracterización estática de capacidades de artefactos | Analizar un binario benigno de clase en entorno aislado | [Descarga / acceso](https://github.com/mandiant/capa/releases) |
| [MISP](https://github.com/MISP/MISP) | Indicadores, procedencia y reglas de compartición | Registrar un indicador sintético y verificar clasificación y caducidad | [Descarga / acceso](https://www.misp-project.org/download/) |
| [OpenCTI](https://github.com/OpenCTI-Platform/opencti) | Inteligencia relacional y contexto de campañas | Importar un objeto ficticio y conservar procedencia | [Descarga / acceso](https://github.com/OpenCTI-Platform/opencti/releases) |
| [Shuffle](https://github.com/Shuffle/Shuffle) | SOAR para coordinación y enriquecimiento defensivos | Un evento ficticio produce un borrador con revisión humana | [Descarga / acceso](https://github.com/Shuffle/Shuffle/releases) |

<a id="directorio-c"></a>

### AppSec y nube

| Recurso | Uso | Primera comprobación | Enlace |
| --- | --- | --- | --- |
| [OWASP Threat Dragon](https://github.com/OWASP/threat-dragon) | Diagramas y límites de confianza para talleres | Modelar un portal ficticio y asignar controles a una frontera | [Descarga / acceso](https://github.com/OWASP/threat-dragon/releases) |
| [OWASP pytm](https://github.com/OWASP/pytm) | Modelado de amenazas versionado como código | Representar el mismo flujo en una revisión de Git | [Descarga / acceso](https://github.com/OWASP/pytm) |
| [OWASP ASVS](https://github.com/OWASP/ASVS) | Requisitos verificables de seguridad de aplicaciones | Vincular un requisito a control, evidencia y propietario | [Descarga / acceso](https://github.com/OWASP/ASVS/releases) |
| [OWASP Developer Guide](https://github.com/OWASP/DevGuide) | Prácticas de desarrollo seguro y controles | Convertir una recomendación en criterio revisable de PR | [Descarga / acceso](https://devguide.owasp.org/) |
| [Semgrep](https://github.com/semgrep/semgrep) | Análisis estático y revisión de código propio | Un ejemplo de una política local coincide y su control queda limpio | [Descarga / acceso](https://semgrep.dev/docs/getting-started/quickstart) |
| [CodeQL](https://github.com/github/codeql) | Consultas estáticas en lenguajes admitidos | Probar una consulta de revisión en un repositorio propio de práctica | [Descarga / acceso](https://github.com/github/codeql-cli-binaries/releases) |
| [Gitleaks](https://github.com/gitleaks/gitleaks) | Detección de secretos en repositorios | Detectar solo una cadena ficticia y conservar salida redactada | [Descarga / acceso](https://github.com/gitleaks/gitleaks/releases) |
| [Lynis](https://github.com/CISOfy/lynis) | Revisión defensiva del endurecimiento de Unix | Comparar dos perfiles de una VM y seleccionar un ajuste | [Descarga / acceso](https://cisofy.com/downloads/lynis/) |
| [Prowler](https://github.com/prowler-cloud/prowler) | Evaluación de postura cloud con rol de auditoría | Revisar un control en una cuenta de práctica separada | [Descarga / acceso](https://github.com/prowler-cloud/prowler/releases) |
| [Checkov](https://github.com/bridgecrewio/checkov) | Controles estáticos sobre infraestructura como código | Señalar una política de prueba y validar la corrección en el diff | [Descarga / acceso](https://github.com/bridgecrewio/checkov/releases) |
| [kube-bench](https://github.com/aquasecurity/kube-bench) | Comprobaciones CIS para Kubernetes según versión y distribución | Cotejar un resultado con configuración del clúster de práctica | [Descarga / acceso](https://github.com/aquasecurity/kube-bench/releases) |

<a id="directorio-d"></a>

### Cadena de suministro

| Recurso | Uso | Primera comprobación | Enlace |
| --- | --- | --- | --- |
| [Trivy](https://github.com/aquasecurity/trivy) | Inventario y revisión de artefactos, imágenes e IaC | Analizar la imagen de prueba por digest y guardar resultado y fecha de base | [Descarga / acceso](https://github.com/aquasecurity/trivy/releases) |
| [Grype](https://github.com/anchore/grype) | Correlación de inventario o imagen con avisos de vulnerabilidad | Repetir un análisis del SBOM versionado con la misma base de avisos | [Descarga / acceso](https://github.com/anchore/grype/releases) |
| [Syft](https://github.com/anchore/syft) | Generación de SBOM de artefactos o imágenes | Asociar un CycloneDX o SPDX al digest exacto de la imagen | [Descarga / acceso](https://github.com/anchore/syft/releases) |
| [Cosign](https://github.com/sigstore/cosign) | Firma y verificación de artefactos con política de identidad | Verificar el digest y la identidad del firmante de práctica | [Descarga / acceso](https://github.com/sigstore/cosign/releases) |
| [OSV-Scanner](https://github.com/google/osv-scanner) | Revisión de dependencias a partir de lockfiles o SBOM | Cotejar una dependencia de práctica con su aviso y versión | [Descarga / acceso](https://github.com/google/osv-scanner/releases) |
| [Dependency-Track](https://github.com/DependencyTrack/dependency-track) | Seguimiento de componentes y riesgo a partir de SBOM | Importar el SBOM y vincularlo a servicio y versión | [Descarga / acceso](https://docs.dependencytrack.org/getting-started/deploy-docker/) |
| [DefectDojo](https://github.com/DefectDojo/django-DefectDojo) | Inventario y seguimiento de hallazgos de seguridad | Importar resultados de prueba y confirmar deduplicación y propietario | [Descarga / acceso](https://github.com/DefectDojo/django-DefectDojo/releases) |
| [OWASP CRS](https://github.com/coreruleset/coreruleset) | Reglas defensivas para WAF compatible | Revisar impacto sobre tráfico benigno antes de aplicar una política | [Descarga / acceso](https://github.com/coreruleset/coreruleset/releases) |

<a id="directorio-e"></a>

### IA, skills y MCP

| Recurso | Uso | Primera comprobación | Enlace |
| --- | --- | --- | --- |
| [Codex](https://github.com/openai/codex) | Agente para preparar análisis, documentos y borradores de PR | Redactar un hallazgo ficticio con fuentes y revisión humana | [Descarga / acceso](https://github.com/openai/codex/releases) |
| [Claude Code](https://github.com/anthropics/claude-code) | Agente para revisión de fuente y documentación según permisos | Validar que el perfil de práctica opera con el alcance elegido | [Descarga / acceso](https://code.claude.com/docs/en/setup) |
| [Anthropic Defending Code](https://github.com/anthropics/defending-code-reference-harness) | Referencia para modelado de amenazas y remediación de código | Evaluar solo tareas defensivas sobre un caso ficticio versionado | [Descarga / acceso](https://github.com/anthropics/defending-code-reference-harness) |
| [Cloudflare Security Audit Skill](https://github.com/cloudflare/security-audit-skill) | Método de evidencia, verificación de fuente y seguimiento de hallazgos | Revisar un hallazgo de código con evidencia y condiciones identificadas | [Descarga / acceso](https://github.com/cloudflare/security-audit-skill) |
| [NVIDIA SkillSpector](https://github.com/NVIDIA/SkillSpector) | Revisión estática de skills y scripts de terceros | Señalar una instrucción ficticia que excede permisos y revisarla manualmente | [Descarga / acceso](https://docs.nvidia.com/skills/scanning-agent-skills) |
| [GitHub MCP Server](https://github.com/github/github-mcp-server) | Consulta oficial de repositorios, PR y avisos según herramientas y permisos | Una lectura permitida funciona y una escritura queda denegada | [Descarga / acceso](https://github.com/github/github-mcp-server/releases) |
| [Context7](https://github.com/upstash/context7) | Consulta versiones y documentación pública de bibliotecas | Resolver una duda pública sin adjuntar código ni datos del cliente | [Descarga / acceso](https://github.com/upstash/context7) |
| [Ollama](https://github.com/ollama/ollama) | Motor local opcional para tareas de redacción con datos sintéticos | Comprobar un modelo aprobado con red y registros observados | [Descarga / acceso](https://ollama.com/download) |
| [OWASP AISVS](https://github.com/OWASP/AISVS) | Requisitos de verificación para sistemas que incorporan IA | Traducir un requisito de autorización de herramientas a prueba de aceptación | [Descarga / acceso](https://github.com/OWASP/AISVS) |
| [Plugins oficiales de Claude Code](https://github.com/anthropics/claude-plugins-official) | Catálogo de extensiones. Revisa los permisos de la entrada elegida | Inspeccionar manifiesto, dependencias y acciones de la versión fijada | [Descarga / acceso](https://github.com/anthropics/claude-plugins-official) |
| [Agent Skills](https://agentskills.io/specification) | Formato interoperable de SKILL.md y recursos adjuntos | Revisar metadatos de una skill local antes de habilitarla | [Descarga / acceso](https://github.com/agentskills/agentskills) |

<a id="directorio-f"></a>

### Marcos y asistencia

| Recurso | Uso | Primera comprobación | Enlace |
| --- | --- | --- | --- |
| [NIST CSF 2.0](https://www.nist.gov/cyberframework) | Marco de gobierno y resultados de seguridad | Asignar responsable y evidencia a cada función relevante | [Descarga / acceso](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf) |
| [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) | Perfil de respuesta a incidentes alineado con CSF 2.0 | Trazar triage, decisión de contención y recuperación | [Descarga / acceso](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-61r3.pdf) |
| [CIS Controls v8.1](https://www.cisecurity.org/controls/v8-1) | Salvaguardas e Implementation Groups | Usar IG1 como referencia de alcance inicial | [Descarga / acceso](https://www.cisecurity.org/controls/v8-1) |
| [MITRE ATT&CK Detections](https://attack.mitre.org/detectionstrategies/) | Estrategias defensivas, analíticas y fuentes | Vincular una hipótesis con telemetría y evidencia local | [Descarga / acceso](https://attack.mitre.org/resources/attack-data-and-tools/) |
| [MITRE D3FEND](https://d3fend.mitre.org/) | Taxonomía de contramedidas defensivas | Relacionar una decisión de control con su razón y alcance | [Descarga / acceso](https://d3fend.mitre.org/resources/) |
| [CISA CTEP](https://asprtracie.hhs.gov/technical-resources/resource/11044/cisa-tabletop-exercises-packages-cteps) | Material para ejercicios de mesa | Adaptar un guion con inyectores y registro de decisiones | [Descarga / acceso](https://asprtracie.hhs.gov/technical-resources/resource/11044/cisa-tabletop-exercises-packages-cteps) |
| [CISA KEV](https://github.com/cisagov/kev-data) | Catálogo de vulnerabilidades con explotación conocida | Asociar un CVE a activos propios y fecha de remediación | [Descarga / acceso](https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json) |
| [FIRST EPSS](https://www.first.org/epss/) | Probabilidad estimada de explotación de un CVE en 30 días | Congelar fecha de EPSS y explicar la prioridad contextual | [Descarga / acceso](https://api.first.org/data/v1/epss) |
| [FIRST CVSS v4.0](https://www.first.org/cvss/v4.0/specification-document) | Métrica de severidad técnica | Adjuntar vector y distinguir impacto técnico de riesgo de negocio | [Descarga / acceso](https://www.first.org/cvss/calculator/4.0) |

