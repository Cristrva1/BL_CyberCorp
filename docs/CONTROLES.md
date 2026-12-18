# Controles de práctica

El [catálogo en Python](../centro/controles.py) reúne 27 reglas para las 13 unidades de la [hoja de cobertura](../Material-de-Arranque.md). Cada ficha identifica una regla, la evidencia necesaria y el laboratorio relacionado. Solo se evalúan eventos ficticios en memoria. Los indicadores de firma, aislamiento o aprobación proceden de la muestra. El ejercicio no verifica su procedencia, ni acredita el estado de sistemas reales.

## Repetir una evaluación

Desde la raíz con Python 3.11 o superior, sin paquetes adicionales, ejecuta las pruebas y consulta el catálogo.

```powershell
python -B -m unittest tests.test_centro_controles -v
python -B -c "from centro.controles import catalogo; [print(c['id'], c['nombre'], c['unidad'], c['lab'], c['control'], c['evidencia']) for c in catalogo()]"
```

En Python, compara el balance de una operación en centavos. La muestra inicial distribuye 500 entre consumo, devolución y saldo. Subir la devolución en 50 sin corregir el saldo deja 550 contabilizados.

```python
from centro.controles import evaluar, muestra

original = muestra("CT-16", "normal")
desajuste = original | {"devuelto": 300}
corregido = desajuste | {"saldo": 0}
assert evaluar("CT-16", original)["estado"] == "cumple"
assert evaluar("CT-16", desajuste)["estado"] == "desviacion"
assert evaluar("CT-16", corregido)["estado"] == "cumple"
assert evaluar("CT-16", muestra("CT-16", "sin_datos"))["estado"] == "sin_datos"
```

## Contrato y límites

- `catalogo()` devuelve copias con los campos `id`, `nombre`, `unidad`, `lab`, `control` y `evidencia`. Los identificadores van de `CT-01` a `CT-27`.
- `muestra(id, modo)` devuelve un diccionario nuevo. `normal` define los campos y tipos de la regla. `incidente` modifica una observación y `sin_datos` la omite. Un identificador o modo desconocido genera `ValueError`.
- `evaluar(id, datos)` devuelve `estado` y `motivo`. Una regla satisfecha produce `cumple` y una contradicción produce `desviacion`. Un evento incompleto, con campos extra o mal tipado produce `sin_datos`. El motivo omite los valores de entrada. La falta de evidencia deja pendiente la revisión.
- Se admiten booleanos, enteros de 0 a 2⁶³ − 1 y alias imprimibles de 1 a 64 caracteres sin espacios en los extremos. No hay conversiones. Cada evento aporta su propio límite o referencia cuando corresponde. Usa solo alias ficticios y cantidades de práctica.
- Evalúa una sola observación o agregado de la misma ventana, identidad y ámbito. La regla presupone esa correlación y la integridad de los datos de referencia. Para repetir una revisión conserva por separado la versión, la evidencia inicial y la decisión del responsable en la ficha de hallazgo.
