# Frogger Hyper Arcade HD Edition XBOX 360 PC-Port by edremix

## Framerate and measured performance

Unlocked framerate, with **120+ FPS supported depending on hardware, visual style and rendering resolution**.

Short Classic gameplay tests of version 1.0.7 on a Radeon RX 7900 XT, in 32:9 fullscreen with the Fast preset (3840×1080 internal rendering), HD pack enabled, FXAA and 16× anisotropic filtering:

| Visual style | Completed game frames/s | Active sample |
| --- | ---: | ---: |
| Hyper | 189.7 | 28.3 seconds |
| NextGen with HD textures | 86.5 | 30.4 seconds |

These are GPU-completed game frames, checked against the Unity frame counter. Repeated Direct3D presentation calls are excluded. The game timer advanced normally. The monitor was running at 5120×1440 / 120 Hz; render FPS above its refresh rate do not mean it displayed more than 120 complete frames each second.

This confirms support above 120 FPS, not a sustained 120-FPS promise for every style, level, preset or GPU. Higher render quality costs performance. These were short tests, not a long-duration stability test. The diagnostic changes were removed, and the published release binaries and downloads remain unchanged. 

Measured on 11 December 2026. A local diagnostic build sampled the D3D12 guest-output refresh completion fence and Unity frame counter. Successful DXGI Present-call counts were collected separately because they may repeat the same game image. Per-second mean GPU frame rates ranged from 180.9 to 193.7 for Hyper and from 84.2 to 88.4 for NextGen; these ranges are not 1% lows. The first two seconds of the Hyper sample were excluded after Resume. Menu and paused trial runs were excluded from gameplay results.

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
were recorded. Long-duration tests remain pending. The current expanded-pack measurements are documented above.

GPU memory was a process-local DXGI QueryVideoMemoryInfo snapshot of the discrete
adapter's local segment, not a measured peak. Private process commit was roughly
2039, 2556 and 3256 MiB. An earlier unmodified-scenery sample gave about 153, 78
and 44 game frames/s; separate runs are not a synchronized A/B comparison.

The measurement path is opt-in developer instrumentation and is not enabled by
the normal launcher.
