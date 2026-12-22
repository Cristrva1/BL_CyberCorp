# Módulo `laboratorio`

**Fase:** 1 · **Estado:** `base` (catálogo y contrato; práctica en loopback) · [Volver al catálogo](../../../docs/red/MODULOS.md)

## Propósito

Proporcionar objetivos sintéticos aislados, con vulnerabilidades conocidas y verdad de referencia, para desarrollar y evaluar la capa Red sin riesgo para activos reales. También correlaciona los ataques sintéticos con la detección defensiva.

## Activos y superficies

Contenedores efímeros locales con portal/API y datos ficticios; manifiestos de casos esperados; telemetría y alertas de práctica.

## Capacidades base

| ID | Naturaleza | Riesgo | Modos | Aprobación | Qué comprueba |
|---|---|---|---|---|---|
| `lab.objetivos` | validación | medio | simulación, validación, ataque controlado | no | Despliegue de objetivos sintéticos vulnerables en contenedores aislados |
| `lab.casos` | validación | bajo | simulación, validación, ataque controlado | no | Casos conocidos contra objetivos sintéticos frente a la verdad de referencia |
| `lab.deteccion` | lectura | bajo | todos | no | Correlación de ataques sintéticos con alertas de Blue y casos del centro |
| `lab.regresion` | lectura | bajo | todos | no | Verificación de aislamiento y contratos de los módulos |

## Práctica disponible en Fases 1-5

`red/modulos/laboratorio/objetivo.py` levanta tres servidores HTTP sintéticos que solo escuchan en `127.0.0.1` (puerto efímero en pruebas o `--puerto` desde CLI): `portal`, `api` y `expediente`.

| Objetivo | Rutas | Comportamiento |
|---|---|---|
| `portal` | `/portal`, `/portal/sano` | Portal con cabeceras incompletas y cookie fija sin atributos (positivo `WEB-02`) y control con cabeceras y cookie completas |
| `portal` | `/portal/sesion`, `/portal/sesion/sano` | Sesión con cookie fija sin atributos (positivo `WEB-01`); la sana rota el identificador y declara `HttpOnly`, `Secure` y `SameSite=Strict` |
| `portal` | `/portal/admin`, `/portal/admin/sano` | Cualquier identidad sintética accede (positivo `WEB-03`); la sana solo permite `admin` (403 al resto) |
| `portal` | `/portal/entrada`, `/portal/entrada/sana` | Refleja el nombre sin escapar (positivo `WEB-04`) o escapado en HTML (control) |
| `portal` | `/portal/logica/canjear`, `/portal/logica/canjear/sano` | Permite canjear dos veces el código sintético (positivo `WEB-05`); la sana rechaza la segunda redención con 409 |
| `portal` | `/portal/lab/estado`, `/portal/lab/limpiar` | Estado y limpieza de los artefactos sintéticos del portal |
| `api` | `/api/notas/<id>`, `/api/sanas/notas/<id>` | Devuelve la nota sintética sin comprobar propietario (BOLA, positivo `API-01`); la sana exige coincidencia con la identidad (403) |
| `api` | `/api/contrato`, `/api/contrato/sano` | OpenAPI sin seguridad (positivo `API-03`) y con `securitySchemes` y seguridad global |
| `api` | `/api/configuracion`, `/api/configuracion/sana` | CORS abierto con credenciales, tecnología expuesta y caché pública (positivo `API-02`) y configuración restringida con `no-store` |
| `api` | `/api/entrada`, `/api/entrada/sana` | Acepta `rol=admin` del cliente (positivo `API-04`); la sana asigna `usuario` en el servidor |
| `api` | `/api/integraciones/pedidos`, `/api/integraciones/pedidos/sano` | Dos entregas con la misma clave crean pedidos distintos (positivo `INT-01`); la sana devuelve el mismo recurso |
| `api` | `/api/lab/estado`, `/api/lab/limpiar` | Estado y limpieza de los artefactos sintéticos de la API |
| `expediente` | `/lab/exportaciones` | Índice versionado de dominios de exportación disponibles |
| `expediente` | `/lab/exportaciones/<dominio>`, `/lab/exportaciones/<dominio>/sana` | Exportación JSON vulnerable o control sano para `infra`, `nube`, `identidad`, `codigo`, `datos`, `pentest`, `vuln`, `agentes`, `ia` y `purple` |

Las exportaciones del expediente viven en `red/modulos/laboratorio/expedientes.py` y son datos ficticios (sin credenciales ni datos reales; el secreto de `codigo` está marcado como falso y se sirve solo para probar su redacción). Los datos del portal y la API son ficticios (`alfa` y `beta`). Las rutas vulnerables y sanas registran artefactos sintéticos para que `ataque.limpieza` pueda medir residuos y verificar la reversión. `verdad.json` y `verdad.py` versionan los casos esperados de portal y API, unidad, control y parámetros; `tests/test_red_fase1.py` recorre la verdad de referencia contra ambos objetivos con el `Motor` real, `tests/test_red_fase2.py` y `tests/test_red_fase3.py` cubren los adaptadores y la validación controlada, y `tests/test_red_fase4.py` cubre las diez superficies de exportación con positivos y controles sanos. El adaptador `lab.deteccion` (`red/modulos/laboratorio/adaptadores/deteccion.py`) valida la exportación `purple` y correlaciona ataque sintético → telemetría → alerta → caso en `defensa`/`centro`, con cobertura de detección y de caso, latencias y brechas (`OBS-01`); no modifica `defensa` ni `centro` ni crea casos reales. Los objetivos se inician con:

```powershell
python -B -m red.modulos.laboratorio.objetivo --tipo portal --puerto 8080
python -B -m red.modulos.laboratorio.objetivo --tipo api --puerto 8081
python -B -m red.modulos.laboratorio.objetivo --tipo expediente --puerto 8082
```

## Contrato a completar en Fase 1/3

- **Entradas:** configuración de laboratorio (imágenes por digest, límites de CPU/memoria/procesos, tiempo), caso o benchmark seleccionado.
- **Salidas:** manifiesto de verdad de referencia (hallazgos esperados, controles negativos), resultados comparados y evidencia de detección.
- **Patrón:** reutilizar el aislamiento de `laboratorio/` (contenedores efímeros, sin red externa, sin puertos publicados, usuario sin privilegios, raíz de solo lectura) cuando se ejecuten herramientas reales; no descargar imágenes automáticamente. En la práctica actual los objetivos son servidores locales en proceso.
- **Evidencia:** huella del objetivo, caso, resultado esperado/observado y correlación con alerta o caso.

## Límites y salvaguardas

Solo entorno local aislado; nunca datos reales ni credenciales; las imágenes se fijan por digest y se revisan antes de usar. Los resultados de práctica se conservan separados de cualquier engagement real. Un objetivo sintético no acredita producción.

## Criterios de aceptación

- [x] Objetivo sintético reproducible con verdad de referencia versionada.
- [x] Caso positivo detectado y control negativo sin falso positivo.
- [ ] Prueba de aislamiento (sin red externa, sin montajes del host, sin privilegios). (Los objetivos solo escuchan en `127.0.0.1` y no usan red externa; falta el aislamiento por contenedor cuando se ejecuten herramientas reales.)
- [x] Correlación ataque → detección → caso en `centro`/`defensa` demostrada. (Práctica sobre la exportación sintética `purple` con `lab.deteccion`; la integración con telemetría viva de `defensa`/`centro` queda pendiente.)
