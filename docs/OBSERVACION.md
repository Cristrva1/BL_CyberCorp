# Observación defensiva y laboratorios aislados

El corte manual produce evidencia de lectura con un diario independiente. Las cinco prácticas Docker usan datos generados dentro de cada contenedor. Sus resultados nunca entran al diario real. El centro y los 16 controles de simulación conservan su funcionamiento.

## Cobertura del corte

| Origen y alcance | Señal útil | Límite para tomar decisiones |
|---|---|---|
| Windows Defender | Estado combinado del servicio, antivirus y protección en tiempo real, recepción y antigüedad del parche reconocido | Si hay otro antivirus registrado, confirmar por separado la cobertura efectiva. |
| Usuarios locales | Cuentas habilitadas ya caducadas y estado de la cuenta integrada de invitado | No mide MFA, directorio corporativo ni altas y bajas aprobadas. |
| Docker local | Respuesta, sondas con fallo y contenedores en ejecución sin sonda | Una sonda en arranque sin otros fallos deja el resultado indeterminado. Se excluyen los contenedores parados. |
| SQLite del piloto | Comprobación rápida de SQLite y secuencia de huellas de los registros en modo de lectura | No verifica restauración, cifrado ni copias externas. Se rechazan rutas desviadas y archivos auxiliares activos. |
| GitHub del piloto | Resultado de la última integración por push si coincide con la cabeza de la rama e ID del repositorio | Un flujo anterior, cancelado o en curso no confirma la versión actual. No prueba la aplicación desplegada. |
| Dependabot | Conteo de alertas críticas abiertas en ese repositorio | Los otros dos controles de nube requieren evidencia independiente. |
| Hostinger | Recepción del inventario de VPS y de la primera página de sitios | No mide disponibilidad HTTP, rendimiento ni protección del servidor. |
| Supabase | Inventario, acceso a la consulta de registros, presencia de eventos en 24 horas y acceso a estadísticas de la base actual | Una ventana vacía requiere contrastar tráfico y retención. Una consulta fallida deja el control sin datos. |

Se evalúan 20 controles sobre 11 fuentes. La falta de señal abre un caso o conserva una desviación previa. Un retest posterior conforme deja el caso para revisión humana. Los umbrales de la plantilla son iniciales y se deben contrastar con la política de la sede.

## Operación local en Windows

Se requiere el [piloto](PILOTO.md) ya configurado, su alcance vigente, PowerShell 7, Python 3.11 o posterior, GitHub CLI y Docker local. Usa una carpeta nueva fuera de Git. El vencimiento del ejemplo es de una hora y debe quedar dentro de la autorización del piloto.

```powershell
$base = Join-Path $env:LOCALAPPDATA CyberCorp
$piloto = Join-Path $base Piloto
$dir = Join-Path $base ("Observacion-" + [guid]::NewGuid().ToString("N"))
$hasta = [datetimeoffset]::UtcNow.AddHours(1)
./privado/observar.ps1 -Directorio $dir -Piloto $piloto -Plantilla config/observacion.toml.example -Hasta $hasta -Rama main -Workflow defensa.yml -Contexto desktop-linux
./privado/observar.ps1 -Directorio $dir -Piloto $piloto
python -B -m defensa verificar "$dir/datos/reportes/1/informe.json"
Start-Process "$dir/datos/reportes/1/informe.html"
```

La primera llamada crea una clave independiente protegida con DPAPI para el usuario actual, restringe el directorio a esa cuenta y SYSTEM y fija las huellas de archivos y configuración. El lanzador requiere una copia local revisada y una cuenta confiable. No protege contra un administrador del equipo ni contra quien pueda sustituir el propio lanzador. Conserva las huellas por separado.

Las llamadas posteriores omiten la plantilla. La configuración define el intervalo en segundos, vigencia máxima en segundos, tamaño máximo de la entrada firmada en bytes, alias y fecha UTC. Los tiempos de los procesos externos proceden de la conexión del piloto. Los límites heredados de defensa se documentan en [Defensa](DEFENSA.md). No se inicia ningún servidor web. Un cambio de código, política, origen o clave requiere una carpeta nueva. Se conservan los registros previos.

**Proveedores.** El [adaptador MCP](../privado/proveedores.mjs) se ejecuta en el entorno que ya tenga las herramientas autenticadas. Invoca `await recopilar(tools, sede)` y pasa únicamente el objeto devuelto como JSON compacto a `-Agregados` en la llamada de corte. No envíes respuestas crudas, variables de entorno, identificadores ni registros. Sin ese argumento el lanzador consulta cuatro fuentes locales y dos de GitHub. Las cinco fuentes externas quedarán sin datos. La firma local acredita qué recibió el colector. La identidad del operador que suministró el agregado requiere verificación separada.

El adaptador solo pide inventarios a Hostinger. En Supabase requiere una organización y un único proyecto activo saludable para consultar el recuento global de registros y la existencia de la fila de estadísticas de la base actual. No despierta proyectos inactivos. Usa una sesión acotada a la sede y cambia de directorio si cambia la cuenta o el proyecto. El adaptador no fija la identidad del proveedor entre ejecuciones. Ante rechazo de autenticación, renueva el acceso por el gestor del proveedor y repite en otro intervalo. No uses una cuenta de administrador del servidor como sustituto.

**Interrupción y recuperación.** No hay programación ni despacho. Para detener basta con omitir nuevas ejecuciones. Se respeta la pausa del piloto y la del diario independiente. Si ocurre un error después de guardar el ciclo, conserva la carpeta y comprueba la bitácora antes de repetir. No borres la base, las claves ni los acuses. El JSON incluye una huella del contenido, independiente de las firmas HMAC de entrada. El HTML describe la situación en la hora de corte, no se actualiza solo.

## Investigación de señales

El módulo [contraste](../privado/contraste.mjs) envuelve al lector de proveedores. En una sesión con herramientas disponibles usa `await contrastar(tools, sede)` y entrega solo el campo `agregados` al lanzador. El campo `estado` distingue autenticación, permisos, cuota y ausencia de evidencia. Los detalles originales del proveedor se descartan. `ventanas` indica presencia de eventos desde el día más reciente hacia atrás en intervalos contiguos de 24 horas. Una respuesta inválida trunca la serie. Nunca conviertas un intervalo ausente en cero.

- **END-01.** En Windows ejecuta `pwsh -NoProfile -NonInteractive -File privado/salud.ps1`. Contrasta Defender con el [estado del Centro de seguridad](https://learn.microsoft.com/en-us/windows/win32/api/wscapi/ne-wscapi-wsc_security_provider_health) y el número de proveedores activos con firmas vigentes. Salud 0 indica buen estado, 1 indica falta de supervisión, 2 indica deficiencia, 3 indica suspensión y −1 indica error de consulta. Si falla la enumeración COM, el valor nulo deja el recuento indeterminado.
- **SRV-03.** Compara las sondas declaradas con el estado de las cargas en ejecución. Consulta solo los indicadores de configuración, reinicios y cierres por memoria. Omite variables, etiquetas de negocio y contenido de las órdenes. Determina con el responsable si la carga ofrece un servicio continuo o ejecuta un trabajo puntual antes de proponer una sonda.
- **LOG-02.** Contrasta retención, proyecto seleccionado, última actividad conocida y acceso a la consulta. Una ventana vacía no demuestra ausencia de errores. Para contrastar SQL con la [CLI oficial](https://supabase.com/docs/reference/cli/supabase-db-query) en un entorno ya autenticado usa `supabase db query --remote=<referencia-autorizada> --read-only "SELECT count(*)::int AS bases FROM pg_catalog.pg_stat_database WHERE datname=current_database()"`. Confirma antes que la organización y el proyecto coinciden con el conector. No cambies roles, contraseñas ni restricciones de red para conseguir una lectura.

Los diagnósticos complementarios se conservan fuera de Git. El manifiesto del piloto sigue fijando los archivos originales. Una comprobación secundaria no reemplaza el retest de la fuente.

## Laboratorios ejecutables

Requieren Docker Linux local y las tres imágenes por digest de [laboratorio](../laboratorio/__main__.py) presentes en la caché. El comando no descarga imágenes. Ajusta el contexto local, CPU, MiB, número máximo de procesos y segundos por contenedor en una copia de [laboratorio.toml](../config/laboratorio.toml). Cada ejecución crea cinco contenedores efímeros en serie. Usan usuarios sin privilegios, sistema de archivos raíz de lectura, espacio temporal en memoria, sin capacidades, sin red externa y sin puertos publicados ni carpetas del host.

```powershell
$lab = Join-Path .local ("lab-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Force .local | Out-Null
python -B -m laboratorio "$lab.json"
python -B -m laboratorio.verificar "$lab.json" --html "$lab.html"
Start-Process "$lab.html"
```

Si usas otra configuración, añade `--config ruta/al/archivo.toml` a ambos comandos. El verificador compara los scripts, la configuración, las imágenes y el conjunto exacto de criterios. El tiempo mostrado incluye el ciclo del contenedor. No equivale a un RTO. Una huella autocontenida acredita coherencia. Para acreditar procedencia conserva una copia independiente de la huella aceptada.

1. **Portal y eventos.** El cliente HTTP usa loopback dentro del contenedor. Comprueba acceso por sede, denegación cruzada, revocación de sesión y atributos de cookie. Un receptor SQLite contrasta HMAC, detecta un hueco y distingue retransmisión, conflicto y alteración. El portal es sintético y no negocia TLS.
2. **PostgreSQL.** Un clúster temporal aplica políticas por fila y tres roles. El observador lee estadísticas sin acceder a filas de negocio. Se verifica el rechazo de escrituras, se altera una copia y se restaura la íntegra en una segunda base del mismo clúster. Se comparan filas ordenadas y se vuelven a probar los permisos. Los roles preexisten en el mismo clúster. Queda fuera la recuperación de un servidor completo.

3. **Disponibilidad.** Un servidor de loopback genera estados 200, 401, 429 y 503, una respuesta lenta, otra excesiva y JSON ambiguo. Se comprueba la apertura tras dos fallos consecutivos y la revisión tras dos éxitos. El umbral pertenece al guion sintético.
4. **Redis.** Una instancia sin puerto TCP usa un socket temporal para probar permisos de lectura por prefijo, rechazo de escritura, idempotencia, caducidad y persistencia AOF. El ejercicio reinicia su propio proceso y vuelve a comprobar las restricciones.
5. **Continuidad física.** Un segundo laboratorio de PostgreSQL crea un respaldo físico con WAL, altera un archivo de prueba, comprueba el rechazo de la copia y verifica el manifiesto íntegro. Con el primario detenido arranca desde otro directorio y contrasta filas, rol de consulta y una transacción posterior al respaldo. Todo ocurre en el mismo contenedor efímero. Quedan fuera la recuperación en otra región y la medición de objetivos de negocio.

El verificador reconoce los informes históricos de dos prácticas por su huella de versión y presenta únicamente sus 15 criterios. La versión ampliada exige 35. Los informes antiguos requieren su propia configuración.

### Regresión

```powershell
python -B -m unittest discover -s tests -v
node tests/proveedores.mjs
node tests/contraste.mjs
```

La suite usa dobles de los proveedores. Los ejercicios Docker se ejecutan con el comando independiente. El workflow público nunca necesita el directorio privado.
