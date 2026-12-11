"""Build a complete portable Windows x64 release containing no original game data."""
from pathlib import Path
import hashlib,json,zipfile
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT.parents[1]
COMMON=BASE/'work/installer-en/common'
version=(ROOT/'VERSION').read_text(encoding='utf-8').strip()
name=f'Frogger-Hyper-Arcade-HD-Edition-{version}-Windows-x64-Without-ROM.zip'
out=BASE/'outputs/releases/recomplauncher'
out.mkdir(parents=True,exist_ok=True)
archive=out/name
if archive.exists():raise SystemExit('Refusing to overwrite a frozen portable release')
files={p.relative_to(COMMON).as_posix():p for p in COMMON.rglob('*') if p.is_file()}
assert files['recomplauncher.json'].read_bytes()==(ROOT/'recomplauncher.json').read_bytes()
assert json.loads(files['recomplauncher.json'].read_text())['start']['program']==['Frogger-Launcher.exe']
required=['Frogger-Launcher.exe','Frogger-Launcher.exe.config','bin/FroggerRecomp.exe','support/rom-manifest.json','support/graphics-pack.json']
assert all(n in files for n in required)
assert all(not any(part.lower() in {'assets','assets-enhanced','userdata','cache','recompdata','analysis'} for part in Path(n).parts) for n in files)
assert all(not n.lower().endswith(('.xex','.sav','.stfs','.iso')) for n in files)
assert not any('Setup-' in n or n.endswith('RomIntegrator.exe') for n in files)
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for relative,path in sorted(files.items()):z.write(path,relative)
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 assert set(z.namelist())==set(files)
digest=hashlib.sha256(archive.read_bytes()).hexdigest()
archive.with_suffix('.zip.sha256').write_text(digest+'  '+name+'\n',encoding='ascii')
print(f'Full ROM-free portable release: {archive}\nSHA256 {digest}',flush=True)
