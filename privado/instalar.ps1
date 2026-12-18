param([Parameter(Mandatory)][string]$Directorio)
$ErrorActionPreference = 'Stop'
$origen = Split-Path $PSScriptRoot -Parent
$base = (Resolve-Path -LiteralPath $Directorio).Path
$destino = Join-Path $base 'instalacion'
if (Test-Path -LiteralPath $destino) { throw 'Conserva la instalación previa y prepara una edición separada.' }
$archivos = @(
    'privado/iniciar.ps1','privado/corte.py','privado/entrega.py','privado/equipo.ps1',
    'defensa/__init__.py','defensa/politica.py','defensa/motor.py','defensa/informes.py',
    'defensa/informe.css','defensa/__main__.py','defensa/ci.py',
    'cyber/__init__.py','cyber/base.py','cyber/auditoria.py','cyber/purple.py','cyber/flujo.py',
    'agentes/validar_revision.py','operacion/laboratorio/verificar_ejercicio.py'
)
$hashes = [ordered]@{}
foreach ($ruta in $archivos) {
    $entrada = Join-Path $origen $ruta
    $salida = Join-Path $destino $ruta
    [void][IO.Directory]::CreateDirectory((Split-Path $salida -Parent))
    [IO.File]::Copy($entrada, $salida, $false)
    $hashes[$ruta] = (Get-FileHash -LiteralPath $entrada -Algorithm SHA256).Hash
    if ((Get-FileHash -LiteralPath $salida -Algorithm SHA256).Hash -ne $hashes[$ruta]) { throw 'Copia inconsistente.' }
    (Get-Item -LiteralPath $salida).IsReadOnly = $true
}
$manifiesto = Join-Path $base 'instalacion.privado.json'
$hashes | ConvertTo-Json | Out-File -LiteralPath $manifiesto -Encoding utf8NoBOM -NoClobber
(Get-Item -LiteralPath $manifiesto).IsReadOnly = $true
(Get-FileHash -LiteralPath $manifiesto -Algorithm SHA256).Hash
