$ErrorActionPreference = 'Stop'
$out = Join-Path $env:USERPROFILE 'Desktop\Pico-validation'
New-Item -ItemType Directory -Force -Path $out | Out-Null
$serial = New-Object System.IO.Ports.SerialPort 'COM1',115200,'None',8,'One'
$serial.NewLine = "`n"
$serial.Open()
function Emit($name, $value) {
    $item = [ordered]@{time=(Get-Date).ToUniversalTime().ToString('o');event=$name;data=$value}
    $json = ConvertTo-Json -InputObject $item -Depth 10 -Compress
    Add-Content -LiteralPath (Join-Path $out 'events.jsonl') -Value $json -Encoding UTF8
    $serial.WriteLine($json)
}
function Inventory {
    $win = Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion'
    $ident = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal $ident
    $crt = foreach ($path in @('C:\Windows\System32\vcruntime140.dll','C:\Windows\SysWOW64\vcruntime140.dll','C:\Windows\System32\ucrtbase.dll')) {
        if (Test-Path -LiteralPath $path) { $f=Get-Item -LiteralPath $path; @{path=$path;version=$f.VersionInfo.FileVersion;sha256=(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash} } else { @{path=$path;present=$false} }
    }
    Emit 'inventory' @{product=$win.ProductName;displayVersion=$win.DisplayVersion;build=$win.CurrentBuild;ubr=$win.UBR;edition=$win.EditionID;user=$ident.Name;adminToken=$principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator);groups=@($ident.Groups | ForEach-Object {$_.Value});crt=@($crt);phpInPath=[bool](Get-Command php -ErrorAction SilentlyContinue);network=@(Get-NetAdapter | Select-Object Name,Status,LinkSpeed);installedPrograms=@(Get-ItemProperty 'HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*','HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*' -ErrorAction SilentlyContinue | Where-Object DisplayName | Select-Object DisplayName,DisplayVersion)}
}
function Archives {
    $files = @(Get-ChildItem 'D:\','E:\','F:\','G:\','H:\' -Filter '*.zip' -ErrorAction SilentlyContinue)
    Emit 'archives' @($files | ForEach-Object {@{path=$_.FullName;bytes=$_.Length;sha256=(Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash}})
}
function Checks {
    $rows = foreach($path in @('/','/?sub/page','/config/config.yml','/content/index.md','/vendor/autoload.php','/runtime/php/php.exe','/?not-present-clean-test','/not-present-clean-test')) {
        $status=$null;$body='';$errorText=$null
        try { $r=Invoke-WebRequest ('http://127.0.0.1:8139'+$path) -UseBasicParsing -TimeoutSec 5;$status=[int]$r.StatusCode;$body=$r.Content } catch { if($_.Exception.Response){$status=[int]$_.Exception.Response.StatusCode};$errorText=$_.Exception.Message }
        @{path=$path;status=$status;containsMarker=$body.Contains('PICO-CLEAN-OFFLINE-EDIT');error=$errorText}
    }
    $php=@(Get-Process php -ErrorAction SilentlyContinue | ForEach-Object {@{id=$_.Id;path=$_.Path;modules=@($_.Modules | Where-Object {$_.ModuleName -like '*vcruntime*'} | Select-Object ModuleName,FileName)}})
    $pages=@(Get-ChildItem $env:USERPROFILE -Filter index.md -Recurse -ErrorAction SilentlyContinue | Where-Object {$_.FullName -match 'web.content'} | ForEach-Object {@{path=$_.FullName;sha256=(Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash;marker=(Get-Content -LiteralPath $_.FullName -Raw -Encoding UTF8).Contains('PICO-CLEAN-OFFLINE-EDIT')}})
    Emit 'checks' @{http=@($rows);listener=@(Get-NetTCPConnection -LocalPort 8139 -State Listen -ErrorAction SilentlyContinue | Select-Object LocalAddress,LocalPort,OwningProcess);php=$php;pages=$pages;network=@(Get-NetAdapter | Select-Object Name,Status,LinkSpeed)}
}
Inventory
Archives
Emit 'ready' @{commands=@('inventory','archives','checks','close-observer')}
while($true) {
    try { $cmd=$serial.ReadLine().Trim() } catch { Start-Sleep -Milliseconds 100;continue }
    try { switch($cmd) {
        'inventory' { Inventory }
        'archives' { Archives }
        'checks' { Checks }
        'close-observer' { Emit 'observer-closed' @{};$serial.Close();exit }
        default { Emit 'unknown-command' @{} }
    }} catch { Emit 'error' @{message=$_.Exception.Message} }
}
