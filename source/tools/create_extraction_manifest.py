Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
"""Create a local extraction manifest from a user's already extracted game folder."""
from pathlib import Path
import hashlib, json, sys
if len(sys.argv) != 3:
    raise SystemExit("Usage: python tools/create_extraction_manifest.py <assets-folder> <manifest-output>")
root = Path(sys.argv[1]).resolve()
out = Path(sys.argv[2])
if not root.is_dir(): raise SystemExit(f"Assets folder does not exist: {root}")
files = []
for path in sorted(root.rglob("*")):
    if path.is_symlink(): raise SystemExit(f"Refusing symlink in game folder: {path}")
    if path.is_file():
        data = path.read_bytes()
        files.append({"path": path.relative_to(root).as_posix(), "size": len(data), "sha256": hashlib.sha256(data).hexdigest()})
out.write_text(json.dumps({"magic": "LOCAL", "header_size": 0, "files": files}, indent=2), encoding="utf-8")
print(f"Wrote local metadata for {len(files)} files to {out}; no game bytes were copied by this command.")

