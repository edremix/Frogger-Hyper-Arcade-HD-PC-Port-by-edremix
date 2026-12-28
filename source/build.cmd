Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
@echo off
setlocal
cd /d "%~dp0"
if not defined REXGLUE_SDK_ROOT (
  echo Set REXGLUE_SDK_ROOT to your local ReXGlue SDK 0.10.1 installation.
  exit /b 2
)
if not exist "analysis\default.xex.memory.bin" (
  echo Run tools\dump_analysis.cmd after placing your own game assets and a local bootstrap runtime.
  exit /b 2
)
if not exist "analysis\Assembly-CSharp.dll.xex.memory.bin" (
  echo Managed-module dumps are missing. Run tools\dump_analysis.cmd again.
  exit /b 2
)
cmake --preset win-amd64-release -DCMAKE_PREFIX_PATH="%REXGLUE_SDK_ROOT%"
if errorlevel 1 exit /b 1
cmake --build --preset win-amd64-release --target FroggerRecomp_codegen
if errorlevel 1 exit /b 1
python tools\fix_codegen.py
if errorlevel 1 exit /b 1
python tools\verify_save_diagnostic.py
if errorlevel 1 exit /b 1
python tools\verify_offline_signin.py
if errorlevel 1 exit /b 1
python tools\validate_direct_targets.py
if errorlevel 1 exit /b 1
python tools\validate_dispatch_pool.py
if errorlevel 1 exit /b 1
cmake --preset win-amd64-release -DCMAKE_PREFIX_PATH="%REXGLUE_SDK_ROOT%"
if errorlevel 1 exit /b 1
cmake --build --preset win-amd64-release --parallel 12
if errorlevel 1 exit /b 1
if not exist bin mkdir bin
copy /y out\build\win-amd64-release\FroggerRecomp.exe bin\ >nul
if errorlevel 1 exit /b 1
copy /y out\build\win-amd64-release\FroggerRecomp_*.dll bin\ >nul
if errorlevel 1 exit /b 1
if exist "%REXGLUE_SDK_ROOT%\bin\*.dll" copy /y "%REXGLUE_SDK_ROOT%\bin\*.dll" bin\ >nul
exit /b 0

