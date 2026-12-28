Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
# Installer source

`Frogger-English.iss` is restricted to the ROM-free installer. `build_installers.ps1` builds the C# launcher, ROM import helper, HD delta data and one Without-ROM installer. It does not build or stage a bundled-ROM installer.

`build_rom_support.py` generates local manifest and HD patch files from the user's own `assets/` and `assets-enhanced/` trees, verifying every original file against `extraction-manifest.json`. Its outputs belong under the ignored `work/` directory and must not be added to Git.

`prepare_payloads.py` prepares the local installer staging tree from already-built runtime files and generated support files. It does not copy original game assets. The installer asks the player to choose their own game package or extracted folder and integrates it during setup.

`stage_public_release.py` creates a local complete ROM-free release folder and checksums. It performs no GitHub upload, release edit or submission.

