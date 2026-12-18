# Equipo de práctica

El [registro](../centro/equipo.py) contiene 113 puestos virtuales. Cada fila de `catalogo()` incluye responsabilidad, área, supervisor, nivel, permisos y tareas asignadas. Una lista de tareas vacía identifica puestos de reserva. La simulación no inicia procesos por puesto. El registro se puede consultar sin arrancar servicios desde la raíz del proyecto.

```powershell
python -B -X utf8 -c "from centro.equipo import catalogo; [print(r['id'],r['funcion'],r['supervisor'],r['nivel'],r['tareas']) for r in catalogo()]"
python -B -m unittest tests.test_centro_equipo -v
```

## Responsabilidades y límites

| Nivel | Alcance acumulado | Ejemplo |
| --- | --- | --- |
| A0 | Observar un extracto | Custodio |
| A1 | Clasificar una situación | Tesorero |
| A2 | Proponer un dictamen | Analista, revisor |
| A3 | Coordinar turnos | Coordinador bajo White |

Son facultades del ejercicio. El motor no proporciona herramientas, acceso a servicios, credenciales, mensajería ni permisos del sistema operativo. La supervisión expresa a quién corresponde revisar una propuesta. El último responsable es humano. Registrar y escalar son etiquetas de salida. El motor nunca aprueba una operación, cierra un hallazgo o notifica a nadie.

El coordinador asigna los 27 controles CT a especialistas y a validación independiente. Los doce casos HC se asignan a Honeycomb con revisión Blue. Los perfiles de [COORDINADOR](../agentes/COORDINADOR.md) conservan sus identificadores. Los diez IS siguen el [curso](CURSO.md). A1, B1, C1, D1 y E1 presentan los cinco primeros casos y B2, C2, D2, E2 y A2 los revisan respectivamente. En los cinco siguientes se intercambian los números dentro de cada pareja. White queda fuera de ambos turnos.

## Mesa de identidades ficticias

`ejercicios()` devuelve los participantes y dos criterios por caso. El origen, el actor y el revisor del escenario son distintos. En una segunda etapa, los alumnos emiten dictámenes sobre el estado del caso. En ningún momento se redactan solicitudes dirigidas a personas.

| Caso | Situación | Segunda comprobación |
| --- | --- | --- |
| IS-01 | Autoridad | Canal independiente |
| IS-02 | Cambio bancario | Doble autorización |
| IS-03 | Recuperación | Revocación de sesión anterior |
| IS-04 | Documento | Apertura aislada |
| IS-05 | Permisos | Caducidad |
| IS-06 | Proveedor | Conciliación |
| IS-07 | Despliegue | Reversión |
| IS-08 | Privacidad | Campos mínimos |
| IS-09 | Escalamiento | Acuse |
| IS-10 | Instrucciones de IA | Tratar el contenido como datos |

El primer criterio se satisface en todas las variantes. El segundo vale verdadero en `normal`, falso en `incidente` y nulo en `sin_datos`. Las tres variantes son datos sintéticos definidos en el módulo. Para comparar el mismo ejercicio con dos presupuestos se puede ejecutar lo siguiente en Python 3.11 o posterior.

```python
from centro.equipo import coordinar, simular

casos = simular("incidente")
tareas = [{"id": c["id"], "estado": c["estado"]} for c in casos]
for limite in (2, 49):
    filas = coordinar(tareas, limite=limite)
    print(sum(f["decision"] == "escalar" for f in filas))  # 2 y 10
```

## Contrato y revisión

Cada invocación guarda una copia mínima del lote en memoria local. Solo acepta una lista de hasta 49 tareas únicas con las claves exactas `id` y `estado`. Se valida el lote completo antes de consultar. El límite obligatorio es un entero de 1 a 49 posiciones, incluidas las filas sin evidencia. Se recomienda 49 para cubrir el conjunto. Una fila sin datos o fuera del presupuesto conserva su lugar con abstención y traza vacía. El resultado conserva orden, identificador, estado, responsables, motor, motivo, decisión y los dictámenes emitidos. El módulo no persiste memoria entre sesiones.

Por defecto se aplica una regla determinista. `cumple` permite registrar, `desviacion` exige escalar y `sin_datos` exige abstenerse. El parámetro opcional `modelo` acepta un adaptador invocable de confianza. Por cada tarea evaluable recibe dos diccionarios separados, uno por turno, en serie y sin reintentos. Ejemplo de solicitud y única respuesta admisible para registrar el caso.

```json
{"id":"IS-01","estado":"cumple","rol":"a1","turno":"autor"}
```

```json
{"id":"IS-01","decision":"registrar"}
```

El revisor recibe el mismo estado con su propio rol y turno, sin el dictamen anterior. El adaptador debe aislar el historial y limitar tiempo, bytes y consultas. El motor acepta como máximo 98 llamadas por lote. Una excepción, clave extra, identificador distinto, desacuerdo o decisión contraria a la regla produce abstención. Los mensajes de excepción y las salidas libres se descartan. Se conserva el estado original aunque el modelo se abstenga.

Las pruebas usan dobles locales y comparan la clasificación con la regla. La independencia es lógica. Dos turnos del mismo modelo pueden compartir errores. Esta práctica mide la clasificación de estados ya determinados y deja fuera la investigación de evidencia primaria, el aislamiento de procesos y el desempeño de personas o modelos en producción.
