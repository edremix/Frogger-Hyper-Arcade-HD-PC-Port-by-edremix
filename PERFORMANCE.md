# Frogger Hyper Arcade HD Edition XBOX 360 PC-Port by edremix

## Earlier short performance sample — 16 November 2026

Hardware: Radeon RX 7900 XT, 5120×1440 display. These measurements used the first
pack with three HD surfaces and extended scenery, not the expanded 27-texture
pack. Tile Capture used the Hyper design, one human and three CPU players,
ROV, FXAA and 16× anisotropic filtering.

| 32:9 setting | Internal resolution | Game frames/s | Local GPU memory at sample end |
|---|---:|---:|---:|
| Fast, 2× | 3840×1080 | 150.1 | 679 MiB |
| High, 3× | 5760×1620 | 70.4 | 1231 MiB |
| Ultra, 4× | 7680×2160 | 37.8 | 1939 MiB |

High is the initial compromise on this system. Fast can be more suitable for
higher frame rate or demanding scenes. Ultra is an optional higher render
resolution, not a recommendation for a sustained 60 fps.

Each sample lasted about 12.4 seconds, using the Unity frame counter and a
monotonic host clock. These are game-frame averages, not independently counted
monitor presentations. Shader cache and gameplay were active before sampling.
CPU behaviour is nondeterministic; scenes, effects, other programs, drivers and
window mode may change the results. No 1% lows, temperatures or clock measurements
were recorded. Long-duration tests and a new expanded-pack comparison are pending.

GPU memory was a process-local DXGI QueryVideoMemoryInfo snapshot of the discrete
adapter's local segment, not a measured peak. Private process commit was roughly
2039, 2556 and 3256 MiB. An earlier unmodified-scenery sample gave about 153, 78
and 44 game frames/s; separate runs are not a synchronized A/B comparison.

The measurement path is opt-in developer instrumentation and is not enabled by
the normal launcher.
