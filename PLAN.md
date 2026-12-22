# Plan técnico y aceptación

## Programa CyberCorp Red

La [capa Red](docs/red/README.md) queda estructurada en fases 0–6 para evaluación ofensiva autorizada y genérica (apps, SaaS, IP, cloud, identidad, código, datos, IA y agentes). La Fase 0 deja plan, arquitectura, catálogo de 15 módulos, guardián de alcance, bitácora y pruebas sin ejecutar ataques. La Fase 1 añade el Motor mediado, evidencia e informes verificables, dos adaptadores de práctica y un laboratorio sintético en loopback. Las Fases 2 y 3 amplían la práctica en loopback con adaptadores de reconocimiento, web, API y ataque (validación, retest y limpieza), todavía sin red externa ni activos reales. Ver [plan Red](docs/red/PLAN.md).

## Programa CyberCorp 3

La [etapa de observación y laboratorios](docs/OBSERVACION.md) añade un corte privado independiente para P03 y P04, y cinco prácticas ejecutables para P06 y P09. La aceptación en infraestructura de destino sigue abierta hasta verificar las fuentes de cada sede y la recuperación en otra infraestructura. Los resultados de práctica se conservan por separado.

El [centro de operaciones](docs/CENTRO.md) amplía la práctica sin migrar las bases originales. La primera meta es repetir el ciclo en dos sedes, recuperar el diario y revisar cada caso con una persona independiente. Las etapas posteriores requieren completar el acta, documentar los recursos disponibles y demostrar aislamiento. Los siguientes plazos son objetivos de planificación a partir de la aprobación institucional.

| Programa | Disponible | Próxima entrega y condición de aceptación |
|---|---|---|
| P01 Gobierno | Acta, pausas y revisión local | Dirección y White documentan alcance, vigencia, suplencia, presupuesto y firmantes |
| P02 Infraestructura | Práctica local acotada | Plataforma acredita red dedicada, permisos, ausencia de rutas a producción y reconstrucción |
| P03 SOC | Panel y cola de casos | Blue concilia señales, duplicados y pérdida de fuente en índice de SIEM aislado |
| P04 Cinco perfiles | Motor de 16 controles | Responsables aportan exportaciones mínimas firmadas de web, IAM, datos, equipos y nube |
| P05 CI | Workflow para dos sistemas | Operación acredita ejecuciones por reloj y aviso de omisiones, separando acuses privados |
| P06 Laboratorios | Tres originales y 33 simulaciones | Verificar cada especialidad en infraestructura autorizada con datos sintéticos e instantáneas |
| P07 Herramientas | Directorio de recursos | Medir capacidad y licencias antes de instalar SIEM, telemetría y gestión de secretos |
| P08 Hallazgos | Cola, retest y cierre manual | Vincular titulares autenticados, vencimiento y excepciones al expediente |
| P09 Continuidad | Respaldo y recuperación SQLite | Aprobar RTO/RPO por servicio y medir recuperación completa en segunda sede |
| P10 Plataforma | Nueve vistas HTML locales | Pilotar PostgreSQL, autorización por organización, MFA y reversión conservando SQLite |
| P11 Agentes | 113 perfiles, consejo y consultas locales acotadas | Evaluar exactitud, latencia, sesgo y abstención por especialidad con revisión independiente |
| P12 Evidencias | Huellas encadenadas e informes | Validar custodia externa, retención y eliminación aprobada por clasificación |
| P13 Formación | Curso de 12 horas y cinco parejas | Instructor evalúa sesión consentida y contrasta decisiones entre parejas |
| P14 Entrega | Configuraciones e integración continua | Verificar el mismo artefacto en sedes con distintos límites y recuperar versión previa |
| P15 Honeycomb | Tres fachadas locales y nueve perfiles propuestos | Antes de alojar, aprobar cuenta y red independientes, contención, desconexión y costes |
| P16 Validación | 27 reglas y sus casos negativos | Sustituir muestras por evidencia autorizada de QA y mantener procedencia |
| P17 Mesa | Diez ejercicios entre identidades ficticias | White mide decisiones, falsos positivos y escalamiento en sesiones consentidas |
| P18 Inteligencia | Agrupación y recurrencias por corte | Contrastar falsas coincidencias y corroborar con señales saneadas e independientes |
| P19 Conocimiento | Historial consultable y referencias | Diseñar índice por organización, permisos por documento, expiración y recuperación evaluada |
| P20 Privacidad y costes | Contratos cerrados y presupuesto simulado | Finanzas y privacidad fijan topes reales, alertas de coste, conservación y baja |

### Secuencia de adopción

- Días 1–30. Completar P01, P02 y selección de P07. Registrar capacidad y condiciones de parada en el acta.
- Días 31–60. Integrar P03–P05 y validar P08 con ejercicios autorizados.
- Días 61–90. Ensayar P09, P12–P14 y medir las brechas del piloto.
- Meses 4–6. Evaluar el alojamiento de tres sensores y la cobertura de P06 y P16. Sin autorización o aislamiento demostrado se conserva el modo local.
- Meses 7–9. Evaluar P10, P11, P17 y P18. La repetición de una señal por sí sola no identifica un actor.
- Meses 10–12. Revisar P19 y P20 y decidir la ampliación regional con presupuesto y recuperación comprobados.

El detalle de controles, evidencia y referencias por laboratorio se genera en cada informe. Las prácticas de Windows, Linux, nube, multimedia y contenedores evalúan contratos sobre mediciones ficticias. Las credenciales, operaciones financieras, proveedores y servicios representados no se activan.

| Entrega | Resultado y criterio de salida | Estado |
|---|---|---|
| E1 · Fuentes | [Análisis trazable](docs/ANALISIS.md), [48 huellas](docs/inventario-original.json) y dos verificadores originales | Comprobada en local |
| E2 · Laboratorios | Flujo recuperable, detección por rondas, índice y cola, auditoría y corrección sobre copia | Comprobada en local |
| E3 · Integración | Acta, pausas, ventana, bitácora, casos, cobertura, interfaz y recuperación | [Prueba funcional aprobada](docs/TESTING.md). Revisión de estilo con observaciones |
| E4 · Adopción | Mandato y plataforma, infraestructura aislada, custodia y aceptación de personas | Pendiente de alcance organizacional |

## Qué falta para salir de la práctica local

1. Patrocinador y White eligen el servicio, objetivos, alcance, suplente, ventanas y presupuesto. Privacidad y responsables del servicio acuerdan acceso, conservación y qué evidencia puede salir de cada ambiente. Usar el [acta original](Material-de-Arranque.md).
2. Infraestructura prepara una red de práctica independiente y una VM de control con recolector y SIEM aprobado, otra de endpoint y un repositorio protegido de evidencias. Registrar recursos medidos, aislamiento, versiones, firma o huella, licencias, instantáneas y recuperación. El directorio de herramientas solo orienta la selección.
3. Blue mide salud y tiempos de identidad, endpoint y aplicación. En un índice exclusivo de prueba, contrasta el resultado del adaptador con los seis IDs y el duplicado. Demostrar alerta, permisos, errores de dependencia, acuse y recuperación. [Criterios detallados](docs/ANALISIS.md#del-ordenador-local-al-laboratorio-con-siem).
4. Dos personas ejercen roles diferenciados y comprueban triage, custodia y respuesta. El dueño de plataforma aporta la política efectiva para revisar H-02. El responsable de riesgo firma el retest o documenta la excepción con vencimiento. Ningún resultado de práctica sustituye estas decisiones.
5. Ejecutar el [curso y programa de 90 días](docs/CURSO.md) con responsables, costes y calendario acordados. Volver a medir cada ampliación antes de asignarle cobertura.

No se eligieron equipos físicos, proveedor ni licencias por defecto. Se preserva el [contrato local](PROJECT.md).

## ARTEX

Se incorpora [BaaRai/ARTEX](https://github.com/BaaRai/ARTEX) como referencia externa para P08 (hallazgos), P11 (coordinación) y P12 (evidencias). La comparación se limita al seguimiento de decisiones y su respaldo documental.

| Programa | Criterio para la revisión de expedientes |
|---|---|
| P08 | El revisor puede seguir un hallazgo desde el alias del activo y el control hasta el corte inicial, el retest y la decisión de cierre. |
| P11 | El expediente identifica autor, revisor, límites de la tarea y motivo de abstención o escalamiento. |
| P12 | La referencia a la evidencia conserva origen, versión y huella. El informe público usa datos ficticios y excluye tráfico en bruto, credenciales e identificadores reales. |

Para la revisión de mesa, elige un caso sintético del [centro](docs/CENTRO.md), contrasta sus tres cortes con la [ficha de hallazgo](Material-de-Arranque.md#ficha-de-hallazgo-y-retest) y registra las referencias faltantes como pendientes. El enlace no añade dependencias, conectores ni tareas automáticas.
