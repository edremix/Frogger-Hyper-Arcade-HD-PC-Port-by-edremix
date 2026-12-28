Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
@echo off
setlocal
cd /d "%~dp0.."
"%WINDIR%\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /define:RECOMP_LAUNCHER /main:GraphicsLauncher /target:winexe /out:Frogger-Launcher.exe /reference:System.Windows.Forms.dll /reference:System.Drawing.dll /reference:System.Web.Extensions.dll launcher\GraphicsLauncher.cs launcher\RecompSupport.cs installer\RomIntegrator.cs
if errorlevel 1 exit /b 1
copy /y launcher\Frogger-Launcher.exe.config Frogger-Launcher.exe.config >nul
exit /b %errorlevel%

