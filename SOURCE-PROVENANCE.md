# Source provenance and review status

## Project source

This repository is the Frogger Hyper Arcade HD Edition Xbox 360 PC port project. The existing project source baseline is commit [`c4279ecb492eba514c0a13d2e799448af45c2edf`](https://github.com/edremix/Frogger-Hyper-Arcade-HD-PC-Port-by-edremix/commit/c4279ecb492eba514c0a13d2e799448af45c2edf). Project-specific source is licensed under the MIT license in `source/LICENSE`.

The source build uses local files from a copy of the game supplied by the player. It generates analysis images, ReXGlue output, local function hints and binaries on the player's machine. Those outputs are excluded from this repository. The public source history before this review already contained a baseline set of `source/hints` files; the generated additions from the previous source update are removed by this review. New local generated hints must not be committed.

## Third-party source chain

| Component | Public upstream source | Version or full upstream commit | License and local patch status |
| --- | --- | --- | --- |
| ReXGlue SDK (build dependency, not vendored) | [ReXGlue SDK](https://github.com/rexglue/rexglue-sdk) | 0.10.1, release commit [`bd833a2ab69d305f99ddf57418fc38ffec8af93d`](https://github.com/rexglue/rexglue-sdk/commit/bd833a2ab69d305f99ddf57418fc38ffec8af93d) | Installed locally; SDK license applies to the dependency. |
| RecompAchievements | [RecompAchievements](https://github.com/elripalda/RecompAchievements) | [`e4646fba61fe46442ccbc87c1690a74dd9b73de5`](https://github.com/elripalda/RecompAchievements/commit/e4646fba61fe46442ccbc87c1690a74dd9b73de5) | 98 upstream files are included, all byte-identical; 20 docs, examples, samples, CI and test files are omitted. No local patches to RecompAchievements files. Inventory: [`PATCHES.md`](source/licenses/RecompAchievements/PATCHES.md). |
| rcheevos | [rcheevos](https://github.com/RetroAchievements/rcheevos) | [`eea6461f172d37d36b0d56568f13a505e0a9fd86`](https://github.com/RetroAchievements/rcheevos/commit/eea6461f172d37d36b0d56568f13a505e0a9fd86) | 83 included upstream files are byte-identical; unused upstream tests, client/API/hash integrations and build metadata are omitted. A local `VERSION` file records the pin. MIT notice retained. |
| cJSON | [cJSON](https://github.com/DaveGamble/cJSON) | 1.7.19, tag commit [`c859b25da02955fef659d658b8f324b5cde87be3`](https://github.com/DaveGamble/cJSON/commit/c859b25da02955fef659d658b8f324b5cde87be3) | `cJSON.h` and its MIT notice are byte-identical. `cJSON.c` has three documented local defensive checks: null-object handling and recursion-depth guards. Exact patch is in [`PATCHES.md`](source/licenses/RecompAchievements/PATCHES.md). |

The RecompAchievements license allows use and distribution with a Game, while separately requiring written permission for use in or for a Launcher. This project links the SDK into `FroggerRecomp` in `source/CMakeLists.txt`. The C# launcher uses its own setup and process-launch code and does not compile or call the SDK. The RetroAchievements option stays off. The included RecompAchievements, rcheevos and cJSON notices are copied into ROM-free installer payloads by `source/tools/installer/prepare_payloads.py`.

This is a source and license-notice inventory, not a legal opinion. The Xbox 360 game, its assets, music and generated game code are outside the project's MIT grant.

## Build and local test record

The native runtime was built from a fresh checkout after supplying the tester's own game copy locally and running `source/tools/dump_analysis.cmd`. ReXGlue code generation completed, the seed and control-flow repair steps completed, the save/offline-sign-in/direct-target/dispatch-pool validators passed, and Ninja linked `FroggerRecomp.exe` (54,007,296 bytes). Local analysis images and generated files were ignored by Git.

The ROM-free installer and portable ZIP from release v1.0.8 were not rebuilt as part of this source review. The game was not launched from this exact clean build; gameplay, controller, installer upgrade and update-flow tests were not rerun. A long-duration test was not performed. These remain unverified for this source state.

## Existing release artifact mapping

The existing v1.0.8 release is tied to tag commit [`262ca1b3ca220ab5afb37f5e5eaf4f08afa240ce`](https://github.com/edremix/Frogger-Hyper-Arcade-HD-PC-Port-by-edremix/commit/262ca1b3ca220ab5afb37f5e5eaf4f08afa240ce). These assets are existing downloads and were not replaced during this source review:

| Published asset | SHA-256 | Public download |
| --- | --- | --- |
| `Frogger-Hyper-Arcade-HD-Edition-1.0.8-Setup-Without-ROM.exe` | `6bf3e71e7ec8b42273a53bac95913a7c3b5a1c12f893b6ffb16b0428ba7339be` | [GitHub release asset](https://github.com/edremix/Frogger-Hyper-Arcade-HD-PC-Port-by-edremix/releases/download/v1.0.8/Frogger-Hyper-Arcade-HD-Edition-1.0.8-Setup-Without-ROM.exe) |
| `Frogger-Hyper-Arcade-HD-Edition-1.0.8-Windows-x64-Without-ROM.zip` | `f60b6ec4f3c272b61338c7010552027cee1f4af8e2fb0363ffcf081d2afacb0b` | [GitHub release asset](https://github.com/edremix/Frogger-Hyper-Arcade-HD-PC-Port-by-edremix/releases/download/v1.0.8/Frogger-Hyper-Arcade-HD-Edition-1.0.8-Windows-x64-Without-ROM.zip) |

The v1.0.8 artifacts predate this source review and are not represented as reproducible from its source commit.
