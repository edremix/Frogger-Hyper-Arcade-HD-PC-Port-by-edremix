# What changed in the HD Edition

Frogger Hyper Arcade HD Edition XBOX 360 PC-Port by edremix

## Native Windows release

The Xbox 360 executable and 13 Unity/Mono AOT modules were statically recompiled for Windows x64 using the ReXGlue runtime. The installed game runs as a native Windows application with Direct3D 12 rendering. It does not require a separate Xbox 360 emulator application.

## Resolution and ultrawide

- 16:9, 21:9 (3440×1440 class) and 32:9 (5120×1440 class) launcher presets.
- Camera aspect correction preserves proportions instead of stretching the picture.
- Extended decorative side scenery fills more of the wide view. The playable area and collision boundaries stay unchanged.
- Fast (2×), High (3×) and Ultra (4×) internal-resolution presets, with optional FXAA and 16× anisotropic filtering.
- Fullscreen and windowed modes, monitor-based initial aspect selection and saved graphics preferences.

| Display preset | Fast | High | Ultra |
|---|---:|---:|---:|
| 16:9 | 2560×1440 | 3840×2160 | 5120×2880 |
| 21:9 | 2752×1152 | 4128×1728 | 5504×2304 |
| 32:9 | 3840×1080 | 5760×1620 | 7680×2160 |

These are internal rendering sizes, not a promise of native monitor output or sustained frame rate. Ultra has a substantially higher GPU cost.

## Unlocked framerate and 120+ FPS

The existing native runtime supports unlocked framerates, including rates above 120 FPS. Short Classic tests on a Radeon RX 7900 XT measured 189.7 GPU-completed game frames/s in Hyper and 86.5 in HD NextGen at 32:9 / Fast (3840×1080 internal rendering). Frame rate depends on hardware, visual style and rendering quality. See [PERFORMANCE.md](PERFORMANCE.md) for conditions and limitations.

## Enhanced NextGen artwork

The optional HD pack replaces 27 textures, mainly at 2048×2048. Wide surfaces use 2048×1024 and the lily pad uses 1024×1024.

Coverage includes all four player frog colours, Lady Frog, animals, five vehicle types, logs, road and ground, water, the home bank, sand, tunnel surfaces, sky, foliage and river foam. Full mip chains reduce distant texture shimmer. Alpha/material channels are preserved, and road markings retain their original placement.

Decorative tunnel sections are repeated without stretching their models. Grass borders extend visually while preserving texture density and the original collision area. HUD/background visibility adjustments prevent duplicate sky rendering in the wide view.

Select **NextGen** in the game to see the enhanced textures. The original artwork remains available through the launcher. Models, animation, normal maps, UI and retro pixel-art textures remain original; this is not a complete lighting, shader or model remake. Physics and gameplay scripts remain unchanged apart from the documented compatibility fixes.

## Compatibility fixes

- Fixed startup and Play-route crashes involving translated Unity/Mono code and data.
- Restored missing return stubs, including the controller B return path from audio settings.
- Fixed a fresh Classic start with no initialized human player, so the frog appears and can be controlled.
- Replaced an allocation-heavy save diagnostic routine with a bounded diagnostic hash.
- Corrected translation details affecting branching, integer operations and packed vector data.
- Selected the tested Direct3D 12 ROV path to avoid missing geometry seen with the alternate path.

## Launcher, setup and presentation

English graphics launcher and documentation; game and launcher icons in multiple Windows sizes; version 1.0 branding; controller and keyboard controls; local settings and saves.

The published installer contains no original ROM package or complete original game-data tree. Setup asks for the user's own matching XBLA package or extracted folder, validates 131 original files, then reconstructs the HD data from delta patches. Input data is read only. No Python or developer compiler is required to install.

## Scope of testing

All eight modes received short starts. Tile Capture completed a five-minute round. Classic movement, collisions, respawn, pause/restart, player visibility, audio-menu Back and ultrawide views were checked. The final HD pack was visually checked in Classic/32:9 and Lady Frog Rescue/21:9.

Long playthroughs, every level/style combination, all GPUs and drivers, and sustained performance of the expanded 27-texture pack remain unverified. The isolated importer/install/uninstall checks passed; unrestricted Windows shortcuts and uninstall registration still need a full installation test. See [VALIDATION.md](VALIDATION.md).
