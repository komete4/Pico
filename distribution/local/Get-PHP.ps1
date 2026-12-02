# Download a pinned official PHP archive for the separate prerequisite profile.
# MIT. Does not install Microsoft software, accept an EULA, or modify the web.
[CmdletBinding()]
param(
    [ValidateSet('en', 'es')][string]$Language = 'en',
    [switch]$AsLibrary
)

# The launcher loads only this function, avoiding child PowerShell processes and
# script-level exit/variable side effects. Direct use remains available for tests
# or optional preparation; it is no longer a required user step.
function Invoke-PicoPHPSetup {
[CmdletBinding()]
param([ValidateSet('en', 'es')][string]$Language = 'en')
Set-StrictMode -Version 2.0
$ErrorActionPreference = 'Stop'
$url = 'https://downloads.php.net/~windows/releases/php-8.4.28-nts-Win32-vs17-x64.zip'
$archiveSha = 'c1f9280588b7b6ad7b518969022f0b0175f106fab9d0639ad0e4ce7cd47ac1ed'
$expected = @{
    'php.exe' = 'd6be04fdd19d9c07ae6fbdbb221c78c65dee6e1508cb3bb3572cc48598e2483c'
    'php8.dll' = '55a2383e420109ffb14ba474f0a01d91a1459d749458d2055f630803bcc04cc1'
    'ext/php_mbstring.dll' = 'cc9cc6f41eb9f516d0684157fe3883a1ce8b8a16b959ef543b5b49dfe186113f'
    'license.txt' = '098bdc5b9808fc16bef4b7154e876ac08ca249549727cde3b3f3f3b431e27cca'
    'readme-redist-bins.txt' = 'c24722e9e3c627e3c7e8a5efd50c5c0aa1d9f689c3e03dc28a632f1f6218ca5e'
    'README.md' = 'cce8d193f06662986ef167d7a743e6542a8b72c5c3cd3023a2f2710720500dee'
    'snapshot.txt' = '0a40c85fea44b0c0906c957ef99946f93bda23338af822850c401f018d76f553'
}
$messages = @{
    en = @{
        profile = 'Use the separate official-inputs Pico candidate. Its runtime profile is missing or invalid.'
        prerequisite = 'Windows 11 x64 and a compatible Microsoft Visual C++ x64 runtime must already be installed (tested minimum 14.44.35211.0). Obtain it from https://aka.ms/vs/17/release/vc_redist.x64.exe; that installer may require administrator approval. This script does not install or copy it.'
        downloading = 'Downloading PHP 8.4.28 x64 directly from php.net. Internet is required for this first setup.'
        downloadFailed = 'PHP could not be downloaded. Check your Internet connection and start Pico again. Partial setup files are removed automatically.'
        busy = 'Another Pico window is preparing PHP in this folder. Wait for it to finish, then retry.'
        foreign = 'The PHP destination is incomplete, modified or foreign. Nothing was replaced. Use a fresh candidate folder; keep your web separately.'
        badHash = 'The official PHP archive checksum does not match. Nothing was extracted or run. Use a fresh candidate folder.'
        already = 'The pinned PHP files and notices are already present and verified. Your web was kept.'
        ready = 'PHP is ready. Pico can now start. Your web was not changed.'
    }
    es = @{
        profile = 'Usa el candidato separado de Pico con fuentes oficiales. Falta su perfil de runtime o no es valido.'
        prerequisite = 'Windows 11 x64 y un runtime Microsoft Visual C++ x64 compatible deben estar ya instalados (minimo probado 14.44.35211.0). Obtenlo de https://aka.ms/vs/17/release/vc_redist.x64.exe; ese instalador puede pedir permiso de administrador. Este script no lo instala ni lo copia.'
        downloading = 'Descargando PHP 8.4.28 x64 directamente de php.net. Esta primera preparacion necesita Internet.'
        downloadFailed = 'No se ha podido descargar PHP. Comprueba Internet e inicia Pico otra vez. Los archivos parciales se eliminan automaticamente.'
        busy = 'Otra ventana de Pico esta preparando PHP en esta carpeta. Espera a que termine y reintentalo.'
        foreign = 'La carpeta PHP esta incompleta, modificada o es ajena. No se ha reemplazado nada. Usa una carpeta nueva del candidato y conserva tu web aparte.'
        badHash = 'El hash del ZIP oficial de PHP no coincide. No se ha extraido ni ejecutado nada. Usa una copia nueva del candidato.'
        already = 'Los archivos y avisos PHP fijados ya estan presentes y verificados. Tu web se conserva.'
        ready = 'PHP preparado. Pico ya puede iniciarse. Tu web no se ha modificado.'
    }
}
$text = $messages[$Language]
$cache = Join-Path $PSScriptRoot 'downloads'
$work = Join-Path $cache '.pico-php-setup'
$ownerMarker = "Pico official PHP setup v1`n"
$state = @{ owned = $false; setupLock = $null }

function Get-PicoHash([string]$Path) {
    # Do not depend on PowerShell module discovery or the inherited PSModulePath.
    $stream = [IO.File]::OpenRead($Path)
    $algorithm = [Security.Cryptography.SHA256]::Create()
    try { return ([BitConverter]::ToString($algorithm.ComputeHash($stream))).Replace('-', '').ToLowerInvariant() }
    finally { $algorithm.Dispose(); $stream.Dispose() }
}
function Test-PicoNoLink([string]$Path) {
    return -not (([IO.File]::GetAttributes($Path) -band [IO.FileAttributes]::ReparsePoint) -ne 0)
}
function Remove-PicoOwnedWork {
    # A previous process may have been closed during download. Recover only this
    # exact owned work tree, under an exclusive setup lock. Never follow links.
    $resolved = [IO.Path]::GetFullPath($work)
    $expectedRoot = [IO.Path]::GetFullPath((Join-Path $cache '.pico-php-setup'))
    if (-not $resolved.Equals($expectedRoot, [StringComparison]::OrdinalIgnoreCase) `
            -or -not [IO.Directory]::Exists($resolved) -or -not (Test-PicoNoLink $resolved)) { throw $text.foreign }
    $owner = Join-Path $resolved 'owner.txt'
    if (-not [IO.File]::Exists($owner) -or -not (Test-PicoNoLink $owner) `
            -or [IO.File]::ReadAllText($owner) -cne $ownerMarker) { throw $text.foreign }
    $pending = New-Object 'Collections.Generic.Stack[string]'
    $pending.Push($resolved)
    while ($pending.Count -gt 0) {
        foreach ($entry in [IO.Directory]::GetFileSystemEntries($pending.Pop())) {
            $attributes = [IO.File]::GetAttributes($entry)
            if (($attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) { throw $text.foreign }
            if (($attributes -band [IO.FileAttributes]::Directory) -ne 0) { $pending.Push($entry) }
        }
    }
    Remove-Item -LiteralPath $resolved -Recurse -Force
}
function Install-PicoPHP {
    $marker = Join-Path $PSScriptRoot 'system-runtime.json'
    try { $profile = [IO.File]::ReadAllText($marker) | ConvertFrom-Json }
    catch { throw $text.profile }
    if ($profile.profile -ne 'official-php-system-crt' -or $profile.php.version -ne '8.4.28' `
            -or $profile.php.archive_sha256 -ne $archiveSha -or $profile.php.archive_url -ne $url `
            -or $profile.minimum_windows_build -ne 22000 `
            -or $profile.required_system_crt.minimum_version -ne '14.44.35211.0') { throw $text.profile }
    if (-not [Environment]::Is64BitOperatingSystem -or -not [Environment]::Is64BitProcess `
            -or [Environment]::OSVersion.Version.Build -lt 22000) { throw $text.prerequisite }
    $systemCrt = Join-Path ([Environment]::SystemDirectory) 'vcruntime140.dll'
    if (-not [IO.File]::Exists($systemCrt)) { throw $text.prerequisite }
    $bytes = [IO.File]::ReadAllBytes($systemCrt)
    $pe = if ($bytes.Length -ge 64) { [BitConverter]::ToInt32($bytes, 60) } else { -1 }
    if ($pe -lt 0 -or $pe + 6 -gt $bytes.Length `
            -or [BitConverter]::ToUInt32($bytes, $pe) -ne 0x4550 `
            -or [BitConverter]::ToUInt16($bytes, $pe + 4) -ne 0x8664) { throw $text.prerequisite }
    $version = [version]([Diagnostics.FileVersionInfo]::GetVersionInfo($systemCrt).FileVersion -replace ' .*$', '')
    if ($version -lt [version]'14.44.35211.0') { throw $text.prerequisite }

    if (Test-Path -LiteralPath $cache) {
        if (-not [IO.Directory]::Exists($cache) -or -not (Test-PicoNoLink $cache)) { throw $text.foreign }
    } else { [IO.Directory]::CreateDirectory($cache) | Out-Null }
    $lockPath = Join-Path $cache '.pico-php-setup.lock'
    if ((Test-Path -LiteralPath $lockPath) -and (-not [IO.File]::Exists($lockPath) `
            -or -not (Test-PicoNoLink $lockPath))) { throw $text.foreign }
    try { $state.setupLock = [IO.File]::Open($lockPath, [IO.FileMode]::OpenOrCreate, [IO.FileAccess]::ReadWrite, [IO.FileShare]::None) }
    catch [IO.IOException] { throw $text.busy }
    if (Test-Path -LiteralPath $work) { Remove-PicoOwnedWork }

    $destination = Join-Path $PSScriptRoot 'php'
    if (Test-Path -LiteralPath $destination) {
        if (-not [IO.Directory]::Exists($destination) -or -not (Test-PicoNoLink $destination)) { throw $text.foreign }
        # Reject foreign directories before recursion, including junctions. Only
        # the known extension directory is part of this minimal PHP selection.
        foreach ($child in @(Get-ChildItem -LiteralPath $destination -Force)) {
            if (-not (Test-PicoNoLink $child.FullName)) { throw $text.foreign }
            if ($child.PSIsContainer) {
                if ($child.Name -cne 'ext') { throw $text.foreign }
                foreach ($extension in @(Get-ChildItem -LiteralPath $child.FullName -Force)) {
                    if ($extension.PSIsContainer -or -not (Test-PicoNoLink $extension.FullName)) { throw $text.foreign }
                }
            }
        }
        $files = @(Get-ChildItem -LiteralPath $destination -File -Recurse -Force)
        $names = @($files | ForEach-Object { $_.FullName.Substring($destination.Length + 1).Replace('\', '/') } | Sort-Object)
        $wanted = @(@($expected.Keys) + 'install-receipt.json' | Sort-Object)
        if (($names -join '|') -ne ($wanted -join '|')) { throw $text.foreign }
        foreach ($entry in $expected.GetEnumerator()) {
            $path = Join-Path $destination $entry.Key
            if (-not (Test-PicoNoLink $path) -or (Get-PicoHash $path) -ne $entry.Value) { throw $text.foreign }
        }
        try { $receipt = [IO.File]::ReadAllText((Join-Path $destination 'install-receipt.json')) | ConvertFrom-Json }
        catch { throw $text.foreign }
        if ($receipt.archive_sha256 -ne $archiveSha -or $receipt.archive_url -ne $url) { throw $text.foreign }
        Write-Host $text.already
        return
    }

    [IO.Directory]::CreateDirectory($work) | Out-Null
    [IO.File]::WriteAllText((Join-Path $work 'owner.txt'), $ownerMarker, (New-Object Text.UTF8Encoding($false)))
    $state.owned = $true
    $archive = Join-Path $cache 'php-8.4.28-nts-Win32-vs17-x64.zip'
    if ([IO.File]::Exists($archive)) {
        if (-not (Test-PicoNoLink $archive) -or (Get-PicoHash $archive) -ne $archiveSha) { throw $text.badHash }
    } else {
        $download = Join-Path $work 'archive.partial'
        Write-Host $text.downloading
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        $client = New-Object Net.WebClient
        $task = $null
        try {
            $task = $client.DownloadFileTaskAsync([Uri]$url, $download)
            # The async operation plus short pipeline waits makes Ctrl+C
            # cancellable. Closing the window is recovered on the next start.
            while (-not $task.IsCompleted) { Start-Sleep -Milliseconds 100 }
            $task.GetAwaiter().GetResult()
        } catch { throw ($text.downloadFailed + ' ' + $_.Exception.GetBaseException().Message) }
        finally {
            if ($null -ne $task -and -not $task.IsCompleted) {
                $client.CancelAsync()
                try { [void]$task.Wait(2000) } catch { }
            }
            $client.Dispose()
        }
        if ((Get-PicoHash $download) -ne $archiveSha) { throw $text.badHash }
        [IO.File]::Move($download, $archive)
    }
    # The entire immutable archive hash is verified before ZipArchive is opened.
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $zipped = [IO.Compression.ZipFile]::OpenRead($archive)
    try {
        $seen = @{}
        foreach ($item in $zipped.Entries) {
            $name = $item.FullName
            $parts = $name.Split('/')
            $kind = (($item.ExternalAttributes -shr 16) -band 61440)
            if ($name.StartsWith('/') -or $name.Contains('\') -or $name.Contains(':') -or $name.Contains([char]0) `
                    -or ($parts -contains '..') -or $seen.ContainsKey($name.ToLowerInvariant()) `
                    -or $kind -notin @(0, 32768, 16384)) { throw 'Unsafe or duplicate official PHP ZIP entry.' }
            $seen[$name.ToLowerInvariant()] = $true
        }
        $stage = Join-Path $work 'php'
        [IO.Directory]::CreateDirectory($stage) | Out-Null
        foreach ($entry in $expected.GetEnumerator()) {
            $member = $zipped.GetEntry($entry.Key)
            if ($null -eq $member -or $member.FullName.EndsWith('/')) { throw 'Required PHP member is missing.' }
            $target = Join-Path $stage $entry.Key
            [IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($target)) | Out-Null
            $source = $member.Open()
            $file = [IO.File]::Open($target, [IO.FileMode]::CreateNew)
            try { $source.CopyTo($file) } finally { $file.Dispose(); $source.Dispose() }
            if ((Get-PicoHash $target) -ne $entry.Value) { throw $text.badHash }
        }
    } finally { $zipped.Dispose() }
    $receipt = [ordered]@{ archive_url = $url; archive_sha256 = $archiveSha; php_version = '8.4.28';
        downloaded_by = 'Pico user, directly from official PHP HTTPS source'; selected_files_sha256 = $expected;
        microsoft_installer_run = $false; system_crt_version = $version.ToString(); prepared_at_utc = [DateTime]::UtcNow.ToString('o') }
    [IO.File]::WriteAllText((Join-Path $stage 'install-receipt.json'), ($receipt | ConvertTo-Json -Depth 4), (New-Object Text.UTF8Encoding($false)))
    [IO.Directory]::Move($stage, $destination)
    Write-Host $text.ready
}
try { Install-PicoPHP }
finally {
    try { if ($state.owned -and (Test-Path -LiteralPath $work)) { Remove-PicoOwnedWork } }
    finally { if ($null -ne $state.setupLock) { $state.setupLock.Dispose() } }
}
}

if (-not $AsLibrary) {
    try { Invoke-PicoPHPSetup -Language $Language }
    catch { [Console]::Error.WriteLine('Pico PHP: ' + $_.Exception.Message); exit 1 }
}
