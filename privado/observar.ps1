# PowerShell 7 en Windows. Directorio nuevo fuera del repositorio y del piloto.
param(
    [Parameter(Mandatory)][string]$Directorio,
    [Parameter(Mandatory)][string]$Piloto,
    [string]$Plantilla,
    [datetimeoffset]$Hasta,
    [string]$Rama,
    [string]$Workflow,
    [ValidateSet('desktop-linux','default')][string]$Contexto,
    [string]$Agregados = '{}'
)
$ErrorActionPreference = 'Stop'
try {
    $raiz = Split-Path $PSScriptRoot -Parent
    $dir = [IO.Path]::GetFullPath($Directorio)
    $base = (Resolve-Path -LiteralPath $Piloto).Path
    $yo = [Security.Principal.WindowsIdentity]::GetCurrent().User
    if ($dir.StartsWith('\\') -or $base.StartsWith('\\') -or
        $dir.StartsWith($raiz, [StringComparison]::OrdinalIgnoreCase) -or
        $dir.StartsWith($base, [StringComparison]::OrdinalIgnoreCase)) { throw }
    $llave = Join-Path $dir 'lector.dpapi'
    $manifest = Join-Path $dir 'version.privado.json'
    $parametros = @($dir, $base)
    $python = (Get-Command python.exe -CommandType Application | Select-Object -First 1).Source
    if ($Plantilla) {
        if ((Test-Path -LiteralPath $dir) -or -not $Rama -or -not $Workflow -or -not $Contexto -or
            $Hasta -le [datetimeoffset]::UtcNow) { throw }
        $acl = [Security.AccessControl.DirectorySecurity]::new()
        $acl.SetAccessRuleProtection($true,$false)
        foreach ($sid in @($yo,[Security.Principal.SecurityIdentifier]::new('S-1-5-18'))) {
            $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new(
                $sid,'FullControl','ContainerInherit,ObjectInherit','None','Allow'))
        }
        [IO.FileSystemAclExtensions]::Create([IO.DirectoryInfo]::new($dir),$acl)
    }
    $acl = Get-Acl -LiteralPath $dir
    if (-not $acl.AreAccessRulesProtected -or (Get-Item -LiteralPath $dir).LinkType -or
        ($acl.GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier]) |
         Where-Object { $_.IdentityReference.Value -notin @($yo.Value,'S-1-5-18') })) { throw }
    $archivos = @('privado/observacion.py','privado/proveedores.mjs','privado/corte.py','privado/cuentas.ps1','privado/equipo.ps1',
                  'privado/observar.ps1','cyber/base.py','cyber/__init__.py','cyber/auditoria.py',
                  'cyber/flujo.py','cyber/purple.py','defensa/politica.py','defensa/motor.py',
                  'defensa/informes.py','defensa/__init__.py','defensa/informe.css',
                  'agentes/validar_revision.py','operacion/laboratorio/verificar_ejercicio.py')
    $huellas = [ordered]@{}
    foreach ($archivo in $archivos) {
        $huellas[$archivo] = (Get-FileHash -LiteralPath (Join-Path $raiz $archivo)).Hash
    }
    $huellas['conexion'] = (Get-FileHash -LiteralPath (Join-Path $base 'conexion.privado.json')).Hash
    $huellas['alcance'] = (Get-FileHash -LiteralPath (Join-Path $base 'evidencia.privado.toml')).Hash
    $politica = Join-Path $dir 'evidencia.privado.toml'
    if ($Plantilla) {
        $toml = [IO.File]::ReadAllText((Resolve-Path -LiteralPath $Plantilla).Path)
        [IO.File]::WriteAllText($politica, $toml.Replace('2000-01-01T00:00:00Z',$Hasta.UtcDateTime.ToString('yyyy-MM-ddTHH:mm:ssZ')))
        $clave = [Security.Cryptography.RandomNumberGenerator]::GetBytes(32)
        [IO.File]::WriteAllBytes($llave,[Security.Cryptography.ProtectedData]::Protect($clave,$null,'CurrentUser'))
        $parametros += @($Rama,$Workflow,$Contexto)
    }
    $huellas['politica'] = (Get-FileHash -LiteralPath $politica).Hash
    $huellas['llave'] = (Get-FileHash -LiteralPath $llave).Hash
    if (-not $Plantilla) {
        $huellas['origen'] = (Get-FileHash -LiteralPath (Join-Path $dir 'origen.privado.json')).Hash
        if (($huellas | ConvertTo-Json -Compress) -cne [IO.File]::ReadAllText($manifest)) { throw }
        $clave = [Security.Cryptography.ProtectedData]::Unprotect([IO.File]::ReadAllBytes($llave),$null,'CurrentUser')
    }
    try {
        $resultado = @([Convert]::ToHexString($clave), $Agregados) |
            & $python -I -S -B (Join-Path $PSScriptRoot 'observacion.py') @parametros 2>$null
        if ($LASTEXITCODE -ne 0) { throw }
    } finally { [Array]::Clear($clave) }
    if ($Plantilla) {
        $huellas['origen'] = (Get-FileHash -LiteralPath (Join-Path $dir 'origen.privado.json')).Hash
        [IO.File]::WriteAllText($manifest, ($huellas | ConvertTo-Json -Compress))
        Write-Output 'Origen vinculado. Aún sin corte.'
    } else { Write-Output $resultado }
} catch {
    Write-Output 'Operación incompleta. Verifica versión, permisos, alcance e intervalo antes de repetir.'
    exit 1
}
