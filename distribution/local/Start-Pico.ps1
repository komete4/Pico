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
    foreach ($required in @($php, (Join-Path $phpDirectory 'php8.dll'),
            (Join-Path $extensions 'php_mbstring.dll'),
            (Join-Path $phpDirectory 'vcruntime140.dll'), $router,
            (Join-Path $web 'index.php'), (Join-Path $web 'vendor\autoload.php'))) {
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
    Write-Host $text.starting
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
