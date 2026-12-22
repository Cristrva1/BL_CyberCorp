# Módulo `web`

**Fase:** 2 · **Estado:** `base` (catálogo y contrato; práctica en loopback) · [Volver al catálogo](../../../docs/red/MODULOS.md)

## Propósito

Evaluar la superficie web propia: configuración observable, sesiones, control de acceso, validación de entrada y flujos de negocio, con datos y cuentas de prueba y sin cargas destructivas.

## Activos y superficies

Aplicaciones web, portales, SaaS, paneles administrativos, formularios, flujos de sesión y lógica de negocio expuestos por el activo autorizado.

## Capacidades base

| ID | Naturaleza | Riesgo | Modos | Aprobación | Qué comprueba |
|---|---|---|---|---|---|
| `web.cabeceras` | lectura | bajo | todos | no | Cabeceras de seguridad, cookies, CSP, CORS y exposición de configuración |
| `web.sesion` | validación | medio | simulación, validación, ataque controlado | no | Atributos y ciclo de vida de sesiones con cuentas de prueba |
| `web.autorizacion` | validación | medio | simulación, validación, ataque controlado | **sí** | Control de acceso a rutas y objetos con identidades de prueba |
| `web.entrada` | validación | medio | simulación, validación, ataque controlado | no | Validación de entrada y manejo de errores sin cargas destructivas |
| `web.logica` | validación | alto | simulación, validación, ataque controlado | **sí** | Flujos de negocio y condiciones de carrera con datos sintéticos |

## Práctica disponible en Fase 2

`red/modulos/web/adaptadores/` implementa las cinco capacidades contra el portal sintético en loopback. Todas exigen activo de `laboratorio`, host de loopback, esquema `http` y ruta en `ubicacion.rutas`.

| Capacidad | Adaptador | Unidad | Entrada y comportamiento |
|---|---|---|---|
| `web.cabeceras` | `cabeceras.py` | `WEB-02` | `ruta` (por defecto `/portal`); revisa cabeceras de seguridad y atributos de cookie sin guardar su valor |
| `web.sesion` | `sesion.py` | `WEB-01` | `ruta` (por defecto `/portal/sesion`); hace dos peticiones con cupo de tasa propio y evalúa rotación del identificador y atributos `HttpOnly`, `Secure`, `SameSite` sin conservar la cookie |
| `web.autorizacion` | `autorizacion.py` | `WEB-03` | `ruta` (por defecto `/portal/admin`) e `identidad` sintética (por defecto `alfa`) en la cabecera `ubicacion.cabecera_identidad`; HTTP 200 genera hallazgo; exige aprobación humana |
| `web.entrada` | `entrada.py` | `WEB-04` | `ruta` (por defecto `/portal/entrada`); envía el canario `<b>cc-red</b>` y detecta si se refleja sin escape o se neutraliza |
| `web.logica` | `logica.py` | `WEB-05` | `ruta` (por defecto `/portal/logica/canjear`), `identidad` y `codigo` sintéticos (por defecto `BIENVENIDA`); intenta canjear dos veces con cupo de tasa para la segunda petición; exige aprobación humana |

Estados: `hallazgo` cuando se reproduce la debilidad, `sin_hallazgo` en los controles sanos (`/portal/sano`, `/portal/sesion/sano`, `/portal/admin/sano`, `/portal/entrada/sana`, `/portal/logica/canjear/sano`), `sin_datos` si el objetivo no responde o devuelve un estado inesperado. Los casos están versionados en `verdad.json` y las pruebas en `tests/test_red_fase2.py`.

## Contrato a completar en Fase 2

- **Entradas:** activo con `ubicacion` (esquemas, hosts, puertos, rutas permitidas), credenciales de prueba referenciadas por nombre, límites y aprobaciones.
- **Salidas:** `Resultado` con hallazgos candidatos asociados a unidades `WEB-01` a `WEB-05` y evidencia redactada.
- **Adaptadores previstos:** cliente HTTP con sesión, crawler acotado a rutas permitidas, comparador de cabeceras/cookies, fixtures de cuentas de prueba.
- **Evidencia:** request/response redactados, sin cookies, tokens ni datos personales.

## Límites y salvaguardas

Sin inyección destructiva, sin denegación de servicio, sin subida de archivos maliciosos, sin acceso a datos reales de otros usuarios; solo cuentas y objetos de prueba preparados. Las pruebas de autorización y lógica requieren aprobación humana explícita. Sin evasión de WAF salvo autorización específica en `ataque_controlado`. `web.logica` crea artefactos sintéticos en el objetivo que deben revertirse con `ataque.limpieza`.

## Criterios de aceptación

- [ ] Playbooks con aserciones, límite de peticiones y limpieza. (`web.logica` crea artefactos y `ataque.limpieza` los revierte; faltan playbooks declarativos completos.)
- [x] Pruebas con objetivo sintético local: positivo, negativo y denegación cruzada. (La sesión expirada no está cubierta por el objetivo sintético actual.)
- [x] Denegación de rutas fuera de `ubicacion.rutas` y de aprobaciones ausentes.
- [x] Sin secretos en evidencia ni en logs. (La evidencia de sesión no incluye el valor de la cookie.)
