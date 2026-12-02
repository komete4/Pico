# Pico Local launcher for Windows x64. MIT. Internal review prototype.
# No installation or persistent machine configuration is performed.
[CmdletBinding()]
param(
    [ValidateSet('en', 'es')][string]$Language = 'en',
    [switch]$NoBrowser
)

$Port = 8139
Set-StrictMode -Version 2.0
$ErrorActionPreference = 'Stop'

$messages = @{
    en = @{
        starting = 'Starting Pico Local (internal review prototype)...'
        occupied = 'Port {0} is already in use or reserved. Close the program using it, then retry. Pico has not stopped any other process.'
        unsupported = 'Pico Local requires 64-bit Windows and 64-bit Windows PowerShell.'
        missing = 'Required kit file is missing: {0}. Extract the complete Pico Local ZIP again in a new folder.'
        runtime = 'The supplied PHP runtime could not start correctly. See {0}. No server was left running.'
        timeout = 'Pico did not respond within 15 seconds. See {0}. No server was left running.'
        editor = 'Edit Markdown here: {0}'
        refresh = 'Save your Markdown file, then refresh the browser to see the change.'
        stop = 'Press Enter to stop Pico. Ctrl+C or closing this window also stops this Pico instance.'
        stopped = 'Pico stopped. Your content and configuration were kept.'
        profile = 'The official-inputs profile is invalid or unsupported. Extract a fresh complete candidate.'
        systemCrt = 'This profile needs Windows 11 x64 and a compatible Microsoft Visual C++ x64 runtime already installed (tested minimum 14.44.35211.0). Obtain it from https://aka.ms/vs/17/release/vc_redist.x64.exe; its installer may require administrator approval. Pico does not install or copy it.'
        systemStarting = 'Starting Pico Local (official PHP / installed Microsoft runtime; review candidate)...'
        preparePhp = 'PHP has not been prepared. Close this window and double-click Get PHP.cmd with Internet access, then retry Start Pico.cmd. This separate candidate does not include PHP.'
    }
    es = @{
        starting = 'Iniciando Pico Local (prototipo interno para revision)...'
        occupied = 'El puerto {0} ya esta ocupado o reservado. Cierra el programa que lo utiliza e intentalo de nuevo. Pico no ha detenido ningun otro proceso.'
        unsupported = 'Pico Local necesita Windows de 64 bits y Windows PowerShell de 64 bits.'
        missing = 'Falta un archivo del kit: {0}. Extrae otra vez el ZIP completo de Pico Local en una carpeta nueva.'
        runtime = 'El PHP incluido no ha podido arrancar correctamente. Consulta {0}. No se ha dejado ningun servidor en marcha.'
        timeout = 'Pico no ha respondido en 15 segundos. Consulta {0}. No se ha dejado ningun servidor en marcha.'
        editor = 'Edita tus Markdown aqui: {0}'
        refresh = 'Guarda el Markdown y actualiza el navegador para ver el cambio.'
        stop = 'Pulsa Intro para detener Pico. Ctrl+C o cerrar esta ventana tambien detiene esta instancia de Pico.'
        stopped = 'Pico detenido. Tu contenido y configuracion se conservan.'
        profile = 'El perfil de fuentes oficiales no es valido o no esta soportado. Extrae una copia completa nueva del candidato.'
        systemCrt = 'Este perfil necesita Windows 11 x64 y un runtime Microsoft Visual C++ x64 compatible ya instalado (minimo probado 14.44.35211.0). Obtenlo de https://aka.ms/vs/17/release/vc_redist.x64.exe; su instalador puede pedir permiso de administrador. Pico no lo instala ni lo copia.'
        systemStarting = 'Iniciando Pico Local (PHP oficial / runtime Microsoft instalado; candidato de revision)...'
        preparePhp = 'Falta preparar PHP. Cierra esta ventana y haz doble clic en Obtener PHP.cmd con Internet; despues reintenta Iniciar Pico.cmd. Este candidato separado no incluye PHP.'
    }
}
$text = $messages[$Language]
$server = $null
$preflight = $null
$job = $null
$exitCode = 0

# Only fixed arguments and absolute local paths are passed to php.exe. Windows
# file names cannot contain quotes; quoting paths preserves spaces and accents.
function Quote-PicoArgument([string]$Value) {
    if ($Value.Contains('"') -or $Value.EndsWith('\')) {
        throw 'Unexpected quoted or trailing-backslash process argument.'
    }
    return '"' + $Value + '"'
}

function Start-PicoProcess([string[]]$Arguments, [string]$LogPrefix) {
    $argumentLine = ($Arguments | ForEach-Object { Quote-PicoArgument $_ }) -join ' '
    return Start-Process -FilePath $php -ArgumentList $argumentLine `
        -WorkingDirectory $phpDirectory -WindowStyle Hidden -PassThru `
        -RedirectStandardOutput ($LogPrefix + '.out.log') `
        -RedirectStandardError ($LogPrefix + '.err.log')
}

try {
    if (-not [Environment]::Is64BitOperatingSystem -or -not [Environment]::Is64BitProcess) {
        throw $text.unsupported
    }
    $root = [IO.Directory]::GetParent($PSScriptRoot).FullName
    $web = Join-Path $root 'web'
    $phpDirectory = Join-Path $PSScriptRoot 'php'
    $php = Join-Path $phpDirectory 'php.exe'
    $extensions = Join-Path $phpDirectory 'ext'
    $router = Join-Path $PSScriptRoot 'preview.php'
    # A separate, explicit profile may use the installed Windows runtime. The
    # original internal kit remains strict: no marker means app-local CRT.
    $profilePath = Join-Path $PSScriptRoot 'system-runtime.json'
    $systemRuntime = [IO.File]::Exists($profilePath)
    if ($systemRuntime) {
        try { $profile = [IO.File]::ReadAllText($profilePath) | ConvertFrom-Json }
        catch { throw $text.profile }
        if ($profile.profile -ne 'official-php-system-crt' -or $profile.php.version -ne '8.4.28' `
                -or $profile.php.archive_sha256 -ne 'c1f9280588b7b6ad7b518969022f0b0175f106fab9d0639ad0e4ce7cd47ac1ed' `
                -or $profile.minimum_windows_build -ne 22000 `
                -or $profile.required_system_crt.minimum_version -ne '14.44.35211.0') { throw $text.profile }
        if ([Environment]::OSVersion.Version.Build -lt 22000) { throw $text.systemCrt }
        $systemCrt = Join-Path ([Environment]::SystemDirectory) 'vcruntime140.dll'
        if (-not [IO.File]::Exists($systemCrt)) { throw $text.systemCrt }
        $crtBytes = [IO.File]::ReadAllBytes($systemCrt)
        $pe = if ($crtBytes.Length -ge 64) { [BitConverter]::ToInt32($crtBytes, 60) } else { -1 }
        if ($pe -lt 0 -or $pe + 6 -gt $crtBytes.Length `
                -or [BitConverter]::ToUInt32($crtBytes, $pe) -ne 0x4550 `
                -or [BitConverter]::ToUInt16($crtBytes, $pe + 4) -ne 0x8664) { throw $text.systemCrt }
        $crtVersion = [version]([Diagnostics.FileVersionInfo]::GetVersionInfo($systemCrt).FileVersion -replace ' .*$', '')
        if ($crtVersion -lt [version]'14.44.35211.0') { throw $text.systemCrt }
        if ([IO.File]::Exists((Join-Path $phpDirectory 'vcruntime140.dll'))) {
            throw 'The installed-runtime profile must not contain an app-local Microsoft CRT DLL. Use a fresh candidate folder.'
        }
    }
    $requiredFiles = @($php, (Join-Path $phpDirectory 'php8.dll'),
            (Join-Path $extensions 'php_mbstring.dll'), $router,
            (Join-Path $web 'index.php'), (Join-Path $web 'vendor\autoload.php'))
    if (-not $systemRuntime) { $requiredFiles += (Join-Path $phpDirectory 'vcruntime140.dll') }
    foreach ($required in $requiredFiles) {
        if ($systemRuntime -and $required.StartsWith($phpDirectory + '\', [StringComparison]::OrdinalIgnoreCase) `
                -and -not [IO.File]::Exists($required)) { throw $text.preparePhp }
        if (-not [IO.File]::Exists($required)) { throw ($text.missing -f $required) }
    }
    # Fail before launching anything when another application owns the port.
    $probe = New-Object Net.Sockets.TcpListener([Net.IPAddress]::Parse('127.0.0.1'), $Port)
    $probe.ExclusiveAddressUse = $true
    try { $probe.Start() }
    catch [Net.Sockets.SocketException] { throw ($text.occupied -f $Port) }
    finally { $probe.Stop() }

    # A non-inheritable Job Object closes with this PowerShell process, including
    # when its console is closed. It contains only the children started below.
    Add-Type -TypeDefinition @'
using System;
using System.ComponentModel;
using System.Runtime.InteropServices;
public sealed class PicoLocalJob : IDisposable {
    [StructLayout(LayoutKind.Sequential)] struct BasicLimits {
        public long ProcessTime, JobTime;
        public uint Flags;
        public UIntPtr MinWorkingSet, MaxWorkingSet;
        public uint ActiveProcesses;
        public UIntPtr Affinity;
        public uint PriorityClass, SchedulingClass;
    }
    [StructLayout(LayoutKind.Sequential)] struct IoCounters {
        public ulong ReadOperations, WriteOperations, OtherOperations;
        public ulong ReadBytes, WriteBytes, OtherBytes;
    }
    [StructLayout(LayoutKind.Sequential)] struct ExtendedLimits {
        public BasicLimits Basic;
        public IoCounters Io;
        public UIntPtr ProcessMemory, JobMemory, PeakProcessMemory, PeakJobMemory;
    }
    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    static extern IntPtr CreateJobObject(IntPtr attributes, string name);
    [DllImport("kernel32.dll", SetLastError = true)]
    static extern bool SetInformationJobObject(IntPtr job, int type, IntPtr info, uint length);
    [DllImport("kernel32.dll", SetLastError = true)]
    static extern bool AssignProcessToJobObject(IntPtr job, IntPtr process);
    [DllImport("kernel32.dll", SetLastError = true)]
    static extern bool CloseHandle(IntPtr handle);
    IntPtr handle;
    public PicoLocalJob() {
        handle = CreateJobObject(IntPtr.Zero, null);
        if (handle == IntPtr.Zero) throw new Win32Exception(Marshal.GetLastWin32Error());
        var limits = new ExtendedLimits();
        limits.Basic.Flags = 0x2000; // JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        int size = Marshal.SizeOf(typeof(ExtendedLimits));
        IntPtr memory = Marshal.AllocHGlobal(size);
        try {
            Marshal.StructureToPtr(limits, memory, false);
            if (!SetInformationJobObject(handle, 9, memory, (uint)size))
                throw new Win32Exception(Marshal.GetLastWin32Error());
        } catch { CloseHandle(handle); handle = IntPtr.Zero; throw; }
        finally { Marshal.FreeHGlobal(memory); }
    }
    public void Add(IntPtr process) {
        if (!AssignProcessToJobObject(handle, process))
            throw new Win32Exception(Marshal.GetLastWin32Error());
    }
    public void Dispose() {
        if (handle != IntPtr.Zero) { CloseHandle(handle); handle = IntPtr.Zero; }
    }
}
'@
    $job = New-Object PicoLocalJob
    $session = Join-Path (Join-Path $PSScriptRoot 'state') ([Guid]::NewGuid().ToString('N'))
    [IO.Directory]::CreateDirectory($session) | Out-Null
    if ($systemRuntime) { Write-Host $text.systemStarting } else { Write-Host $text.starting }
    $commonArguments = @('-n', '-d', ('extension_dir=' + $extensions), '-d', 'extension=php_mbstring.dll',
                         '-d', 'display_errors=0', '-d', 'log_errors=1')
    $preflightLog = Join-Path $session 'runtime-check'
    $preflightCode = "echo json_encode([PHP_VERSION,PHP_INT_SIZE,extension_loaded('dom'),extension_loaded('mbstring')]);"
    $preflight = Start-PicoProcess ($commonArguments + @('-r', $preflightCode)) $preflightLog
    # This short check may finish before Start-Process returns its object.
    try { if (-not $preflight.HasExited) { $job.Add($preflight.Handle) } }
    catch { if (-not $preflight.HasExited) { throw } }
    if (-not $preflight.WaitForExit(6000)) { throw ($text.runtime -f ($preflightLog + '.err.log')) }
    $preflight.WaitForExit()
    if ($preflight.ExitCode -ne 0) { throw ($text.runtime -f ($preflightLog + '.err.log')) }
    try { $checked = Get-Content -LiteralPath ($preflightLog + '.out.log') -Raw | ConvertFrom-Json }
    catch { throw ($text.runtime -f ($preflightLog + '.err.log')) }
    if (@($checked).Count -ne 4 -or $checked[0] -ne '8.4.28' `
            -or $checked[1] -ne 8 -or -not $checked[2] -or -not $checked[3]) {
        throw ($text.runtime -f ($preflightLog + '.err.log'))
    }
    $serverLog = Join-Path $session 'server'
    $server = Start-PicoProcess ($commonArguments + @('-S', ('127.0.0.1:' + $Port), '-t', $web, $router)) $serverLog
    $job.Add($server.Handle)
    $url = 'http://127.0.0.1:' + $Port + '/'
    $deadline = [DateTime]::UtcNow.AddSeconds(15)
    $ready = $false
    while ([DateTime]::UtcNow -lt $deadline) {
        if ($server.HasExited) { throw ($text.runtime -f ($serverLog + '.err.log')) }
        # A bind/readiness race must not open another process's page.
        $listeners = @(Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction SilentlyContinue |
            Where-Object { $_.LocalAddress -eq '127.0.0.1' -and $_.OwningProcess -eq $server.Id })
        if ($listeners.Count -gt 0) {
            $response = $null
            try {
                $request = [Net.HttpWebRequest]::Create($url)
                $request.Proxy = $null
                $request.AllowAutoRedirect = $false
                $request.Timeout = 750
                $response = $request.GetResponse()
                $ready = ([int]$response.StatusCode -eq 200 -and -not $server.HasExited)
            } catch [Net.WebException] { }
            finally { if ($null -ne $response) { $response.Close() } }
            if ($ready) { break }
        }
        Start-Sleep -Milliseconds 100
    }
    if (-not $ready) { throw ($text.timeout -f ($serverLog + '.err.log')) }
    Write-Host ('URL: ' + $url)
    Write-Host ($text.editor -f (Join-Path $web 'content\index.md'))
    Write-Host $text.refresh
    Write-Host $text.stop
    if (-not $NoBrowser) { Start-Process -FilePath $url | Out-Null }
    [void](Read-Host)
}
catch {
    [Console]::Error.WriteLine('Pico Local: ' + $_.Exception.Message)
    $exitCode = 1
}
finally {
    # Kill the exact Job Object, never a process name or a reused PID from disk.
    if ($null -ne $job) { $job.Dispose() }
    foreach ($owned in @($server, $preflight)) {
        if ($null -ne $owned) {
            try { if (-not $owned.HasExited) { $owned.Kill(); $owned.WaitForExit(3000) | Out-Null } }
            catch { }
            $owned.Dispose()
        }
    }
}
if ($exitCode -eq 0) { Write-Host $text.stopped }
exit $exitCode
