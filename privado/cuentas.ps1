# Solo salen dos agregados. No devolver objetos, nombres ni identificadores.
$ErrorActionPreference = 'Stop'
$WarningPreference = 'SilentlyContinue'
$usuarios = @(Get-LocalUser)
if (-not $usuarios.Count) { throw 'Inventario incompleto.' }
$ahora = [datetime]::Now
$invitado = @($usuarios | Where-Object { $_.SID.Value -match '-501$' })
$datos = @{
    activas_caducadas = @($usuarios | Where-Object {
        $_.Enabled -and $null -ne $_.AccountExpires -and $_.AccountExpires -le $ahora
    }).Count
}
if ($invitado.Count -eq 1) { $datos.invitado_habilitado = $invitado[0].Enabled }
$datos | ConvertTo-Json -Compress
