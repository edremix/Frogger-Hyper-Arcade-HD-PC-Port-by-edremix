Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
"""Stage a local complete ROM-free release. This script does not upload it."""
from pathlib import Path
import hashlib, os, shutil
ROOT = Path(__file__).resolve().parents[2]
version = (ROOT / "VERSION").read_text(encoding="utf-8-sig").strip()
stage = Path(os.environ.get("FROGGER_RELEASE_STAGE", ROOT / "releases" / f"public-release-{version}"))
if stage.exists(): raise SystemExit(f"Refusing to overwrite an existing release stage: {stage}")
installer_name = f"Frogger-Hyper-Arcade-HD-Edition-{version}-Setup-Without-ROM.exe"
portable_name = f"Frogger-Hyper-Arcade-HD-Edition-{version}-Windows-x64-Without-ROM.zip"
installer = ROOT / "releases" / "english-installers" / installer_name
portable = ROOT / "releases" / "recomplauncher" / portable_name
if not installer.is_file() or not portable.is_file(): raise SystemExit("Build the complete ROM-free installer and portable ZIP first.")
stage.mkdir(parents=True)
for path in (installer, portable): shutil.copy2(path, stage / path.name)
for name in ("INSTALLATION-WITHOUT-ROM.md", "ACHIEVEMENTS.md", "RECOMPLAUNCHER.md", "recomplauncher.json"):
    source = ROOT.parent / name
    if source.is_file(): shutil.copy2(source, stage / name)
allowed = {installer_name, portable_name, "INSTALLATION-WITHOUT-ROM.md", "ACHIEVEMENTS.md", "RECOMPLAUNCHER.md", "recomplauncher.json", "SHA256SUMS.txt"}
assert {p.name for p in stage.iterdir() if p.is_file()} <= allowed
files = sorted(p for p in stage.iterdir() if p.is_file())
assert not any("With-ROM" in p.name for p in files)
(stage / "SHA256SUMS.txt").write_text("".join(hashlib.sha256(p.read_bytes()).hexdigest()+"  "+p.name+"\n" for p in files), encoding="ascii")
print(f"Staged complete local ROM-free release at {stage}; no upload performed.")

