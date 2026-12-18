# Kit de la guía final

Este kit acompaña la guía consolidada de Red Team, Blue Team y Purple Team, evaluación autorizada y auditoría defensiva multiagente.

| Quiero… | Archivo o carpeta |
| --- | --- |
| Leer o editar la guía | [PDF](Guia-Final-Red-Blue-Purple.pdf) · [Markdown editable](Guia-Final-Red-Blue-Purple.md) |
| Preparar una evaluación de mis servicios | [Material de arranque](Material-de-Arranque.md) |
| Elegir herramientas | [Directorio de 59 recursos](Directorio-de-recursos.csv) |
| Implantar los equipos o preparar el curso | [Plantillas de operación](operacion/Plantillas.md) · [12 prompts](operacion/Prompts.md) |
| Revisar skills, plugins y MCP | [Adopción de IA](operacion/Adopcion-IA.md) · [Instrucciones de proyecto](operacion/Instrucciones-de-proyecto.md) |
| Desplegar perfiles de lectura en un proyecto de práctica | [Instrucciones para Codex y Claude Code](agentes/LEEME.md) · [Prompt del coordinador](agentes/COORDINADOR.md) |
| Preparar un ejercicio Purple | [Guion de facilitación](operacion/laboratorio/Guion.md) |

## Ejercicios de práctica

Extrae el ZIP y abre una terminal en su carpeta. Usa Python 3.11 o posterior. Ambos verificadores usan archivos sintéticos y la biblioteca estándar.

```text
python operacion/laboratorio/verificar_ejercicio.py
python agentes/validar_revision.py agentes/ejemplo/informe.json
```

- El ejercicio Purple distingue seis eventos únicos y descarta un duplicado exacto.
- El verificador de auditoría comprueba tres unidades de cobertura, un hallazgo confirmado en fuente y un candidato pendiente, con referencias y revisión independiente.

Usa primero el [acta de alcance](Material-de-Arranque.md) para trabajar sobre un servicio propio. La guía describe cómo pasar de la evidencia de un flujo a la remediación y a la comprobación de cierre.
