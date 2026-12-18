# Plan técnico y aceptación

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
