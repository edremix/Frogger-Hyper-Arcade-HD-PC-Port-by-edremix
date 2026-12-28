Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
@echo off
setlocal
cd /d "%~dp0.."
if not exist "bin\FroggerRecomp.exe" (
  echo Copy a local FroggerRecomp.exe and its runtime DLLs to source\bin first.
  exit /b 2
)
if not exist "assets\default.xex" (
  echo Extract your own matching game copy into source\assets first.
  exit /b 2
)
if not exist "assets\Media\Managed\Assembly-CSharp.dll.xex" (
  echo Managed game modules are missing from source\assets.
  exit /b 2
)
set "FROGGER_DUMP_MODULES=1"
"bin\FroggerRecomp.exe"
exit /b %errorlevel%

