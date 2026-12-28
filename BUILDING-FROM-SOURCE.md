Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
# Building from source

## Scope

The repository contains port, launcher, installer and asset-generation source. It does not contain the Xbox 360 game, ROM/container files, extracted assets, game music, generated ReXGlue code, analysis dumps, HD patch outputs, binaries or branded game artwork. Keep those local and use only a game copy you are entitled to use.

## Windows prerequisites

- Visual Studio 2022 Build Tools with the C++ workload and Windows SDK
- CMake 3.25+, Ninja and LLVM/Clang available on `PATH`
- ReXGlue SDK 0.10.1 for Windows x64, installed locally
- Python 3.12; install `source/tools/requirements-graphics.txt` in a local virtual environment for graphics generation
- .NET Framework 4.8 build tools and Inno Setup 6 only if building the launcher or installer

Set `REXGLUE_SDK_ROOT` to the SDK installation. The official SDK packages and license are at [ReXGlue SDK releases](https://github.com/rexglue/rexglue-sdk/releases).

## Prepare a local game copy

From the repository root, extract your own STFS package to the ignored `source/assets` folder and write its local manifest:

```powershell
python source/tools/extract_stfs.py "D:\path\to\your\Frogger-package" source/assets source/extraction-manifest.json
```

If you already extracted the game yourself, put that tree in `source/assets` and create the manifest:

```powershell
python source/tools/create_extraction_manifest.py source/assets source/extraction-manifest.json
```

`assets/` and `extraction-manifest.json` are ignored by Git. The manifest contains paths, sizes and hashes only; the extracted files stay on your machine.

## Generate `analysis/*.memory.bin` locally

The source runtime includes an analysis-only export path. It reads the local `source/assets` files and writes the decoded guest images under `source/analysis/`. To bootstrap this step, copy the `bin` folder from your own installed ROM-free release (or a previous local build) into `source/bin`. Keep the copied executable and its runtime DLLs there. The copy is only used locally as the ReXGlue image loader.

Then run:

```powershell
cmd /c source\tools\dump_analysis.cmd
```

The script sets `FROGGER_DUMP_MODULES=1`. The runtime writes `analysis/default.xex.memory.bin` and one `*.xex.memory.bin` for each managed XEX in your local `assets/Media/Managed/` folder, then exits during startup before gameplay. Do not copy these files into Git; `source/.gitignore` excludes `analysis/`.

## Build the native runtime

Open a Visual Studio 2022 x64 developer prompt. Ensure `REXGLUE_SDK_ROOT`, CMake, Ninja, Clang and Python are available, then run:

```powershell
cd source
cmd /c build.cmd
```

The script runs ReXGlue code generation, applies the project-specific repairs against the local analysis dumps, runs the source validation commands, reconfigures CMake to include generated module targets, then builds the Windows x64 Release runtime. Output binaries go to ignored `source/bin/` and `source/out/` directories.

## Build the HD data and ROM-free installer locally

Install the pinned Python dependencies, then generate the enhanced texture tree from your own extracted assets:

```powershell
python -m pip install -r source/tools/requirements-graphics.txt
python source/tools/build_graphics_pack.py
```

That creates local `source/assets-enhanced/` files. Build the launcher, local import support and only the ROM-free installer with Inno Setup 6:

```powershell
powershell -ExecutionPolicy Bypass -File source/tools/installer/build_installers.ps1 -Compiler "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" -Python python
```

The installer script does not build a with-ROM variant. `build_rom_support.py` writes its manifest and delta patches to ignored `source/work/installer-en/support/`; those patch files are generated from the local game and are not for Git. `prepare_payloads.py` refuses a staging tree containing `game-data`, `assets` or `assets-enhanced` directories.

For a local portable ZIP, run `python source/tools/package_recomplauncher.py`. To prepare a local release folder and checksums, run `python source/tools/installer/stage_public_release.py`. Staging is local only; it does not upload or publish anything.

## License boundaries

`source/LICENSE` applies to original project-specific source. RecompAchievements and its dependencies keep their own notices. The Xbox 360 game, assets, ReXGlue SDK and generated game code have separate rights. This repository publishes generators and build logic, never their private game-derived outputs.

