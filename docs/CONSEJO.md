# Consejo departamental de práctica

El [consejo](../centro/consejo.py) recibe únicamente dictámenes de [equipo.coordinar](EQUIPO.md). Los 113 puestos trabajan sobre estados ya clasificados. El producto de cada puesto es un resumen de cobertura, una referencia prioritaria para su función y una entrega a su supervisor. Los resultados describen el ejercicio. Por ejemplo, el puesto de copias prioriza CT-23 e IS-07 para revisar continuidad. Una clasificación favorable de esas tareas no acredita que se haya restaurado un respaldo.

## Cómo seguir la cola

1. El motor valida identificadores únicos, orden, autor, revisor, decisión y traza antes de invocar un adaptador. Compara los resultados con el reparto de primera línea. Los extractos con datos desconocidos de control, revisión ausente en un acuerdo o sensor propuesto se rechazan con `ValueError`. Los campos descriptivos del origen se descartan. Esta comprobación de coherencia no autentica la fuente.
2. Cada rol recibe referencias propias del catálogo y de la tabla `_FOCOS`. La segunda lectura incluye los puestos sin asignación de primera línea. La práctica vigente comprende 27 controles, diez mesas y tres sensores. Los nueve sensores propuestos quedan fuera. El analista geográfico, por ejemplo, puede revisar la cobertura de los sensores disponibles, sin inferir ubicaciones de un dictamen.
3. Cada supervisor espera a todos sus subordinados directos. La cola se ordena por dependencias antes de procesar el primer puesto. Un ciclo impide deliberar. Los resúmenes suben una sola vez por rama y las referencias repetidas cuentan una vez en el resumen de cada puesto.
4. Cada `encargo` indica el objetivo de la función, una referencia y su criterio de selección. Primero se atienden desviaciones confirmadas, luego expedientes pendientes y finalmente controles propios. Para desempatar se usa el identificador en orden ascendente.
5. La `traza` conserva recepción, actividad permitida, estado, decisión y destinatario lógico. Las tres raíces CEO, auditor y White remiten su propuesta a revisión humana pendiente. El programa no emite mensajes, firma, aprueba, ejecuta cambios ni registra decisiones humanas.

## Lectura de la evidencia

| Campo | Significado |
| --- | --- |
| `refs`, `total` | Referencias únicas del puesto y su rama |
| `cubiertas` | Tareas con dictamen completo, incluidas desviaciones confirmadas |
| `desviaciones`, `fallos` | Fallos observados, incluso pendientes de revisión |
| `pendientes`, `abstenciones` | Referencias ausentes, sin datos, fuera de presupuesto o sin acuerdo |
| `ausentes` | Subconjunto de pendientes que no llegó en el lote |

Siempre se cumple `cubiertas + abstenciones == total`. Los fallos pueden coincidir con pendientes. Un estado `desviacion` prevalece sobre `sin_datos`. Sin fallos, una referencia pendiente basta para impedir `cumple`. Para puestos A2 y A3, un fallo confirmado da lugar a `escalar`. Sin fallo confirmado se usa `abstenerse` ante lagunas y `registrar` solamente con cobertura completa. A0 observa y A1 clasifica. Ambos remiten evidencia sin emitir propuesta, por lo que su decisión es siempre `abstenerse`. Esto no elimina la evidencia que recibió el supervisor.

## Muestra opcional

`deliberar(tareas)` aplica las reglas en memoria. `deliberar(tareas, rol="ciso", modelo=adaptador)` añade una muestra de una tarea propia con revisión completa. Tiene preferencia una desviación. Sin evidencia revisable se devuelve `sin_evidencia` sin consumir consultas. Ambos argumentos son necesarios para activar esta opción. Los dos participantes deben tener permiso de propuesta, ser distintos y pertenecer al catálogo. Las raíces con supervisor humano quedan excluidas de la consulta.

Se aplica el [contrato del equipo](EQUIPO.md) en dos turnos lógicamente separados. El supervisor no recibe el voto del autor. Ambos deben reproducir la regla. Se registra `coincide` o `discrepancia` en `muestra.resultado`. Una excepción, respuesta inválida o desacuerdo obliga al puesto a abstenerse y deja la referencia pendiente en toda la rama ascendente. Las ramas independientes conservan sus resultados. El adaptador es responsable del aislamiento real y de limitar tiempo, bytes y coste. La muestra comprueba consistencia sobre un caso y no mide la competencia profesional del puesto.

## Reproducción sin modelo

```powershell
python -B -m unittest tests.test_consejo tests.test_centro_equipo -v
```

Las pruebas sintéticas usan dobles locales. Con las 40 tareas de referencia conformes se esperan 113 estados favorables, 83 registros y 30 abstenciones por permisos. Con solo tres sensores conformes, ocho puestos tienen cobertura completa y 105 quedan sin datos suficientes. Con un único dictamen revisado de 40 desviaciones, el CEO recibe 40 fallos observados, uno cubierto y 39 pendientes. Las pruebas también verifican independencia de ramas, errores del adaptador, presupuesto, orden, trazabilidad y rechazo de revisiones improcedentes.
