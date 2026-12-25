# Frogger Hyper Arcade HD Edition XBOX 360 PC-Port by edremix

<a href="https://recomplauncher.com/game/frogger-hyper-arcade-hd-pc-port-by-edremix"><picture><source media="(prefers-color-scheme: dark)" srcset="https://recomplauncher.com/assets/press/launcher/badge-light.svg"><img alt="Get it on RecompLauncher" src="https://recomplauncher.com/assets/press/launcher/badge-dark.svg" height="48"></picture></a>

**Current release: [1.0.8](https://github.com/edremix/Frogger-Hyper-Arcade-HD-PC-Port-by-edremix/releases/tag/v1.0.8)** updates the Windows launcher banner and palette. Version 1.0.7 added the original 12 achievements (200 original Gamerscore), local unlock storage and Recomp Achievements integration. Download the complete Windows-x64-Without-ROM ZIP for RecompLauncher, or the full installer. Previous RecompLauncher, graphics, controller and startup improvements are retained. See [1.0.8 release notes](https://github.com/edremix/Frogger-Hyper-Arcade-HD-PC-Port-by-edremix/releases/tag/v1.0.8), [1.0.7 release notes](RELEASE-NOTES-1.0.7.md) and [achievement support](ACHIEVEMENTS.md).

Unofficial native Windows x64 PC port of Frogger – Hyper Arcade Edition.

<a href="https://www.buymeacoffee.com/edremix" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" style="height: 60px !important;width: 217px !important;" ></a>

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/J3J51IXR7B)

## Download and install

Download **`Frogger-Hyper-Arcade-HD-Edition-1.0.8-Windows-x64-Without-ROM.zip`** for RecompLauncher, or **`Frogger-Hyper-Arcade-HD-Edition-1.0.8-Setup-Without-ROM.exe`**, from [Releases](https://github.com/edremix/Frogger-Hyper-Arcade-HD-PC-Port-by-edremix/releases/latest).
You must supply your own matching, unmodified World XBLA game package (title ID `584111F9`) or extracted original game folder during setup.
The installer validates the input and integrates the game data locally. It does not download a ROM.

See [Installation and setup](INSTALLATION-WITHOUT-ROM.md) for the complete English guide.

## Features

- Native Windows x64 executable with Direct3D 12 rendering.
- 16:9, 21:9 and 32:9 display options without stretching.
- Fast, High and Ultra resolution presets, optional FXAA and enhanced NextGen textures.
- Unlocked framerate; 120+ FPS supported depending on hardware, visual style and rendering resolution.
- English launcher, controller and keyboard support, local saves.
- Original 12-achievement / 200-point catalog with Recomp Achievements integration.
- Fixes for startup, player visibility and returning from audio settings.

## HD improvements and screenshots

Read [all HD improvements](HD-IMPROVEMENTS.md). See the [screenshot distribution note](SCREENSHOTS.md); game screenshots are not distributed from this source repository.

## Framerate

Version 1.0.7 supports unlocked framerates and 120+ FPS. Short Radeon RX 7900 XT tests in 32:9 / Fast measured about **190 FPS in Hyper** and **86 FPS in HD NextGen**. Performance varies with visual style and rendering quality; 120+ FPS is not guaranteed in every configuration. See [measured performance and test scope](PERFORMANCE.md).

## Requirements

Windows 10 or newer, x64, a Direct3D 12 capable GPU, .NET Framework 4.8 and about 2 GB of installation working space. Tested on a Radeon RX 7900 XT; compatibility with every GPU and driver is not verified.

## Distribution scope

This repository publishes the Without-ROM edition, documentation, and the publishable port source.
No original XBLA package, extracted original game-data tree, complete enhanced data tree, personal saves or With-ROM installer is distributed here.
The setup includes the compiled native runtime, launcher, import helper and HD delta patches. Original data is required to reconstruct the playable installation.
The publishable port source and build notes are in [SOURCE-README.md](SOURCE-README.md) and [BUILDING-FROM-SOURCE.md](BUILDING-FROM-SOURCE.md). RecompGlue-generated game code, original assets and private analysis outputs remain excluded.

## Validation and limitations

All eight modes received short gameplay checks; Tile Capture completed a five-minute round. Ultrawide display, visible player frogs and controller B in audio settings were checked. Long playthroughs and every level/style combination remain untested.
ROM import, hash validation, HD reconstruction and isolated installation/uninstallation were checked. Windows shortcut creation and uninstall registration have not completed an unrestricted end-to-end test.

Frogger and the original game belong to their respective rights holders. This is an unofficial fan project and is not affiliated with or endorsed by Konami. Third-party runtime notices are included in the installer.

## RecompLauncher

Use the complete Windows-x64-Without-ROM ZIP for Easy Setup; setup EXEs are for manual installation. Supply your own World XBLA package or original extracted folder (584111F9). Settings and saves stay under `recompdata/` when launched through RecompLauncher. See [RecompLauncher setup and data paths](RECOMPLAUNCHER.md). Native Linux/macOS builds and Proton/Steam Deck compatibility are untested.


