Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
"""Prepare only a local ROM-free installer payload. Never copies game assets."""
from pathlib import Path
import json, os, shutil

ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT.parent
WORK = Path(os.environ.get("FROGGER_WORK_DIR", ROOT / "work"))
STAGE = WORK / "installer-en"
COMMON = STAGE / "common"
SUPPORT = STAGE / "support"
SUPPORT.mkdir(parents=True, exist_ok=True)
COMMON.mkdir(parents=True, exist_ok=True)

def copy(src, dest):
    src, dest = Path(src), Path(dest)
    if not src.is_file():
        raise FileNotFoundError(f"Required build input is missing: {src}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)

for p in (ROOT / "bin").iterdir():
    if p.is_file() and p.suffix.lower() in {".dll", ".exe"}:
        copy(p, COMMON / "bin" / p.name)
for name in ("Frogger-Launcher.exe", "Frogger-Launcher.exe.config", "VERSION", "recomplauncher.json"):
    copy(ROOT / name, COMMON / name)

# Keep the release documentation and third-party notices, without screenshots.
for name in ("README.md", "ACHIEVEMENTS.md", "GRAPHICS.md", "PERFORMANCE.md", "RECOMPLAUNCHER.md", "INSTALLATION-WITHOUT-ROM.md"):
    path = REPO / name
    if path.is_file():
        copy(path, COMMON / name)
for path in (ROOT / "licenses").rglob("*"):
    if path.is_file():
        copy(path, COMMON / "licenses" / path.relative_to(ROOT / "licenses"))

for name in ("rom-manifest.json", "graphics-pack.json", "RomIntegrator.exe", "RomIntegrator.exe.config"):
    copy(SUPPORT / name, COMMON / "support" / name)
for path in SUPPORT.glob("*.fgpatch.gz"):
    copy(path, COMMON / "support" / path.name)

install = REPO / "INSTALLATION-WITHOUT-ROM.md"
if install.is_file():
    (STAGE / "INSTALLATION-WITHOUT-ROM.txt").write_text(install.read_text(encoding="utf-8-sig"), encoding="utf-8-sig")

sdk_root = os.environ.get("REXGLUE_SDK_ROOT")
if sdk_root:
    sdk_licenses = Path(sdk_root) / "licenses"
    if sdk_licenses.is_dir():
        for path in sdk_licenses.rglob("*"):
            if path.is_file(): copy(path, COMMON / "licenses" / "ReXGlue-SDK" / path.relative_to(sdk_licenses))

# Explicitly reject a full-data staging tree from an older local build.
if any((STAGE / name).exists() for name in ("game-data", "assets", "assets-enhanced")):
    raise SystemExit("Refusing payload staging that contains original game data")
print(f"Prepared local ROM-free installer payload: {COMMON}", flush=True)


