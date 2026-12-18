# Material de arranque y operación

## Acta de alcance

| Campo | Respuesta |
| --- | --- |
| ID, aprobador, contacto de pausa y suplente | […] |
| Flujo, objetivo de negocio y fecha de revisión | […] |
| Dominios, aplicaciones, cuentas y ambientes incluidos | […] |
| Repositorios, revisión, artefactos o digest | […] |
| Identidades permitidas, roles y autor de los datos de prueba | […] |
| Integraciones y cobertura autorizada para cada tercero | […] |
| Ventana y métodos por ambiente | […] |
| Custodia, acceso, ubicación y plazo de evidencia | […] |
| Condiciones de parada y recuperación | […] |
| Persona responsable de aceptar el riesgo y comprobar el cierre | […] |

## Hoja de cobertura

Duplica filas, adapta métodos y registra la revisión, la hora y la evidencia. Estados sugeridos: demostrada, parcial, pendiente, excluida, no aplicable.

| Unidad | Activo / ambiente | Control | Método autorizado | Evidencia | Dueño | Estado y motivo |
| --- | --- | --- | --- | --- | --- | --- |
| WEB-01 | […] | DNS, TLS, borde | Configuración e inventario | […] | […] | […] |
| WEB-02 | […] | Sesión, UI, privacidad | Fuente y QA funcional | […] | […] | […] |
| API-01 | […] | Permisos y contrato | Fuente y QA funcional | […] | […] | […] |
| IAM-01 | […] | Altas, bajas, privilegios | Configuración y registros | […] | […] | […] |
| DATA-01 | […] | Clasificación, acceso y retención | Política y evidencia | […] | […] | […] |
| INT-01 | […] | Recepción y reconciliación | Flujo de práctica | […] | […] | […] |
| CLD-01 | […] | Identidad y postura | IaC y exportación | […] | […] | […] |
| CI-01 | […] | Revisión, procedencia y reversión | Registro CI | […] | […] | […] |
| DEP-01 | […] | Inventario y avisos | Lockfile, SBOM y aviso | […] | […] | […] |
| OBS-01 | […] | Ingestión, regla y triage | Señales de práctica | […] | […] | […] |
| REC-01 | […] | Restauración | Copia y prueba aislada | […] | […] | […] |
| IR-01 | […] | Autoridad y comunicación | Ejercicio de mesa | […] | […] | […] |
| AI-01 | […] | Permisos y límites de tools | Configuración y prueba de producto | […] | […] | […] |

## Ficha de hallazgo y retest

- ID, control, unidad, activo, versión y ambiente.
- Condición esperada, efecto observado y referencias de evidencia.
- Confianza, prioridad, dependencias, impacto y limitaciones.
- Corrección propuesta, responsable, fecha y plan de reversión.
- Qué repetir, con qué artefacto, dónde, cuándo y por quién.
- Resultado posterior, decisión de cierre y riesgo residual.
- Excepción, responsable, control compensatorio y vencimiento cuando aplique.

## Agenda de la primera reunión

1. Elegir un flujo, sus dueños y un ambiente de práctica.
2. Identificar versiones, datos, integraciones y alcance autorizado.
3. Repartir unidades y fijar el responsable independiente de revisar.
4. Pactar cómo se verá cada resultado correcto y dónde queda la evidencia.
5. Agendar la entrega y definir cómo se avisará de un incidente o bloqueo.

## Usar los perfiles del kit

En `agentes/` están las definiciones equivalentes para los dos clientes. Sigue su `LEEME.md` y el prompt del coordinador. Empieza con una copia de práctica. La autoridad sobre la infraestructura, el triage y la aprobación de cambios queda con las personas designadas.

La guía de evaluación acompaña este material. El anexo multiagente incluido explica las responsabilidades detalladas, el informe de ejemplo y la verificación de su estructura.
