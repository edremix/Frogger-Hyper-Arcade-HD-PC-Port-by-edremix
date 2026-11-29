# Frogger Hyper Arcade HD Edition XBOX 360 PC-Port by edremix

## Graphics setup

The launcher supports 16:9, 21:9 and 32:9, fullscreen or windowed output,
FXAA and an optional graphics pack. It selects an initial aspect-ratio preset
from the primary monitor. Preferences are saved in `userdata/graphics.ini`.

The game camera uses the chosen aspect ratio. Output preserves proportions;
a display with a different shape may show black bars. The playable area is not
expanded. The graphics pack extends decorative scenery at the sides.

| Preset | Engine base | High, 3Ã— | Ultra, 4Ã— |
|---|---:|---:|---:|
| 16:9 | 1280Ã—720 | 3840Ã—2160 | 5120Ã—2880 |
| 21:9, for 3440Ã—1440 | 1376Ã—576 | 4128Ã—1728 | 5504Ã—2304 |
| 32:9, for 5120Ã—1440 | 1920Ã—540 | 5760Ã—1620 | 7680Ã—2160 |

**Fast** uses 2Ã—: 2560Ã—1440, 2752Ã—1152 or 3840Ã—1080 respectively. Higher internal
resolution smooths the final image when downsampled to the monitor. 16Ã— anisotropic
filtering improves oblique surfaces. FXAA is optional; disable it if you prefer
sharper pixel-art edges. Ultra uses substantially more GPU time and memory.

The engine bases stay within the original 832-tile EDRAM reservation. Unsafe
custom dimensions fall back to 1280Ã—720. The launcher uses the ROV rendering
path because the default RTV path produced incomplete geometry in these profiles.

## HD graphics pack

Leave **Graphics pack: HD textures and extended scenery** enabled, then select
**NextGen** in the game. The pack uses `assets-enhanced/`; `assets/` retains the
original textures. It contains 27 HD textures, mostly 2048Ã—2048, with 2048Ã—1024
wide surfaces and a 1024Ã—1024 lily pad.

The upgraded surfaces cover all four player colours, Lady Frog, animals, five
vehicle types, logs, road/ground, water, home bank, sand, tunnel, sky, foliage
and river foam. Full mip chains and Xbox-compatible DXT1/DXT5 compression are
included. Original alpha/material channels are retained when packing the four
DXT5 textures. The 32 road markings retain their original UV positions and widths
within one percent.

Models, animation, normal maps, UI and retro pixel-art textures remain original.
Physics, collision shapes, gameplay scripts and original transforms are unchanged.
Tunnel models are repeated as decorative scenery without stretching them. Grass
borders are widened visually while preserving texture density and collision area.
World backgrounds are excluded from the HUD camera to avoid a duplicate sky.
Previously hidden objects can still appear at the extreme edges in some scenes.
This is not a complete model, shader or lighting remaster.

## Performance and diagnostics

High is the default compromise. Use Fast for more frame rate. The older short
performance sample described in [PERFORMANCE.md](PERFORMANCE.md) used the first,
smaller graphics pack and does not benchmark the expanded 27-texture pack.

If the game fails to start, check `runtime-graphics.log` in the installation
folder. For a baseline comparison, turn the graphics pack off or use
`Start-Frogger-Original.cmd`. Keep a backup of `userdata/` before changing files.
