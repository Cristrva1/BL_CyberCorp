# Evidencia de la edición local

Fecha de prueba del equipo, 17 de diciembre de 2026. Windows, Python 3.14.6, SQLite 3.50.4. El artefacto funcional SHA-256 es `0447643aa934ee1f25bd1b8a23d9f34cd4c0bdad889e0ed59eb572f786752ba0`. Se calcula sobre el manifiesto de los 48 archivos de referencia, archivos Python de cyber y recursos de web. El arranque coteja cada original. La configuración, documentación y evidencia no forman parte de esta huella. Los archivos de distribución conservan sus finales de línea.

## Reproducción desde la raíz

```powershell
python -B -m cyber huella
python -B operacion/laboratorio/verificar_ejercicio.py
python -B agentes/validar_revision.py agentes/ejemplo/informe.json
python -B -m unittest discover -s tests -v
python -B -m cyber verificar docs/evidencia/practica.json
```

| Prueba | Resultado observado |
|---|---|
| Datos originales | 48 archivos, 534 092 bytes con SHA-256. 6 señales únicas y una repetida. 3 unidades de auditoría, una revisada, una pendiente y una excluida |
| Suite local | 27 pruebas satisfactorias. Positivos, negativos, roles, concurrencia, idempotencia, pausa, ventana, cambio de espacio, retest, copia alterada e interrupción antes de publicar |
| Portabilidad por HTTP | Aula y ensayo, misma huella. Puertos de prueba efímeros, primera identidad equipo-01 y norte. Destino CRM, sede, base y exportación comprobados por separado. Rechazos de modo, campos, grupo, origen, tamaño, sesión y versión |
| Recuperación por CLI | Dos eventos de una sede temporal restaurados en otro directorio. Se reabrió la base y se cotejaron los eventos completos. Se conserva el origen. La suite prueba conflicto de destino, versión alterada y caída antes de publicar la copia |
| Navegador | Chrome 158.0.8127.109, Node 24.22.1, Playwright 1.62.1. Se ensayaron los anchos 320, 390, 768, 820, 1024 y 1440. Sin desbordamiento de página en vistas probadas, errores JavaScript ni solicitudes externas detectadas por el controlador |
| Recorrido de referencia | [14 eventos de prueba](evidencia/practica.json), [pantalla inicial](evidencia/inicio.png) y [cobertura](evidencia/cobertura.png). Se descargó el JSON desde Chrome y se verificó en Python. El grupo de demostración usó una base temporal distinta de la disponible al usuario |

La suite de 27 pruebas mide el programa. Las 98 comprobaciones siguientes corresponden a un solo expediente automatizado. Sus alias y dictamen simulan decisiones de práctica. El tiempo del robot no se debe usar como métrica de desempeño humano.

| Etapa | Correctas / ejecutadas | Qué se comprobó |
|---|---|---|
| Portal y CRM | 53/53 | Un efecto lógico, correlación de Blue, señales de servidor y casos de configuración. Se recuperó 1/1 registros. Restauración 0,0302 s, antigüedad 0,0174 s frente a objetivos didácticos de 30 s y 60 s |
| Purple | 33/33 | 6/6 decisiones inyectadas por el controlador. La ronda ensaya un cambio de vigencia. El índice efímero coteja IDs, duplicados y estado de fuente. El ciclo de cuenta cubre alta, privilegios y baja |
| Fuente | 5/5 | Informe, 11 pares de perfiles y conservación del pendiente y la exclusión |
| Incidente | 3/3 | Prioridad, escalamiento y retorno simulado. E-04 y E-06 requieren revisión del dueño de identidad |
| Retest | 4/4 | Se reproduce H-01 y se enmascara sobre una copia sin perder correlación ni admitir el campo adicional. H-02 queda abierto |

SHA-256 del cuerpo canónico del paquete de ejemplo, excluida su propia huella, `5b238c01c1711ea6a312f3237728416ec82fd07c98cb7fe3cd9f96400b30e463`. El sello del archivo completo es distinto. Las fechas, IDs y mediciones varían con cada sesión.

La verificación independiente detectó exposición de respuestas previas en la descarga histórica, posibilidad de archivo incompleto al interrumpir la recuperación y un caso sin enlace a la señal prioritaria. Se corrigieron y se añadieron regresiones. El índice de identidad conserva origen, recepción de ronda y cálculo de regla. La demora de detección real permanece nula porque los eventos son históricos. Los tiempos de la ronda incluyen pausas.

## Prueba opcional de interfaz

Cuando Node pueda resolver Playwright 1.62.1 y Chrome esté instalado, ejecuta `python -B -m tests.navegador .local/otra-prueba` con una carpeta de salida inexistente. El comando crea una sede temporal en loopback, recorre la interfaz, descarga el informe y cierra el proceso temporal. La biblioteca de automatización no es necesaria para usar la aplicación. No se modificó la configuración de red del sistema durante el ensayo.

### Revisión de diseño

`GATE: OPEN 21 (rounds used up)`. Sin excepciones registradas. El verificador design-taste-frontend aplica una plantilla de página comercial. Quedaron abiertas estas observaciones sobre la portada de la consola.

- La regla de una pantalla por sección marca hero-fill, hero-screen en dos posiciones, section-height, one-section y one-heading. Se muestran las tres prácticas junto al resumen para que el instructor pueda acceder directamente.
- Los ocho avisos container-edges afectan al encabezado, rejilla, salto de teclado, barra lateral, dos títulos laterales y dos enlaces de práctica. Edge-left pide llevar la columna de cobertura al margen izquierdo. Se mantiene el área lateral en escritorio.
- Flush señala el inicio de la primera tarjeta y el botón móvil. Fold-cut indica que el título del bloque «Antes de empezar» puede cruzar el primer pliegue en 390 px. Se permite desplazamiento vertical.
- CTA solicita un botón comercial al pie. Moment-none y no-visual solicitan efectos o una pieza promocional. La página usa ilustraciones SVG, jerarquía de tareas y un indicador de cobertura. La navegación móvil se abre con Menú y cierra con Escape.
- El verificador también señala advertencias de redacción de botones, número de acciones, escala tipográfica, alineación, longitud de texto y metadatos sociales. El panel es privado y no incluye etiquetas para compartir. No se certifica conformidad visual integral ni se midió rendimiento con una prueba de carga.

No se ejecutó CI remota, aceptación con personas, emisión de mensajes, instalación de agentes, SIEM, integración en nube ni pruebas de sistemas reales. No se verificaron enlaces externos o licencia vigente de cada producto del catálogo.

## Edición pública

Se retiró el nombre de la última persona que guardó el documento Word. El contenido y los demás componentes internos del DOCX permanecen idénticos. El manifiesto y las pruebas corresponden a esta copia pública.
