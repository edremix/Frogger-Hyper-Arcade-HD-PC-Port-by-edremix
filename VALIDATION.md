# Frogger Hyper Arcade HD Edition XBOX 360 PC-Port by edremix

## Validation scope

This is the English record of the accepted build and its remaining limits.
Detailed development logs and the archived earlier documentation remain in the
source workspace; they are not required to play the installed game.

The main XEX and 13 Unity/Mono AOT modules compile and link for Windows x64.
Direct3D 12 was tested on a Radeon RX 7900 XT with a 5120Ã—1440 monitor. The pinned
runtime is ReXGlue 0.10.1. The compiled-code check covered 399,874 named direct
branch targets without mismatches and 14 valid dispatcher layouts.

## Runtime fixes retained

- Mono data exports return actual guest data addresses instead of call trampolines.
  Original GUID/version checks still run. Dense dispatcher tables are kept clear
  of the original module regions, guarded by the pinned runtime signature.
- Original AOT method, local handler, trampoline and switch metadata guide the
  static translation. Overflow division and signed half packing were checked
  separately during development.
- 43 byte-verified empty Mono PLT stubs were restored, including the previous-menu
  return path. The controller B action in audio settings was confirmed working.
- A fresh Classic start initializes a human player when all player counts are zero.
  The player frog is visible and controllable.
- The read-only save-buffer debug printer uses a bounded native diagnostic hash
  instead of the allocation-heavy managed string loop. Its original bytes were
  checked. Three repeated launches with the existing save reached the main menu.

## Gameplay and display checks

Tile Capture completed a 300-second, three-level round with results and menu
return. All eight modes also received short starts: Tile Capture, Battle Royale,
Lady Frog Rescue, Paint, Twin Frogger, Classic, Frogger Freak Out and Challenges.
The Challenges capture reached a normal Failure result; that is a gameplay result,
not a crash. Earlier failed/stale captures were not counted as successful tests.

Classic was checked with movement, collision, visible respawn/player state,
pause, resume and restart. The audio settings route was checked through Back,
return to pause, resume and movement. Existing audio values were preserved.

21:9 and 32:9 retain camera aspect rather than stretching. Backbuffer constants
are byte-verified, and engine bases remain within 832 EDRAM tiles. ROV works;
RTV produced missing geometry. A HUD viewport-cropping attempt was discarded
because of surface-pitch errors. The accepted implementation keeps the viewport,
hides the offstage HUD template after cloning and limits the HUD camera far plane.

Hyper was additionally checked in Classic/32:9; DDR & Karaoke Revolution in
Classic/21:9. Contra and Castlevania remained locked by their original conditions
and were not counted as gameplay tests.

## Expanded graphics pack

The independent asset check covered 58,908 original objects and the unchanged
1,180 decorative additions from the first pack. All 27 textures have complete
Xbox-endian mip chains and valid DXT1/DXT5 decoding. Original physics, scripts,
materials, meshes and transform values are unchanged. Non-target textures,
including normal maps, remain byte-identical. The 131 original files used by
installers match the extraction manifest; a runtime-generated Media/debug.log is
excluded from installer payloads and is not treated as original ROM data.

Alpha compression tolerance, coarse UV/palette differences, frog-eye placement
and road marking positions are checked. These metrics do not prove every UV seam
is perfect. Over-patterned frog drafts and a darkened foam draft were rejected.
The final foam RGB channel preserves the original alpha/material channel.

Short visual checks with the final pack: Classic/NextGen at 32:9/3Ã— and Lady Frog
Rescue/NextGen at 21:9/2Ã—. All four player colours and Lady Frog were visible;
fresh start/play captures, movement, shoulder action and pause/resume inputs
were checked. The first Lady Frog pass was 8-bit and was not misreported as a
NextGen test. No checked guest assertions, fatal errors or surface-pitch failures
occurred in the accepted final runs; test processes exited with code 0.

## Packaging and icons

The game and launcher icons contain 16, 24, 32, 48, 64, 128 and 256-pixel entries.
Windows-extracted 32-pixel EXE icons match their ICO entries. The native icon is
applied from an embedded resource. Graphics preference round-trip, atomic
replacement and invalid-value fallback checks passed.

The earlier portable release verified 308 fixed files in both its directory
and ZIP against SHA-256 metadata and passed its ZIP CRC/hash checks. Its packaged
executable reached the mode-selection screen from a path containing spaces with
a separate test profile and exited normally. The English installers receive
separate importer, install/uninstall and payload checks recorded with their build.

## Deferred work

Long-duration testing; every level/design combination; unlocked Contra/Castlevania
playthroughs; exhaustive controller reconnect, monitor/driver and other GPU tests;
new expanded-pack performance measurements. The product is not a full model,
shader, animation or lighting remaster.
