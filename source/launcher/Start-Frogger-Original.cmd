Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
@echo off
setlocal
cd /d "%~dp0"
echo Frogger Hyper Arcade HD Edition XBOX 360 PC-Port by edremix - Original graphics. Log: runtime.log.
if not exist "bin\FroggerRecomp.exe" (
  echo The game executable is missing. Please reinstall this edition.
  pause
  exit /b 1
)
"bin\FroggerRecomp.exe" --game_data_root="%~dp0assets" --user_data_root="%~dp0userdata" --cache_root="%~dp0cache" --log_file="%~dp0runtime.log" --license_mask=1 --mnk_mode=true --keybind_a=Space --keybind_b=Escape --keybind_start=Return --keybind_dpad_up=Up --keybind_dpad_down=Down --keybind_dpad_left=Left --keybind_dpad_right=Right --keybind_left_shoulder=1 --keybind_right_shoulder=3

