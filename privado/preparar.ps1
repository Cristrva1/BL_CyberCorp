# Ejecutar solo en un directorio nuevo con permisos privados, fuera del proyecto.
param([Parameter(Mandatory)][string]$Directorio)
$ErrorActionPreference = 'Stop'
$dir = (Resolve-Path -LiteralPath $Directorio).Path
$acl = Get-Acl -LiteralPath $dir
$yo = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
if (-not $acl.AreAccessRulesProtected -or (Get-ChildItem -LiteralPath $dir -Force) -or
    ($acl.GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier]) |
        Where-Object { $_.IdentityReference.Value -notin @($yo,'S-1-5-18') })) { throw 'Revisa aislamiento y permisos.' }
$rsa = [Security.Cryptography.RSA]::Create(3072)
try {
    $plantilla = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'acuse.yml.example') -Raw
    $publica = [Convert]::ToBase64String($rsa.ExportSubjectPublicKeyInfo())
    $firma = $rsa.ExportPkcs8PrivateKey()
    $clave = [Security.Cryptography.RandomNumberGenerator]::GetBytes(32)
    foreach ($par in @{ 'firma.dpapi' = $firma; 'clave.dpapi' = $clave }.GetEnumerator()) {
        $cifrado = [Security.Cryptography.ProtectedData]::Protect($par.Value,$null,'CurrentUser')
        [IO.File]::WriteAllBytes((Join-Path $dir $par.Key), $cifrado)
    }
    [IO.File]::WriteAllText((Join-Path $dir 'acuse.privado.yml'), $plantilla.Replace('__PUBLICA_DER__',$publica))
} finally {
    $rsa.Dispose()
    if ($firma) { [Array]::Clear($firma) }
    if ($clave) { [Array]::Clear($clave) }
}
