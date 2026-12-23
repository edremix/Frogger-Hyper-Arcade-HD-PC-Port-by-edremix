Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
# Frogger Hyper Arcade HD Edition XBOX 360 PC-Port by edremix

## Installer build sources

`Frogger-English.iss` builds both production variants. Define `NoROM` for the
ROM-free installer; omit it for the bundled-data installer. `WorkspaceTest` is
only for isolated validation: it omits Start menu shortcuts and the uninstall
registry entry when the development sandbox forbids those system writes. Never
distribute that test build instead of the production installers.

`RomIntegrator.cs` is a .NET Framework 4.8 x64 helper. It reads the tested
single-hash-table STFS layout or a supplied extracted folder, validates all
131 original file hashes, and reconstructs enhanced data with checked COPY/
LITERAL delta streams. Original ROM input is read only. Temporary preparation
finishes before Inno Setup installs application files; external game-data entries
are tracked by the normal installer/uninstaller. User saves/cache are not payloads.
The helper explicitly handles long paths and uses a runtime configuration for
modern .NET file-path handling. Python is not needed on the target PC.

`build_rom_support.py` creates 27 compressed HD delta patches and the ROM
manifest. It requires the developer UnityPy environment used by the graphics-pack
builder. Unchanged serialized objects are copied from the supplied original
files; the ROM-free payload does not bundle original game-data files.
`prepare_payloads.py` prepares English runtime/docs and the full-data variant,
excluding the runtime-generated `Media/debug.log`.

After building the native runtime with the existing pinned SDK toolchain, run:

```powershell
.\tools\installer\build_installers.ps1 -Compiler 'C:\path\to\ISCC.exe' -Python 'C:\path\to\python.exe'
```

The installed Inno Setup 6 compiler is used. Release files go to
`outputs/releases/english-installers/`. Rebuilding changes the executable hashes;
repeat validation and refresh its report rather than relying on an old test record.

Silent installation accepts `/ROMFILE="path"` or `/ROMDIR="path"` for the
ROM-free edition. Ordinary users select the same source through the English wizard.
Invalid sources fail before application file installation. Both production
variants share one application identity and preserve user-created save/cache data.

