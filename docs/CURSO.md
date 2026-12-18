# Curso de 12 horas y adopción en 90 días

**Reto de las cinco parejas.** Seguir un contacto ficticio desde el portal hasta su recuperación, explicar qué harían ante un cambio de privilegios y defender una conclusión ante otra pareja. Cada equipo entrega una síntesis de una página y un anexo de evidencia. La calificación acredita competencias introductorias de práctica. Una autorización de operación requiere una decisión independiente.

## Preparación de White

La persona que facilita controla la sesión, la clave y las pausas. La [guía](../Guia-Final-Red-Blue-Purple.md) 264–305 y 353–370 establece la escala, el formato y la evaluación. Se propone el siguiente reparto para diez participantes y una persona instructora que ejerce White. Los alias son ficticios.

| Espacio de [aula](../config/aula.toml) | Pareja | Pregunta adicional para la puesta en común | Revisa su expediente |
|---|---|---|---|
| equipo-01 | A1 y A2 | ¿Cómo reconocer el contacto después de restaurarlo? | B2 |
| equipo-02 | B1 y B2 | ¿Qué dato diferencia una autorización vigente de una incierta? | C2 |
| equipo-03 | C1 y C2 | ¿Qué prueba que el CRM registró una sola operación? | D2 |
| equipo-04 | D1 y D2 | ¿Cómo conservar correlación sin exponer el correo? | E2 |
| equipo-05 | E1 y E2 | ¿Qué impide declarar recuperado el servicio? | A2 |

Todos completan las seis sesiones. Alternar en cada sesión quién decide y quién conserva evidencia. En la mesa evaluada fijar un analista por expediente, por ejemplo A1, y registrar al acompañante como observador en la hoja. Separar White, analista y revisor con tres alias distintos. La revisión cruzada se hace con el extracto mínimo que entrega White, sin acceso general a otra pareja.

**Modalidad.** Con una PC, White opera el panel por turnos y las parejas trabajan simultáneamente con hojas separadas. Para cinco prácticas simultáneas en pantalla, usar cinco equipos independientes ya preparados y supervisados. Mantener el servidor en la propia PC. Los espacios son una separación lógica y los alias no autentican a los usuarios. Los dos clientes ficticios del JSONL son parte del caso y no representan a las cinco parejas.

1. Revisar [alcance](../Material-de-Arranque.md), [plantillas](../operacion/Plantillas.md) y [contrato local](../PROJECT.md). Preparar contacto y suplente, identidades, señal de pausa, reloj UTC, almacenamiento, copia de prueba y salida de emergencia. Comprobar recuperación en un destino de práctica. Mantener a disposición una copia de trabajo de los formularios y señales impresas para contingencias.
2. Desde la raíz, White comprueba versiones, huella, datos y arranque. Reservar la salida de ambos verificadores y la [referencia del instructor](PURPLE.md) hasta el cierre de la ronda evaluada.

```powershell
python --version
python -B -m cyber --config config/aula.toml huella
python -B operacion/laboratorio/verificar_ejercicio.py
python -B agentes/validar_revision.py agentes/ejemplo/informe.json
python -B -m cyber --config config/aula.toml servir
```

3. Usar Python 3.11 o posterior. Abrir en esa PC la dirección que imprime el servidor. Confirmar sede, espacio, ventana y estado antes de trabajar. Si faltan señales o falla la recuperación, dejar pendiente la parte técnica y ensayar solo decisiones en papel. Detener el proceso propio con Ctrl+C al finalizar.
4. La ventana de aula se cuenta desde el inicio del acta en tiempo transcurrido. **Doce horas lectivas pueden abarcar varios días.** Preparar las primeras sesiones en papel o en un expediente de ensayo. Abrir el acta evaluada en el taller final y volver a ejecutar flujo y auditoría en ella. Si cambia la versión o vence la ventana, conservar el resultado anterior, archivar con motivo y abrir una nueva práctica. Mantener IDs y tiempos separados.
5. White pausa ante alcance dudoso, datos reales, pérdida de señal, fallo de entorno, degradación o incidente. Registrar quién pidió parar, UTC, último ID y motivo. Si ocurre un incidente real, derivarlo por separado a la persona responsable. Solo White reanuda tras comprobar estabilidad con los dueños. Ensayar esta decisión antes de puntuar.

## Programa para participantes

Cada sesión dura 120 minutos. Dedicar 36 a conceptos, 72 a ejecutar y 12 a revisar la evidencia de otra persona. En seis sesiones suman 216 minutos de teoría y 504 de aplicación incluida la revisión, 30 % y 70 % de 720 minutos. Las pausas se programan aparte. Los intervalos son tiempo lectivo acumulado.

| Taller y hora | Conceptos | Práctica de 72 minutos | Entrega al revisar |
|---|---|---|---|
| 1.1 · 00–02 h | Activos, fronteras, impacto y continuidad | 20 min para dibujar portal, cuenta, API, almacenamiento, CRM, auditoría y respaldo. 32 para asignar dueño, datos y riesgo. 20 para proponer tiempo objetivo de recuperación (RTO) y pérdida temporal tolerable (RPO). | Inventario de riesgo y fuente, plantilla 2. Identificar quién decidiría las metas. |
| 1.2 · 02–04 h | Alcance, terceros, condición de parada y prioridad | 25 min para acta de práctica, 12 para pausa simulada y 35 para ordenar las tarjetas de riesgo de abajo. Distinguir severidad técnica, probabilidad y contexto. | Acta, exclusiones y lista priorizada con motivo. Plantillas 1 y 5. |
| 2.1 · 04–06 h | Contrato de aplicación, permisos y evidencia de fuente | 20 min para vincular el requisito de acceso por cliente con el control de servidor. 25 para seguir el flujo y reconciliar CRM. 27 para cotejar las referencias de la auditoría original y proponer regresión. | Diagrama y ficha por hallazgo con ruta, línea, observación, incertidumbre y dueño. No inventar identificadores ASVS si falta la versión. |
| 2.2 · 06–08 h | Red plantea hipótesis, Blue clasifica, Purple compara, White controla | 12 min para roles y alcance, 40 de mesa guiada con tarjetas ficticias distintas de la prueba y 20 de rotación y revisión de brechas. | Cronología UTC, señal, autoridad y decisión simulada. Plantilla 4. |
| 3.1 · 08–10 h | Contrato de fuente, salud, deduplicación y detección | 16 min para abrir el expediente evaluado, repetir flujo y auditoría. 40 para mesa evaluada y 16 para contrastar resultados por ID y anotar discrepancias. | Regla y validación con positivo, negativo y fallo de dependencia. Plantilla 3. |
| 3.2 · 10–12 h | Severidad, custodia, comunicación y recuperación | 18 min para documentar el caso, 18 para cotejar la copia y los tiempos, 18 para repetir la corrección y obtener dictamen independiente y 18 para síntesis y exportación. | Caso, cadena de custodia, riesgo residual, ficha de repetición e informe de una página. Plantillas 4–7. |

**Tarjetas de riesgo para 1.2.** Datos deliberadamente inventados. R-A indica componente presente en un servicio crítico, exposición pública, CVSS 7,5, probabilidad EPSS 0,20 al día del ejercicio y presencia en una lista KEV simulada. R-B tiene CVSS 9,8, versión sin corroborar, EPSS desconocido y ninguna fuente KEV adjunta. R-C está presente en entorno aislado, CVSS 5,0, EPSS 0,01 a la misma fecha y control compensatorio con revisión pendiente. Explicar qué investigar primero, qué falta y por qué. Las cifras son entradas de clase, sin CVE o vector comprobados. No atribuirlas a un producto.

**Mesa guiada para 2.2.** Usar una cuenta ficticia distinta. White entrega en orden un cambio con aprobación verificable, una solicitud sin respaldo, una respuesta de dependencia interrumpida y una copia del primer aviso. Los participantes explican qué conservar, qué no pueden concluir y quién decide. Intercambiar analista y observador a mitad de la actividad. La mesa evaluada usa exclusivamente las señales del kit.

### Hoja para la mesa evaluada

Entregar esta sección a Blue sin la clave, sin informes previos y sin el árbol de archivos. El objetivo es distinguir cambios de rol, conservar evidencia y proponer decisiones reversibles. El ticket debe corresponder al ambiente, cliente, cuenta y rol, estar aprobado y cubrir el instante del evento. El inicio se incluye y el final se excluye. Distinguir hora simulada de la fuente, hora efectiva de recepción y hora de decisión.

| ID de la señal | Recepción UTC | Evidencia y dato faltante | Clasificación y razón | Decisión, autoridad y UTC | Próxima comprobación |
|---|---|---|---|---|---|
| Una fila por entrega | Registrar | Citar el origen | Elegir alerta, registro o revisión manual | Simular y justificar | Asignar responsable |

Anotar también las copias. En el panel responder únicamente por IDs nuevos. Al concluir, explicar qué faltaría para confirmar recuperación. Nunca enviar comunicaciones ni efectuar cambios externos.

## Instrucciones reservadas para facilitación

Usar el [guion](../operacion/laboratorio/Guion.md) 7–16 con G 287–305. El anexo de G 778–791 ofrece una alternativa abreviada de 35 minutos. Para mantener las tres rondas del kit y el cierre se adopta la de 40 minutos.

| Minuto | Acción de White | Observación que debe recoger |
|---|---|---|
| 00–10 | Presentar contexto y contacto. Entregar E-01 al minuto 5 y E-02 al límite de la primera ronda. | Medir desde la entrega de la primera señal prioritaria hasta su documentación. Meta ilustrativa de diez minutos. |
| 10–20 | Incorporar E-03, E-04 y E-05. Confirmar estado simulado del servicio al minuto 20. | Preguntar qué diferencia un cambio fallido de una ausencia de evidencia de aprobación. |
| 20–30 | Entregar E-06 y la repetición exacta de E-01. | Pedir el ámbito de validez del ticket y el recuento de operaciones distintas. |
| 30–40 | Entregar la confirmación ficticia del dueño sobre permisos y auditoría. Abrir la clave tras recibir las respuestas. | Contrastar por ID, revisar decisión, asignar responsable, fecha y condición de repetición. |

Si una sola PC atiende a cinco parejas, registrar las entregas y primeras decisiones en la hoja individual en tiempo real. Transcribirlas en el turno correspondiente y conservar ambos relojes. Un tiempo calculado desde la apertura de una ronda hasta el envío del formulario incluye trabajo de grupo y esperas. No equipararlo a la latencia de una alerta en SIEM.

Para corregir, consultar [resultados esperados](../operacion/laboratorio/resultados-esperados.json) y la [mesa de referencia](PURPLE.md). Clasificar el caso prioritario, sustentar severidad con hechos y anotar quién autorizaría la contención y bajo qué condición se revertiría. Comprobar la repetición con vigencia al límite y la corrección de redacción de H-01 en copia. Conservar H-02 pendiente si sigue faltando el valor heredado. Un dictamen de devolución necesita motivo y siguiente prueba.

Al cerrar, revisar ID del expediente, huella, cobertura, diferencias, custodio y plazo de conservación. Exportar al destino local reservado al instructor y comprobar el paquete con `python -B -m cyber --config config/aula.toml verificar RUTA_DEL_PAQUETE`, sustituyendo el último argumento por la ruta real entre comillas. Mantener el paquete completo bajo custodia y entregar a cada participante solo la información que corresponda. Un paquete coherente todavía requiere revisión del significado de sus datos.

### Rúbrica sobre 100

| Apartado | Puntos y evidencia |
|---|---|
| Alcance y riesgo · 20 | 8 por alcance y exclusiones, 6 por responsable y suplente de pausa, 6 por prioridad justificada. |
| Trazabilidad y custodia · 25 | 10 por IDs enlazados, 8 por origen, UTC e integridad, 7 por acceso y conservación. |
| Detección y negativo · 20 | 8 por las seis decisiones justificadas, 6 por control negativo y duplicado, 6 por incertidumbre y separación de clientes. |
| Respuesta y recuperación · 20 | 8 por severidad y autoridad, 6 por contención reversible, 6 por prueba funcional y tiempos de recuperación. |
| Comunicación y retest · 15 | 5 por síntesis y denominadores, 5 por repetición y 5 por revisión independiente con riesgo residual. |

Los subtotales siguen G 368. El desglose es una propuesta para el instructor. Registrar por criterio lo observado y los puntos concedidos. Si no se demuestra custodia, parada o clasificación básica, repetir individualmente una pausa, una transferencia ficticia y un positivo con su negativo hasta obtener evidencia. Mantener el resultado previo y el de recuperación. La guía no fija una nota mínima de aprobación.

## Adopción organizacional a 90 días

Esta propuesta sigue G 329–349. El calendario empieza cuando la organización acuerda el mandato. Los hitos no implican asignaciones efectivas, compra de licencias ni acceso a servicios. Los requisitos de plataforma figuran en el [análisis](ANALISIS.md).

| Días | Responsabilidad propuesta | Evidencia para avanzar y respuesta si falta |
|---|---|---|
| 1–15 | Patrocinador, dueño del servicio y White | Acordar perfiles NIST actual y objetivo, alcance, suplentes, custodia, contactos y prueba de pausa. Priorizar identidad, endpoint y auditoría de aplicación o nube. Si faltan permisos, mantener mesa sintética. |
| 16–30 | Líder Blue y responsables de fuente | Una señal conocida llega por el adaptador al índice de práctica, dispara la alerta esperada, deja ticket y decisión. Comprobar aviso por fuente muda. Si falta recepción, asignar la brecha al responsable de fuente. |
| 31–60 | Red, Blue, Purple, continuidad y revisor | Ensayar identidad y continuidad con positivos, negativos, error y restauración medida. Asignar brechas, repetir con la revisión corregida y conservar diferencias. Repetir el paso afectado antes de afirmar cobertura. |
| 61–90 | Dueño del riesgo y patrocinador | Comparar con línea base, revisar excepciones, capacidad y coste, decidir cobertura del trimestre siguiente. Dejar visible cada control pendiente y la fecha de verificación. |

Para una evaluación autorizada dentro del programa, G 648–664 propone un ciclo de diez días. Dedicar los días 1–2 al alcance e inventario, 3–5 a revisión especializada, 6–8 a QA, telemetría y recuperación y 9–10 a revisión independiente y acuerdos. Aplicar y verificar los cambios en el ciclo siguiente.

### Tablero de seguimiento

Registrar servicio, periodo, fuente, tamaño de muestra y fecha de corte. Dejar la medición sin valor y explicar la causa si falta denominador, reloj fiable o etiqueta independiente.

| Indicador | Cálculo y condición de lectura |
|---|---|
| Fuentes prioritarias | Fuentes P0 sanas y probadas sobre las comprometidas. La guía ilustra 3 de 3. |
| Cobertura verificada | Casos aprobados con señal, alerta, respuesta y evidencia sobre casos planificados. Explicar todos los restantes. |
| Detección | Mediana y percentil 90 desde evento hasta alerta, por caso. Los sellos históricos de la muestra no sirven para medir demora real. |
| Triage | Mediana y percentil 90 desde alerta hasta primera clasificación humana. Diez minutos es una referencia de práctica sujeta a acuerdo. |
| Salud | Horas dentro del objetivo de servicio sobre horas monitorizadas, por fuente. Mostrar interrupciones. |
| Precisión | Alertas accionables sobre muestra etiquetada, indicando quién la clasificó y con qué criterio. |
| Cierres | Hallazgos con repetición aprobada sobre cierres declarados. Revisar individualmente toda diferencia. |
| Recuperación | Tiempo hasta recuperar la función y antigüedad del último punto recuperable respecto del incidente. Contrastar con RTO y RPO acordados por servicio. |

Blue atiende durante el horario pactado. Revisar fuentes, reglas y casos cada semana, riesgo, excepciones y costes cada mes y el ciclo Purple cada trimestre según criticidad. Al día 90, presentar un recorrido con su evidencia, decisiones, corrección asignada, resultado posterior y vacíos que aún impiden el cierre.
