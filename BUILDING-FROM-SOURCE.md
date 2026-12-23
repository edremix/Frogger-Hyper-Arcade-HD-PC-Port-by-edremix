Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
# Building from source

## Scope and required local files

This source publication deliberately omits the original Xbox 360 game, extracted files, assets and ReXGlue generated C++ derived from the game executable. It is not a self-contained game build archive. To build the game, use a matching copy that you are entitled to use and keep all extracted data and generated files local.

The project manifest expects these files under `source/assets/`:

- `default.xex`
- `Media/Managed/Assembly-CSharp-firstpass.dll.xex`
- `Media/Managed/Assembly-CSharp.dll.xex`
- `Media/Managed/Assembly-UnityScript-firstpass.dll.xex`
- `Media/Managed/Assembly-UnityScript.dll.xex`
- `Media/Managed/Boo.Lang.dll.xex`
- `Media/Managed/Mono.Security.dll.xex`
- `Media/Managed/mscorlib.dll.xex`
- `Media/Managed/System.Configuration.dll.xex`
- `Media/Managed/System.dll.xex`
- `Media/Managed/System.Security.dll.xex`
- `Media/Managed/System.Xml.dll.xex`
- `Media/Managed/UnityEngine.dll.xex`
- `Media/Managed/UnityScript.Lang.dll.xex`

Do not commit these files, any generated `source/generated/*_dll/` or `source/generated/default/` output, or personal save/configuration data.

## Windows prerequisites

- Visual Studio 2022 Build Tools with the C++ workload and Windows 10/11 SDK
- CMake 3.25 or newer and Ninja
- LLVM/Clang compatible with ReXGlue 0.10.1
- Python 3.12 for the project maintenance scripts
- ReXGlue SDK 0.10.1 for Windows x64, installed locally

Download the SDK from the official [ReXGlue SDK releases](https://github.com/rexglue/rexglue-sdk/releases) and follow its own license and setup instructions. Do not copy SDK binaries into this repository.

## Generate and build

Open a Visual Studio 2022 x64 developer prompt, set `REXGLUE_SDK_ROOT` to the local SDK installation, and run from `source/`:

```powershell
cmake --preset win-amd64-release -DCMAKE_PREFIX_PATH="$env:REXGLUE_SDK_ROOT"
cmake --build --preset win-amd64-release --target FroggerRecomp_codegen
cmake --preset win-amd64-release -DCMAKE_PREFIX_PATH="$env:REXGLUE_SDK_ROOT"
cmake --build --preset win-amd64-release --parallel
```

The first configure prepares the code-generation target. Reconfiguring after code generation lets CMake pick up generated module targets. The native executable and DLLs are written below `source/out/build/win-amd64-release/`.

The maintained project also has code-generation repair and validation steps in `source/tools/`. Some repairs use local intermediate analysis files created from the builder's own game copy. Those outputs are intentionally absent from this public repository; if a generated build reports unresolved instructions or branches, stop and inspect the ReXGlue/code-generation output rather than adding proprietary analysis files to Git.

## Build check recorded for this publication

The maintained Windows x64 Release build completed successfully with ReXGlue 0.10.1, Visual Studio 2022 and the owner's local game data. That check validates the maintained working tree and its private local inputs. It does not mean this repository contains a redistributable game build or the omitted local intermediate analysis data.

## Licensing

Original project-specific source is licensed under `source/LICENSE`. RecompAchievements and its included dependencies retain their respective notices under `source/licenses/`. The Xbox 360 game, all game assets and ReXGlue SDK remain subject to their own rights and licenses.

## Launcher and installer source

Windows launcher source is under `source/launcher/`; `build.cmd` compiles it with the .NET Framework 4.x C# compiler included with Visual Studio Build Tools. The optional banner resource and all branded icon files are intentionally omitted from the source publication.

The ROM-free installer source and its integration helper are under `source/installer/`. Building an installer also requires a locally built native runtime, launcher, installer payload staging and Inno Setup 6. The Inno script refers to branding and game payload paths that are not in Git; supply your own legally usable assets and locally generated payload. Build the public no-ROM edition with the `NoROM` preprocessor define. Do not stage or publish game data or a with-ROM package.

