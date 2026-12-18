# Piloto privado de lectura

El equipo evalúa la evidencia y guarda el dictamen. GitHub Actions verifica la firma y la vigencia del acuse. Una ejecución verde confirma recepción y autenticidad del acuse. Para conocer la situación de los controles hay que abrir el informe local.

## Operación manual en Windows

Usa la misma cuenta que preparó la instalación. Requiere PowerShell 7, Python 3.11 o posterior, GitHub CLI con sesión en el gestor local y Docker Linux local con la imagen aprobada. El ejemplo de ubicación se puede sustituir por el directorio privado de la sede.

```powershell
$base = Join-Path $env:LOCALAPPDATA 'CyberCorp\Piloto'
$inicio = Join-Path $base 'instalacion\privado\iniciar.ps1'
pwsh -NoProfile -NonInteractive -File $inicio -Directorio $base -Enviar
```

Para evaluar sin despachar a Actions omite `-Enviar`. Aun así se consulta el origen de alertas configurado. El mismo intervalo UTC admite un corte. El botón de Actions no genera mediciones. No hay tarea residente ni programación. Tras el vencimiento se requiere renovar el alcance local de forma explícita.

- En `datos/reportes/<id>/` se conservan HTML y JSON. El diario SQLite y las entradas firmadas residen en `datos`. El nombre del informe corresponde al número de registro en el diario.
- En `envio-*.privado.json` se conserva el estado del despacho. Si queda pendiente o despachado, contrasta en Actions hora, SHA y número de ejecución antes de reintentar. Si falta el informe tras guardar el ciclo, recupera la vista desde la bitácora siguiendo [Defensa](DEFENSA.md). No borres registros para forzar otro turno.
- Para detener el piloto deja de ejecutar el lanzador y deshabilita el workflow privado. Revisa los trabajos pendientes y los registros efímeros tras una interrupción. Conserva el directorio según la política aprobada. La retirada o rotación de claves requiere conservar primero el acceso a la evidencia histórica.

## Cobertura

El adaptador de Windows lee las tres señales locales de servicio, antivirus y protección en tiempo real de Defender. Un estado recibido acredita señal de ese único equipo. La edad en días se refiere a la última actualización de seguridad reconocida en Win32_QuickFixEngineering en inglés o español. Ese inventario puede omitir actualizaciones. El contador de GitHub corresponde a alertas críticas abiertas de Dependabot del único repositorio de origen. No representa toda la cadena de suministro. Los controles de auditoría y recursos públicos requieren fuentes distintas. Una lectura incompleta permanece sin datos.

## Preparación de otra sede

1. Prepara un directorio nuevo fuera de Git, sin herencia y con acceso exclusivo de la cuenta operadora y SYSTEM. Ejecuta `privado/preparar.ps1 -Directorio $base`. Genera dos claves protegidas con DPAPI de usuario y una plantilla con la clave pública. No guardar las claves en variables persistentes, argumentos o repositorios.
2. En un repositorio privado dedicado de propietario individual instala únicamente `acuse.privado.yml` como `.github/workflows/acuse.yml`. Requiere rama principal main protegida, un solo colaborador, Actions limitado a acciones locales y permisos de token de lectura. Confirma la revisión exacta. El job declara permisos vacíos y no descarga el repositorio. El acceso local de GitHub CLI debe permitir leer alertas del origen, verificar el destino, despachar el workflow y administrar sus ejecutores efímeros.
3. Copia [el TOML de evidencia](../config/evidencia.toml.example) como `evidencia.privado.toml`. Usa `datos = "datos"`, fecha UTC autorizada y un alias por perfil, solo endpoint y nube. Ajusta umbrales con el responsable. Usa una carpeta nueva si cambia la identidad de una fuente.
4. Crea `conexion.privado.json` según este ejemplo ficticio. Las rutas son absolutas, los identificadores son enteros positivos, timeout se expresa en segundos por proceso de consulta (1 a 60), grupo identifica el grupo de ejecutores autorizado. Fija el SHA de main y el digest Linux amd64 de la imagen oficial del runner con Node 24. Descarga esa imagen antes de la primera ejecución.

```json
{
  "python":"C:/ejemplo/python.exe", "gh":"C:/ejemplo/gh.exe",
  "pwsh":"C:/ejemplo/pwsh.exe", "docker":"C:/ejemplo/docker.exe",
  "origen":{"nombre":"ejemplo/laboratorio","id":123},
  "destino":{"nombre":"ejemplo/acuse","id":456},
  "sha":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "imagen":"ghcr.io/actions/actions-runner@sha256:bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
  "grupo":1, "timeout":25
}
```

5. Ejecuta `privado/instalar.ps1 -Directorio $base` desde una copia revisada. Conserva la huella del manifiesto por separado. El lanzador comprueba la copia antes de descifrar la clave. Un administrador o proceso con los permisos de la cuenta local sigue siendo parte de la frontera de confianza.

El único contenido de negocio enviado es un acuse opaco con segundo UTC, HMAC del hash del informe y firma RSA-PSS que incluye ID del destino y SHA. La firma caduca en diez minutos. El ID de ejecución se concilia localmente. El contenedor recibe por entrada estándar una configuración de un uso, sin carpetas ni socket del host. Tiene salida de red. No instalar ejecutores persistentes en el repositorio público.

Para probar el contrato sin usar fuentes reales ejecuta `python -B -m unittest tests.test_privado -v`. La suite cubre dos sedes, pérdida de señal, aislamiento, pausa, repetición, incertidumbre y rechazo de Docker remoto.
