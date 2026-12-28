Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
"""Build a local complete ROM-free portable ZIP; never includes game data."""
from pathlib import Path
import hashlib, json, os, zipfile
ROOT = Path(__file__).resolve().parents[1]
WORK = Path(os.environ.get("FROGGER_WORK_DIR", ROOT / "work"))
COMMON = WORK / "installer-en" / "common"
version = (ROOT / "VERSION").read_text(encoding="utf-8-sig").strip()
name = f"Frogger-Hyper-Arcade-HD-Edition-{version}-Windows-x64-Without-ROM.zip"
out = ROOT / "releases" / "recomplauncher"
out.mkdir(parents=True, exist_ok=True)
archive = out / name
if archive.exists():
    raise SystemExit(f"Refusing to overwrite an existing complete release: {archive}")
files = {p.relative_to(COMMON).as_posix(): p for p in COMMON.rglob("*") if p.is_file()}
assert files["recomplauncher.json"].read_bytes() == (ROOT / "recomplauncher.json").read_bytes()
assert json.loads(files["recomplauncher.json"].read_text(encoding="utf-8-sig"))["start"]["program"] == ["Frogger-Launcher.exe"]
required = ["Frogger-Launcher.exe", "Frogger-Launcher.exe.config", "bin/FroggerRecomp.exe", "support/rom-manifest.json", "support/graphics-pack.json"]
assert all(n in files for n in required)
assert all(not any(part.lower() in {"assets", "assets-enhanced", "userdata", "cache", "recompdata", "analysis", "game-data"} for part in Path(n).parts) for n in files)
assert all(not n.lower().endswith((".xex", ".sav", ".stfs", ".iso", ".fgpatch.gz")) for n in files if not n.startswith("support/"))
with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for relative, path in sorted(files.items()): z.write(path, relative)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None and set(z.namelist()) == set(files)
digest = hashlib.sha256(archive.read_bytes()).hexdigest()
archive.with_suffix(".zip.sha256").write_text(digest + "  " + name + "\n", encoding="ascii")
print(f"ROM-free portable package built locally: {archive}\nSHA256 {digest}", flush=True)

