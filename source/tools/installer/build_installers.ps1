Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
param([Parameter(Mandatory)][string]$Compiler,[string]$Python='python')
$ErrorActionPreference='Stop'
$root=Split-Path (Split-Path $PSScriptRoot)
$work=$env:FROGGER_WORK_DIR
if([string]::IsNullOrWhiteSpace($work)){$work=Join-Path $root 'work'}
Push-Location $root
try {
 New-Item -ItemType Directory -Force -Path $work | Out-Null
 if(-not (Test-Path 'bin\FroggerRecomp.exe')){throw 'Build source\bin\FroggerRecomp.exe first with build.cmd.'}
 & cmd /c tools\build_graphics_launcher.cmd
 if($LASTEXITCODE -ne 0){throw 'Launcher build failed'}
 & "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /target:exe /platform:x64 ("/out:"+(Join-Path $work 'RomIntegrator.exe')) /reference:System.Web.Extensions.dll installer\RomIntegrator.cs
 if($LASTEXITCODE -ne 0){throw 'ROM-free import helper build failed'}
 & $Python tools\installer\build_rom_support.py
 if($LASTEXITCODE -ne 0){throw 'ROM-free support generation failed'}
 & $Python tools\installer\prepare_payloads.py
 if($LASTEXITCODE -ne 0){throw 'ROM-free payload preparation failed'}
 & $Compiler /Q /DNoROM installer\Frogger-English.iss
 if($LASTEXITCODE -ne 0){throw 'ROM-free installer build failed'}
 $output=Join-Path $root 'releases\english-installers'
 $lines=Get-ChildItem -LiteralPath $output -File | Where-Object {$_.Extension -in '.exe','.md','.txt' -and $_.Name -ne 'SHA256SUMS.txt'} | Sort-Object Name | ForEach-Object {((Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant())+'  '+$_.Name}
 $lines | Set-Content -LiteralPath (Join-Path $output 'SHA256SUMS.txt') -Encoding ascii
 Write-Output ('ROM-free installer built in '+$output)
} finally {Pop-Location}





