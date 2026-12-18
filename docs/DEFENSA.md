# Defensa continua de CyberCorp

## Qué está automatizado

La [ejecución pública](../.github/workflows/defensa.yml) está programada diariamente a las **12:17 UTC** y también se inicia por actualización de main o ejecución manual en esa rama. Se usa GitHub Actions en Ubuntu 24.04 y Windows 2025 con Python 3.14.6. Cada trabajo cuenta con 12 minutos, permiso de lectura del contenido y acciones ancladas por commit. La ejecución se limita a código del proyecto y datos ficticios. No admite objetivos, direcciones, comandos externos ni secretos de clientes.

Las [programaciones de GitHub](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule) pueden retrasarse o perder ejecuciones. En repositorios públicos GitHub puede desactivarlas tras 60 días sin actividad. Comprueba la última ejecución y su evento antes de atribuir continuidad. Una prueba iniciada por push acredita ese evento. La primera ejecución por reloj se confirma cuando GitHub registra un evento schedule.

1. En **Actions → CyberCorp · Defensa continua**, elige el commit que se quiere revisar. Cada sistema operativo debe completar las pruebas del kit, la suite de regresión y los seis ciclos.
2. Abre el resumen de cada trabajo. El escenario de incidente debe detectar seis desviaciones en aula y cuatro en ensayo. La pérdida de telemetría debe producir 16 y 10 controles sin datos. Después de la recuperación todos los controles deben cumplir y los casos deben esperar revisión.
3. Descarga el paquete de informes del sistema operativo elegido. Cada paquete conserva durante siete días un resumen y seis pares HTML/JSON, con el SHA del commit en el nombre. Contrasta el JSON con `python -B -m defensa verificar ruta/al/informe.json`. Una huella autocontenida comprueba coherencia. Para acreditar procedencia conserva también el identificador del trabajo y una referencia independiente al hash del archivo.
4. Un fallo de CI indica un error de ejecución, de integridad o de la conducta esperada. Una ejecución satisfactoria acredita la prueba sintética. La situación de los sistemas de la organización permanece desconocida hasta recibir sus exportaciones.

## Controles y fuentes esperadas

La unidad de entrada es un alias autorizado de activo. El contrato de cada perfil se define en [politica.py](../defensa/politica.py). Cada fila se evalúa contra la exportación más reciente. El motor no inicia conexiones a activos. El operador mantiene el vínculo entre alias y sistema exclusivamente en su inventario privado.

| Perfil | Datos agregados de la fuente autorizada | Criterios de ejemplo |
|---|---|---|
| web | Días de certificado, cookies protegidas, errores de permisos ya detectados por QA, denegaciones en una hora | Al menos 21 días, atributos confirmados, cero errores y hasta 25 denegaciones |
| iam | Cuentas privilegiadas sin MFA, altas administrativas sin aprobación, bajas pendientes | Cero en los tres contadores |
| datos | Antigüedad de la última copia válida en horas, días desde la última recuperación comprobada, cifrado | Hasta 24 horas, 30 días y cifrado confirmado |
| endpoint | Salud de la protección de los equipos, días desde actualización, equipos sin señal | Protección activa, hasta 14 días y cero equipos sin señal |
| nube | Auditoría, recursos públicos sin aprobación y avisos críticos ya emitidos por el inventario de dependencias | Registro activo, cero excepciones sin aprobar y cero avisos críticos abiertos |

Los límites son didácticos y se ajustan por sede. El conteo de avisos críticos proviene de resultados existentes del propietario. No hay escaneo, explotación, uso de contraseñas ni acciones de contención. Los tres laboratorios aislados de aplicación, identidad y auditoría se ejecutan solo en simulación. Los casos de laboratorio con una discrepancia esperada se consideran correctos únicamente al detectarla.

## Ensayo reproducible en una PC

Desde la raíz con Python 3.11 o superior. Usa para cada informe un destino nuevo.

```powershell
python -B -m unittest discover -s tests -v
python -B -m defensa ci .local/ejemplo
python -B -m defensa verificar .local/ejemplo/aula/incidente/informe.json
```

Para conservar una cola local entre ejecuciones usa el mismo TOML. Espera al menos un segundo entre una desviación y su retest, para que la evidencia tenga una marca posterior.

```powershell
python -B -m defensa evaluar --escenario incidente --salida .local/corte-01
python -B -m defensa evaluar --escenario normal --salida .local/corte-02
python -B -m defensa cerrar identidad/IAM-02 --operador qa --referencia acta-01
python -B -m defensa integridad
python -B -m defensa informe .local/corte-03
python -B -m defensa pausa --operador white --referencia pausa-01
python -B -m defensa reanudar --operador white --referencia estable-01
```

En evaluar o informe, la salida 0 significa controles conformes y sin casos abiertos. La salida 2 indica revisión necesaria, por ejemplo ante una desviación, una fuente sin datos, o una recuperación pendiente de decisión. La salida 1 indica que la operación no concluyó. La sintaxis inválida tiene los códigos propios de argparse. El comando ci valida los resultados previstos de sus escenarios en directorios efímeros y sale con 0 al satisfacer el contrato, incluso cuando el escenario de práctica contiene alertas.

## Conectar evidencia privada

El [piloto manual](PILOTO.md) añade dos adaptadores de lectura y un acuse privado. Las instrucciones siguientes describen el contrato general para otras fuentes. La plantilla horaria de ejecutor permanente sigue inactiva.

Falta identificar las fuentes autorizadas, su dueño, los umbrales acordados, el plazo de conservación y el entorno privado. No utilizar la rama pública para registrar activos o exportaciones. El módulo consume archivos locales firmados, sin API de red. El sistema que genera los datos debe encargarse de traducir sus propios reportes, con acceso mínimo, al contrato siguiente.

- Copia [el ejemplo de configuración](../config/evidencia.toml.example) en una ruta privada. Indica sede, activos, directorio persistente privado, ventana de autorización en UTC y límites. La fecha de muestra está vencida deliberadamente. Utiliza carpetas separadas para inventarios distintos. La ruta de datos se interpreta desde el TOML. El puerto está reservado para compatibilidad de configuración y no se abre.
- Elige una clave aleatoria de 32 bytes por sede. Entrega al emisor y al verificador los 64 dígitos hexadecimales mediante el gestor de secretos del entorno. La configuración solo incluye el nombre de variable. Nunca incluir el valor en el código, los archivos de ejemplo, argumentos de terminal o bitácoras.
- Cada emisor deposita de forma atómica un archivo UTF-8 en `datos/entradas/<alias>.json`. El cuerpo tiene exactamente sede, activo, perfil, utc y metricas. UTC es tiempo Unix en segundos del corte original. Los contadores son enteros no negativos y los indicadores son booleanos JSON. Un valor nulo o ausente se interpreta como sin datos. Quedan excluidos nombres personales, eventos crudos, dominios, cuentas y credenciales.
- Para producir la propiedad adicional firma, calcula HMAC-SHA256 sobre los bytes UTF-8 de la serialización canónica del cuerpo sin firma. Usa `json.dumps(cuerpo,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False)`, una clave decodificada con `bytes.fromhex` y resultado en hexadecimal minúsculo. La firma acredita posesión de la clave compartida. La veracidad del dato depende de la fuente.
- El motor rechaza documentos ambiguos, mayores al límite, con firma inválida, inventario equivocado, hora futura, caducada o anterior, y cambios de contenido con una marca repetida. Conserva el último punto válido para detectar retrocesos. Una exportación inválida se registra como falta de evidencia sin copiar su contenido.
- [Pruebas del protocolo](../tests/test_defensa.py) contiene un emisor ficticio con clave efímera. El objeto de ejemplo antes de firmar representa datos de práctica y tiene una hora ilustrativa.

```json
{"sede":"sede-ficticia","activo":"identidad","perfil":"iam","utc":1800000000,"metricas":{"privilegiadas_sin_mfa":0,"altas_sin_aprobacion":0,"bajas_pendientes":null}}
```

## Programación privada y recuperación

La [plantilla privada](defensa-privada.yml.example) se mantiene inactiva fuera de workflows. Solo se prevé para un repositorio privado administrado con rama protegida, entorno defensa-privada y un ejecutor Windows dedicado y restringido al proyecto. No conectes ese ejecutor a la rama pública. El trabajo usa una instalación revisada y de solo lectura sin descargar código del evento. Configura en el host CYBERCORP_PYTHON, CYBERCORP_ROOT, CYBERCORP_CONFIG, CYBERCORP_REPORTES y la variable de clave indicada en el TOML. El servidor publica únicamente el resultado del proceso en CI. El informe y SQLite permanecen en el destino privado. La plantilla horaria es una propuesta que requiere aprobación del dueño.

El parámetro --programado deduplica turnos UTC de intervalo_segundos mediante una restricción única en SQLite. La pausa y el vencimiento bloquean nuevas evaluaciones. Revisa la integridad y el informe del último turno antes de repetir una ejecución incierta. La aplicación registra la operación en una transacción antes de exportar. Si falla la escritura del informe, usa informe con una ruta nueva. Sin medición posterior conforme no hay cierre. Ante un cambio de política se debe revalidar el caso. El alias de revisor no constituye autenticación personal.

La base local de defensa, esquema 1, es independiente de los expedientes del aula. Protege sus permisos en el host. Antes de una migración, pausa los ciclos y conserva una copia consistente con la API de respaldo SQLite. Reabre la copia en un directorio privado aislado con la misma sede e inventario y contrasta integridad, recuentos y huella final del diario con la referencia independiente. No hay eliminación automática, cifrado propio ni SLA de monitoreo continuo. Para retirar el piloto, desactiva la programación privada, conserva el historial según la política acordada y retira el acceso a las claves.
