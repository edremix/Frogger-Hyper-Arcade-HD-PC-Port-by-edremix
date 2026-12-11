# RecompLauncher support

Frogger Hyper Arcade HD Edition XBOX 360 PC-Port by edremix

Windows x64 only. Use the complete `Windows-x64-Without-ROM.zip`, not a setup EXE
or a local package containing game data. Extract it as a portable folder, or let
RecompLauncher install the release. The manifest is at the ZIP root.

## Easy Setup and Play

Pick your unmodified World XBLA package (CON/LIVE/PIRS, usually extensionless),
or the extracted folder containing `default.xex` and `Media`, title ID `584111F9`.
The existing importer verifies the required files against the project's SHA256
manifest and builds both original and HD data. No game files are downloaded.
This XBLA title uses a package, not an Xbox 360 retail disc ISO.

Change aspect ratio, render quality, window mode, FXAA, HD textures and controller
mode on the game's RecompLauncher page. Play bypasses the graphics-launcher window.
Big Picture starts fullscreen. Choose NextGen in the game to see HD textures.
The first Xbox controller used takes player 1. Normal no-argument launches still
open the original graphics launcher.

## Framerate

The native runtime supports unlocked framerates and 120+ FPS, depending on hardware, visual style and rendering resolution. Fast is the lowest available render-quality preset. In short Radeon RX 7900 XT Classic tests at 32:9 / Fast, Hyper reached about 190 FPS and HD NextGen about 86 FPS. This is not a 120-FPS guarantee for every style or preset. See [PERFORMANCE.md](PERFORMANCE.md).

## Data and updates

When `RECOMPLAUNCHER_DATA` is set, all runtime data stays under that folder:

| Folder/file | Purpose |
|---|---|
| `game/assets`, `game/assets-enhanced` | Imported original and HD game data |
| `game/prepared.txt` | Completed content-build fingerprint |
| `userdata` | Game saves and `graphics.ini` preferences |
| `FroggerRecomp.toml` | Native runtime settings |
| `cache` | Shader data and diagnostic image dumps |
| `metadata` | Native runtime metadata |
| `logs` | Runtime logs |

The release ships none of these mutable folders. Saves and small settings are
listed for launcher backups; game data and caches are not. Existing ordinary
installations keep their old data paths. Under RecompLauncher the new paths are
used exclusively; there is no automatic copy of an old profile.

The same `Frogger-Launcher.exe` handles both `--prepare --game=<path>` and `--play`.
Setup prints UTF-8 progress and actionable wrong-input messages without opening
a window. It retains the verified extracted original for future rebuilds.
After an update, unchanged content prints `progress 1 Already built`; changed
content is rebuilt from that retained original. A cancelled import or final
folder swap is recovered on the next setup. Do not run two setup sessions for
the same data folder at once.

No self-updater, repair download, SDK fetch or update check exists in the game,
graphics launcher or importer. RecompLauncher owns updates. The portable package
needs no installation or administrator rights; .NET Framework 4.8 and a working
Direct3D 12 driver are still required.

## Building the release

Build native binaries with `work/build_native.cmd` from the workspace. Build the
graphics launcher with `tools/build_graphics_launcher.cmd`; it compiles the existing
importer into the same program for the opt-in setup mode. The standalone importer
used by the existing installers remains supported.

Run `tools/installer/prepare_payloads.py`, then `tools/package_recomplauncher.py`.
The packager includes the manifest, programs, licenses and delta patches, rejects
original-data folders and personal state, verifies archive contents and CRCs,
and writes a SHA256 sidecar. Keep all existing versioned releases frozen.

Linux, Proton, Steam Deck and macOS are untested; no native builds are shipped
for them. No verified whole-package CRC32 is asserted: identification uses the
documented title ID and import verification uses the existing per-file hashes.

Standards: [Adding support](https://github.com/elripalda/RecompLauncher/blob/main/docs/ADD-SUPPORT.md)
and [Developer guide](https://github.com/elripalda/RecompLauncher/blob/main/docs/DEVELOPERS.md).

## Original achievements (1.0.7)

The native game integrates the Recomp Achievements SDK for the original 12
achievements (200 original Gamerscore). See [ACHIEVEMENTS.md](ACHIEVEMENTS.md).
