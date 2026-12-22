# 0001 · Capa Red modular, genérica y por fases

- **Estado:** Aceptada (Fases 0-3 como práctica en loopback; Fase 2 y Fase 3 parciales)
- **Fecha:** 2026-12-21
- **Ámbito:** raíz `red/`, `config/red.toml.example`, `docs/red/`, `docs/adr/`, `tests/test_red_base.py`, `tests/test_red_fase1.py`, `tests/test_red_fase2.py`, `tests/test_red_fase3.py`

## Contexto

CyberCorp ya cubre práctica defensiva (`cyber/`, `centro/`), controles de defensa (`defensa/`), laboratorios aislados (`laboratorio/`) y observación de solo lectura (`privado/`). La guía del proyecto describe Red Team y evaluación autorizada de extremo a extremo, pero no existe una capa ofensiva ejecutable. El contrato del aula (`PROJECT.md`) prohíbe escáneres, explotación y red externa, por lo que esa capacidad no puede incorporarse dentro del aula ni de su CI pública.

El solicitante pidió dejar estructurado el plan y las bases de todo el sistema Red, genérico para cualquier app, SaaS, IP, cloud o sistema, con módulos separados de ataque, pentest, búsqueda de vulnerabilidades y equipo multiagente, sin construir todavía las acciones ofensivas.

## Decisión

1. Crear un paquete separado `red/` con su propia configuración externa (`config/red.toml`), datos y pruebas; no modificar el contrato del aula ni la CI pública.
2. Adoptar un modelo de activo genérico (`Activo` con tipo, entorno, ubicación libre por tipo y allowlist de acciones) y un catálogo de capacidades declarativas.
3. Imponer un guardián de alcance deny-by-default con ventana UTC, modos (`simulacion`, `lectura`, `validacion`, `ataque_controlado`), exclusiones y aprobación humana explícita para capacidades marcadas.
4. Separar 15 módulos (`reconocimiento`, `web`, `api`, `infraestructura`, `nube`, `identidad`, `codigo`, `datos`, `ia`, `ataque`, `pentest`, `vulnerabilidades`, `agentes`, `laboratorio`, `informes`) con estado inicial `base` y contrato propio documentado.
5. Documentar el plan en fases 0–6, la arquitectura, el equipo multiagente y los criterios de aceptación antes de implementar.
6. Implementar en Fase 0 solo las bases sin red: modelo, carga/validación de configuración, guardián, redacción, bitácora encadenada, CLI de planificación y pruebas.

## Consecuencias

**Positivas.**
- La evaluación ofensiva nace acotada por autorización, evidencia y revisión humana.
- El modelo genérico evita acoplar el diseño a una app o proveedor concreto.
- El catálogo de módulos y la CLI dan una base común para construir por fases sin retrabajo.
- El aula y su CI conservan sus garantías actuales; las pruebas nuevas se ejecutan con `unittest discover`.

**Costes y límites.**
- Fase 0 no ejecuta ninguna prueba ofensiva; el valor inmediato es de contrato y gobernanza.
- Cada módulo requerirá adaptadores, pruebas y revisión de herramientas y licencias en su fase.
- La aprobación humana se modela como dato (`Aprobacion` con aprobador, acta y vencimiento; el Motor rechaza autoaprobación y aprobaciones vencidas o de otra acta); no es autenticación fuerte ni firma criptográfica, deberá endurecerse en Fase 3.
- El ejemplo de configuración usa fechas fijas y dos activos de laboratorio; debe copiarse a una ruta privada y ajustarse.
- En Fase 1 el laboratorio sintético son dos servidores HTTP en proceso que solo escuchan en `127.0.0.1`; el aislamiento por contenedores con imagen fijada por digest se aplicará cuando se incorporen herramientas reales.

## Alternativas descartadas

- **Ampliar `defensa/` con acciones ofensivas:** rompe su contrato de solo lectura y su modelo de amenazas.
- **Un único módulo monolítico:** dificulta permisos por superficie, pruebas y activación por fases.
- **Implementar ya escaneo/explotación:** sin laboratorio, presupuestos, kill switch y verificación independiente aumentaría el riesgo de daño y de fuga.

## Seguimiento

- Fase 1 (implementada): núcleo ejecutable, broker de capacidades, presupuesto, tasa, concurrencia, timeout, kill switch, evidencia/manifiestos, informes verificables y laboratorio sintético en loopback con verdad de referencia.
- Fase 2 (parcial, práctica en loopback): adaptadores de `reconocimiento`, `web` y `api` sobre los objetivos sintéticos; el resto de superficies sigue pendiente.
- Fase 3 (parcial, práctica en loopback): `ataque.validar`, `ataque.retest` y `ataque.limpieza`; `ataque.cadena` queda como `no_aplicable` hasta la Fase 5, y `pentest`, `vulnerabilidades` y la restauración de `datos` siguen pendientes. Ver ADR 0002.
- Fase 4: equipo multiagente con evaluación en laboratorio.
- Toda ampliación de alcance, credenciales reales o automatización programada requiere nueva revisión de arquitectura y seguridad.
