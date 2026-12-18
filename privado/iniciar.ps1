param([Parameter(Mandatory)][string]$Directorio, [switch]$Enviar)
$ErrorActionPreference = 'Stop'
try {
    $dir = (Resolve-Path -LiteralPath $Directorio).Path
    $acl = Get-Acl -LiteralPath $dir
    $yo = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
    if (-not $acl.AreAccessRulesProtected -or ($acl.GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier]) |
        Where-Object { $_.IdentityReference.Value -notin @($yo,'S-1-5-18') })) { throw }
    $instalacion = Join-Path $dir 'instalacion'
    if ($PSScriptRoot -ne (Join-Path $instalacion 'privado')) { throw }
    $hashes = Get-Content -Raw -LiteralPath (Join-Path $dir 'instalacion.privado.json') | ConvertFrom-Json -AsHashtable
    $archivos = @(Get-ChildItem -LiteralPath $instalacion -File -Recurse -Force)
    if ($hashes.Count -ne $archivos.Count) { throw }
    foreach ($archivo in $archivos) {
        $ruta = [IO.Path]::GetRelativePath($instalacion, $archivo.FullName).Replace('\','/')
        if ($archivo.LinkType -or (Get-FileHash -LiteralPath $archivo.FullName).Hash -ne $hashes[$ruta]) { throw }
    }
    $conexion = Get-Content -Raw -LiteralPath (Join-Path $dir 'conexion.privado.json') | ConvertFrom-Json
    $python = $conexion.python
    if (-not [IO.Path]::IsPathFullyQualified($python) -or -not (Test-Path -LiteralPath $python -PathType Leaf)) { throw }
    $script = Join-Path $PSScriptRoot 'corte.py'
    $bytes = [IO.File]::ReadAllBytes((Join-Path $dir 'clave.dpapi'))
    $clave = [Security.Cryptography.ProtectedData]::Unprotect($bytes,$null,'CurrentUser')
    try {
        $recibo = [Convert]::ToHexString($clave) | & $python -I -S -B $script $dir evaluar 2>$null
        if ($LASTEXITCODE -ne 0 -or $recibo -cnotmatch '\Av1\|[0-9]+\|[a-f0-9]{40}\|[0-9]{10}\|[a-f0-9]{64}\z') { throw }
    } finally { [Array]::Clear($clave) }
    Write-Output 'Corte local registrado y verificado.'
    if ($Enviar) {
        $rsa = [Security.Cryptography.RSA]::Create()
        $bytes = [IO.File]::ReadAllBytes((Join-Path $dir 'firma.dpapi'))
        $key = [Security.Cryptography.ProtectedData]::Unprotect($bytes,$null,'CurrentUser')
        try {
            $rsa.ImportPkcs8PrivateKey($key,[ref]$null)
            $firma = $rsa.SignData([Text.Encoding]::ASCII.GetBytes($recibo),
                [Security.Cryptography.HashAlgorithmName]::SHA256,[Security.Cryptography.RSASignaturePadding]::Pss)
        } finally { $rsa.Dispose(); [Array]::Clear($key) }
        $id = "$recibo|$([Convert]::ToBase64String($firma))" | & $python -I -S -B $script $dir enviar 2>$null
        if ($LASTEXITCODE -ne 0 -or $id -notmatch '\A[0-9]+\z') { throw }
        Write-Output "Ejecución privada registrada en GitHub ($id)."
    }
} catch {
    Write-Output 'Operación incompleta. Revisa la bitácora local y los acuses en Actions antes de repetir.'
    exit 1
}
