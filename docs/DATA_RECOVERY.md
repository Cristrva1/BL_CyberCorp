# Conservación y recuperación del aula

## Qué se protege

El esquema SQLite 1 mantiene una sede y sus eventos por espacio. Cada comando comprueba la versión dentro de una transacción de escritura. La práctica se reconstruye a partir de los eventos. Solo se admite esta versión de esquema. Ningún comando migra o reemplaza una base existente. La copia del lead temporal en REC-01 y el respaldo del aula tienen propósitos distintos.

White controla el acceso al directorio local. Al cerrar cada expediente debe decidir si conservarlo, registrar fuera de la aplicación cualquier transferencia, revisar el plazo de la copia y guardar las huellas por un canal independiente. No hay purga automática ni auditoría de lecturas del sistema operativo. La cadena SHA-256 detecta incoherencias respecto a su referencia. Un administrador con escritura podría regenerar la cadena. Para detectar sustitución o truncamiento conserva externamente el resumen de confianza de cada copia.

## Exportación individual

En Cobertura o Bitácora descarga el último expediente del espacio. En PowerShell desde la raíz sustituye la ruta por el JSON descargado. Para comprobar el ejemplo de esta edición utiliza

```powershell
python -B -m cyber verificar docs/evidencia/practica.json
```

El verificador coteja la huella del cuerpo, encadenamiento, pertenencia y proyección contra la misma edición. Un expediente posterior al primero arranca en su versión global y conserva solo la referencia SHA al anterior. Una versión histórica exige la edición de su acta para reproducir el informe. El JSON no importa datos al aula.

## Copia y restauración sin reemplazar el origen

Utiliza un sistema de archivos local con soporte para enlaces duros, como NTFS. La copia temporal se crea junto al destino, se valida y solo entonces se publica con nombre exclusivo. El ejemplo usa un destino nuevo en la misma PC para practicar. Una copia para continuidad debe conservarse en almacenamiento independiente autorizado.

```powershell
python -B -m cyber respaldar .local/respaldo-01.sqlite3
Get-FileHash -Algorithm SHA256 .local/respaldo-01.sqlite3
python -B -m cyber --config config/recuperacion.toml restaurar .local/respaldo-01.sqlite3
python -B -m cyber --config config/recuperacion.toml servir
```

[Recuperación](../config/recuperacion.toml) conserva la sede y los espacios de aula, usa otra carpeta y puerto. Para otra sede duplica su TOML con un directorio nuevo y cambia solo el puerto y el destino. Compara primero la huella de la copia con la conservada al obtenerla. Tras restaurar, abre el puerto indicado, comprueba último ID, versión, hora, decisiones y cobertura en cada grupo. Registra duración y cualquier evento posterior al corte. Detén la instancia de prueba con Ctrl+C. La base inicial sigue intacta. Vuelve a su configuración para regresar al estado de partida.

Una interrupción no autoriza repetir a ciegas. Si el destino existe, revisa su integridad con el procedimiento de arranque aislado y compara recuentos. Para otro ensayo elige un directorio nuevo. Un error de versión, huella o sede requiere revisar la copia y el software de origen antes de continuar.
