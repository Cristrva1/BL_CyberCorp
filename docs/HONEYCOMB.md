# Honeycomb de práctica

Honeycomb permite a Blue revisar actividad agregada y detectar pérdida de cobertura. Los tres señuelos son respuestas fijas en memoria. El portal devuelve el código simulado 200, el espacio SaaS devuelve 403 y la API devuelve 200. La función `responder` recibe únicamente un código de sensor. No abre sockets, recibe tráfico, procesa credenciales ni registra solicitudes. Los lotes sintéticos se generan por separado.

El [catálogo](../centro/honeycomb.py) identifica los tres simuladores como HC-01, HC-02 y HC-03. HC-04 a HC-12 son propuestas de comercio, CRM, gestión documental, identidad, multimedia, desarrolladores, IA, integraciones y administración. Las propuestas quedan fuera del denominador de salud.

## Ensayo reproducible

Desde la raíz, con Python 3.11 o posterior, ejecuta

```powershell
python -B -c "from centro import honeycomb as h; print(h.catalogo()); print(h.responder('HC-01'))"
python -B -c "from centro import honeycomb as h; print(h.analizar(h.muestra('incidente'), limite=1000))"
python -B -m unittest tests.test_honeycomb -v
```

El parámetro obligatorio `limite` corresponde a `presupuesto` en la configuración del centro. Admite enteros entre 1 y 1 000 000 000. Para practicar se recomiendan 1 000 unidades por lote. Cada solicitud suma una unidad simulada. El cálculo no estima dinero ni recursos de infraestructura.

| Escenario | Solicitudes | Estado con 1 000 unidades | Evidencia esperada |
|---|---:|---|---|
| normal | 6 | normal | Dos visitas por sensor |
| incidente | 96 | alerta | Seis visitas y 90 accesos denegados coincidentes |
| sin_datos | 0 observadas | sin_datos | Ninguna lectura. La actividad real es desconocida |

## Contrato del lote pasivo

`analizar` recibe una lista de hasta 4 096 filas agregadas de una sola sede y una ventana máxima de 168 horas consecutivas, incluidos ambos extremos. La fuente debe sanear los datos antes de preparar el lote. Cada solicitud se cuenta en una única celda. Un ejemplo de fila ficticia es

```json
{"sensor":"HC-01","hora":"2025-01-01T12:00:00Z","familia":"visita","region":"desconocida","cantidad":2,"salud":"ok"}
```

| Campo obligatorio | Valores admitidos |
|---|---|
| sensor | HC-01, HC-02, HC-03 |
| hora | Inicio de hora UTC, formato exacto `AAAA-MM-DDTHH:00:00Z`, hora 00 a 23 |
| familia | visita, acceso_denegado, recurso_ausente, limite_alcanzado, sin_actividad |
| region | america, europa, asia, africa, oceania, desconocida |
| cantidad | Entero de 0 a 1 000 000 |
| salud | ok, degradada, caida |

Cada sensor debe informar por hora. Para indicar cero solicitudes se requiere una fila única de familia `sin_actividad`, cantidad cero y región `desconocida`. Un sensor caído solo admite esa fila y su cero no acredita ausencia de tráfico. La salud debe ser consistente por sensor y hora. Una celda repetida de sensor, hora, familia y región invalida el lote completo aunque cambie su cantidad. Se rechazan campos adicionales, incluidas IP, cabeceras, cuerpos, secretos y texto libre. El lector externo debe limitar bytes y rechazar claves JSON repetidas antes de construir los diccionarios.

## Lectura y recuperación

Blue compara las sumas por familia, región y sensor con el total. Cada grupo reúne una hora UTC, una familia y una región declarada. La confianza en la coincidencia es media con dos o más sensores sanos y región conocida. En el resto de casos es baja. La coincidencia puede deberse a actividad legítima. No permite inferir personas, ubicación individual, origen común ni ataques confirmados.

Un lote vacío devuelve `sin_datos`. La cobertura incompleta, una salud degradada o caída y el exceso de presupuesto tienen prioridad de `pausa`. La ausencia de horas se mide entre la primera y la última recibidas. El módulo no verifica vigencia, autenticidad ni duplicados entre lotes. Con cobertura completa y dentro de presupuesto, cualquier acceso denegado, recurso ausente o límite alcanzado genera `alerta` para revisión. Los demás casos devuelven `normal`.

Para repetir OBS-01 del [material de arranque](../Material-de-Arranque.md), White registra sede, revisión, ventana, presupuesto y responsable. Conserva el resultado parcial, investiga la señal faltante y compara el mismo lote de incidente con 95 y 96 unidades. Debe observar pausa y luego alerta. La función solo informa del estado del lote. La reanudación de una práctica pausada corresponde al responsable autorizado.
