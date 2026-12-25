# Frogger Hyper Arcade HD Edition XBOX 360 PC-Port by edremix

## Installation and setup — Without ROM edition

Version 1.0.8 · Windows x64 — standalone installer

For the current portable ZIP and RecompLauncher route, see [RecompLauncher setup](RECOMPLAUNCHER.md). Both packages are in [release 1.0.8](https://github.com/edremix/Frogger-Hyper-Arcade-HD-PC-Port-by-edremix/releases/tag/v1.0.8).

### Before you start

Use a Windows x64 PC with Direct3D 12 support and the .NET Framework 4.8 runtime.
Allow about 2 GB of free working space for installation, game data and temporary
files; shader caches may grow later. Close any running copy before installing
or updating. Back up an existing `userdata/` folder if you want to keep progress.

This installer does not contain the original game-data files. You need the
unmodified **Frogger – Hyper Arcade Edition (World), Xbox Live Arcade** game data
(title ID `584111F9`). An ISO, ZIP archive, save file or another Frogger game is
not a substitute.

### Install and integrate your ROM

1. Run `Frogger-Hyper-Arcade-HD-Edition-1.0.8-Setup-Without-ROM.exe`.
2. Choose a writable installation folder; the per-user Programs default is recommended.
3. Choose **Xbox Live Arcade package file** or **Extracted game folder**.
4. For a package, browse to the original extensionless LIVE/PIRS/CON file. XBLA
   packages are often inside `584111F9/000D0000/` and may have a long hexadecimal
   filename. The importer supports the read-only, single-hash-table STFS layout
   used by the tested original LIVE package. For an extracted folder, select the
   folder directly containing `default.xex` and `Media`.
5. Click Next. Setup validates the required files and rejects a wrong, incomplete
   or modified build. Do not choose `assets-enhanced/` as the original data source.
6. Choose the shortcut options and click Install. Setup prepares the original
   and HD data in its own temporary directory, verifies the output, then installs it.
7. Finish setup and launch the game. The source ROM is read only and can remain
   in its original location; the installed copy no longer depends on that path.

If validation fails, return to the source page and choose matching original data.
Validation/integration errors are reported before application files are installed.
No Python, UnityPy, emulator or developer compiler is needed on the target PC.

### Configure graphics

Open **Frogger HD Launcher**, select your monitor's aspect ratio, and start with
**High**, **Anti-aliasing (FXAA)** and **Graphics pack** enabled on the tested
RX 7900 XT. Use **Fast** if you need more performance. Ultra is substantially
more demanding and has not been demonstrated to sustain 60 fps.

Click **Play**, then select **NextGen** in the game's style menu for the new HD
surfaces. The other original art styles remain available. Preferences are saved
when the game launches successfully. See `GRAPHICS.md` and `PERFORMANCE.md`.

### Play and save

Controller: A confirms, B goes back, Start pauses, D-pad moves, LB/RB use the
shoulder actions. Keyboard: Space = A, Escape = B, Enter = Start, arrows =
movement, 1/3 = LB/RB. Keep keyboard focus on the game window.

Your settings and saves are in `userdata/` inside the installation folder;
shader data is in `cache/`. To migrate existing progress, close the game, back up
both profiles, then copy your old `userdata/` into the installed folder. Installers
do not ship anyone's personal profile. Uninstall through Windows Installed apps;
user-created saves/cache are kept. Your source ROM is not modified or deleted.

### Troubleshooting and scope

If the game fails to start, inspect `runtime-graphics.log`. Try Fast, disable FXAA
or disable the graphics pack to compare original textures. Update/reconnect tests
and compatibility with every GPU/driver have not been completed. The tested
system uses a Radeon RX 7900 XT and a 5120×1440 monitor.

Contra is unlocked with Up, Up, Down, Down, Left, Right, Left, Right, B, A at its
password prompt. Castlevania requires completing all Challenges. Neither style
requires a separate paid DLC for this game build. Long-duration playthroughs and
a full level/design matrix remain deferred; see `VALIDATION.md`.

### Xbox controller and installation folder

Setup always displays Select Destination Location. Use Browse to choose the game folder, including during a reinstall.

For an Xbox controller over Bluetooth, select **Xbox controller (USB / Bluetooth)** in the launcher before Play. The pad must be paired and switched on in Windows. Automatic detects Xbox-compatible devices already connected at startup; PlayStation / other uses the SDL path. Keyboard remains enabled. Connection diagnostics are in runtime-graphics.log.
