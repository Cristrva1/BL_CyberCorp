# Mesa DET-IAM-01 y revisión de fuente

Práctica supervisada para los dos clientes ficticios del kit. Se trabaja con archivos locales y Python 3.11 o posterior, sin conectores. La persona que facilita (White) conserva la clave y comparte con Blue únicamente la entrega de cada ronda. Si aparecen datos reales, se pierde la fuente o hay dudas de alcance, White pausa la mesa y conserva el expediente.

## Conducir la mesa

1. White fija el objetivo, los alias de los participantes, el contacto de pausa y la ventana. Sigue el [guion](../operacion/laboratorio/Guion.md). Mantén el repositorio bajo custodia de White durante una evaluación sin clave.
2. Blue compara el ambiente, cliente, ticket, cuenta, rol, estado y ventana. La vigencia incluye el inicio y excluye el fin. Documenta una elección por ID nuevo entre `alerta`, `registro` y `revision_manual`. Conserva las señales que vuelvan a llegar para poder comparar su contenido.
3. Usa diez minutos por ronda. Primero contrasta dos cambios de rol. Después distingue intentos fallidos, indisponibilidad y roles ordinarios. Por último contrasta los clientes ficticios y revisa el recuento. Registra el caso prioritario, la evidencia, la severidad propuesta, la decisión y la recuperación.
4. Al cierre, compara decisiones por ID y revisa cada diferencia. White asigna un responsable y fecha de repetición a las brechas abiertas. El retest automático cambia solo la hora de E-02 al fin de la vigencia y repite todas las señales. Este ensayo cubre la lógica local. La ingestión y el triage en un SIEM requieren una verificación propia.

## Contrato para integración

- `cyber.purple.ronda(numero)` acepta un entero de 1 a 3 y devuelve `eventos`, `tickets` y `consigna`. Cada invocación lee las señales originales. La tercera conserva la copia exacta de la primera señal.
- `cyber.purple.ejecutar(respuestas)` recibe un diccionario por `event_id`. Con entradas parciales cuenta las omisiones como errores. Las claves y clases desconocidas generan `ValueError`. Con `{}` produce una demostración con `aciertos` nulo. El informe de cierre contiene la clave. Reservarlo para White hasta completar el ejercicio.
- `cyber.auditoria.ejecutar()` comprueba el [ejemplo original](../agentes/ejemplo/informe.json) con el [validador](../agentes/validar_revision.py). Lee los perfiles como texto, compara nombres, descripciones, instrucciones y la lista de herramientas permitidas de Claude. El despacho reproduce los roles declarados en la copia. La aplicación no ejecuta agentes ni código de la instantánea.

Ambos informes tienen `resumen`, `pruebas` y `detalle`. Cada prueba expresa `unidad`, `nombre`, `esperado`, `observado` y `ok`. En Purple, IAM-01 contrasta el motor con la clave del kit. OBS-01 comprueba deduplicación y clasificaciones de Blue. En `detalle.clasificaciones`, `observado` viene del motor y `respuesta` del operador. La recolección de tiempos y decisiones corresponde al expediente de la aplicación.

## Interpretar la auditoría

| Unidad del ejemplo | Material | Qué demuestra la comprobación |
| --- | --- | --- |
| U-01 | DATA-01 | H-01 identifica la ausencia de máscara en la configuración ficticia. Revisar el retest que conserva el identificador de solicitud. |
| U-02 | CLD-01 | H-02 queda pendiente hasta conocer la política efectiva heredada. |
| U-03 | DEP-01 | El alcance excluye el inventario de dependencias. |
| Perfiles | AI-01 | Equivalencia declarativa de once pares. Los permisos efectivos dependen del entorno de cada cliente. |

El detalle mantiene `revision`, `cobertura`, `decisiones`, `despacho`, `hallazgos` con extractos y líneas, y `perfiles`. Una prueba satisfactoria sobre un pendiente o una exclusión significa que se conservó ese estado. El dictamen humano y la aceptación del riesgo quedan separados.

Los mapas `sha256` identifican los bytes originales leídos en cada práctica. Antes de mostrar contenido se verifica una huella adicional por conjunto, ordenando las rutas relativas y concatenando ruta, byte nulo, texto UTF-8 con CRLF convertido a LF y byte nulo por archivo. Si la edición difiere, detener la práctica y cotejar la copia con el inventario autorizado.

## Reproducir desde la raíz

```powershell
python -B operacion/laboratorio/verificar_ejercicio.py
python -B agentes/validar_revision.py agentes/ejemplo/informe.json
python -B -m unittest discover -s tests -p test_purple.py -v
python -B -m unittest discover -s tests -p test_auditoria.py -v
```
