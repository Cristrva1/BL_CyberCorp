# Comparar cortes de Honeycomb

Blue puede revisar qué señales reaparecen y en qué cortes perdió cobertura. El cálculo de [tendencias](../centro/tendencias.py) usa los cortes verificados que entrega el diario de una sola sede y origen. Funciona en memoria, sin consultar redes, modelos ni archivos. El resultado se limita a la selección recibida.

## Leer la serie

La posición de cada dato corresponde a un corte de `serie`, ordenado por su número `n`. Las acciones de pausa, reanudación y cierre también ocupan números en el diario. Por eso un salto en la numeración puede ser normal. Las claves repetidas, los números fuera de orden y las mezclas de sedes u orígenes se rechazan.

| Origen | Cómo leer el tiempo |
|---|---|
| Simulación | Compara ejercicios por número de corte. Los guiones reutilizan la misma hora ficticia. |
| Loopback | Compara ensayos de la PC. Pueden compartir hora y durar tiempos distintos. |
| Agregados | Cada corte indica la primera y última hora UTC del lote, ambas incluidas. Se rechazan solapamientos. |

El campo `horas` cuenta los intervalos horarios esperados dentro del lote. Un ensayo de pocos segundos puede ocupar un intervalo. Ten en cuenta esta diferencia al comparar volúmenes. El informe no calcula tasas por hora.

Con cobertura completa, `total` mide solicitudes y `coste` mide unidades simuladas. El cero indica ausencia de actividad declarada por sensores sanos. Las series de `familias` y `regiones` usan el mismo orden y solo incluyen categorías observadas al menos una vez.

Si falta una fuente, la salud está degradada o hay una interrupción interna, el total, el coste y las dimensiones del corte se muestran como `null`. Los campos `observado` y `coste_observado` conservan las cantidades parciales. Sin lecturas también quedan en `null`. La lista `excedidos` identifica los cortes cuyo coste observado supera su propio límite. Una medición parcial por debajo del límite deja el cumplimiento sin acreditar.

Cada entrada en `lagunas` distingue cobertura ausente, parcial u horas entre ventanas importadas. Solo el último caso permite cuantificar horas sin ventana. Una pausa por presupuesto puede conservar cobertura completa.

## Interpretar una recurrencia

Se agrupan las familias marcadas para revisión en [Honeycomb](HONEYCOMB.md) por región declarada. Se requieren dos cortes distintos. Diez horas de un mismo corte cuentan una vez. Las visitas ordinarias quedan en la serie. La lista `numeros` permite recuperar los cortes de cada coincidencia.

La confianza en la coincidencia es media si los agregados importados tienen región conocida, corroboración entre sensores en todos sus grupos y ninguna pausa en los cortes implicados ni laguna entre ellos. En los demás casos es baja y se indican los motivos. Una región desconocida reúne observaciones sin ubicación. Ninguna confianza autentica la fuente ni identifica una campaña, un ataque o una persona.

## Repetir la comprobación

Ejecuta `python -B -m unittest tests.test_tendencias -v` desde la raíz. El caso con incidente, pérdida de datos, práctica normal e incidente produce totales de 96, `null`, 6 y 96. La familia de accesos denegados aparece en dos cortes con confianza baja. Al revisar OBS-01, registra los números, el origen, la ventana, las lagunas y el presupuesto de cada corte antes de decidir qué repetir.
