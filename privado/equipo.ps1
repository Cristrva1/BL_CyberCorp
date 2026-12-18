# Solo devuelve tres métricas del equipo local. No iniciar servicios ni actualizar.
$ErrorActionPreference = 'Stop'
$WarningPreference = 'SilentlyContinue'
$ProgressPreference = 'SilentlyContinue'
$estado = @{ proteccion_activa = $null; parches_dias = $null; equipos_sin_senal = $null }
try {
    $mp = Get-MpComputerStatus
    if ($mp.AMServiceEnabled -is [bool] -and $mp.AntivirusEnabled -is [bool] -and
        $mp.RealTimeProtectionEnabled -is [bool]) {
        $estado.proteccion_activa = $mp.AMServiceEnabled -and $mp.AntivirusEnabled -and $mp.RealTimeProtectionEnabled
        $estado.equipos_sin_senal = 0
    }
} catch { }
try {
    $ultimo = Get-CimInstance -ClassName Win32_QuickFixEngineering -Property Description,InstalledOn |
        Where-Object { $_.Description -in 'Security Update','Actualización de seguridad' -and $_.InstalledOn -is [datetime] } |
        Sort-Object InstalledOn -Descending | Select-Object -First 1
    if ($ultimo -and $ultimo.InstalledOn.Date -le [datetime]::Today) {
        $estado.parches_dias = ([datetime]::Today - $ultimo.InstalledOn.Date).Days
    }
} catch { }
$estado | ConvertTo-Json -Compress
