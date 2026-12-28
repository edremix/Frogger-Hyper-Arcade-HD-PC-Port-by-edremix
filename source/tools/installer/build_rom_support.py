Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
from pathlib import Path
import gzip,hashlib,json,shutil,struct,sys
ROOT=Path(__file__).resolve().parents[2]
WORK=Path(__import__('os').environ.get('FROGGER_WORK_DIR',str(ROOT/'work')))
sys.path.insert(0,str(WORK/'unity-libs'))
import UnityPy
OUT=WORK/'installer-en/support';OUT.mkdir(parents=True,exist_ok=True)
brand='Frogger Hyper Arcade HD Edition XBOX 360 PC-Port by edremix'
original=json.loads((ROOT/'extraction-manifest.json').read_text())['files']
manifest={'title':brand,'original':[],'enhanced':[]}
sha=lambda d:hashlib.sha256(d).hexdigest()
patch_count=0
for entry in original:
 rel=entry['path'].replace('\\','/')
 base=(ROOT/'assets'/rel).read_bytes();target=(ROOT/'assets-enhanced'/rel).read_bytes()
 assert len(base)==entry['size'] and sha(base)==entry['sha256'],('Original data changed',rel)
 manifest['original'].append({'path':rel,'size':len(base),'sha256':sha(base)})
 spec={'path':rel,'size':len(target),'sha256':sha(target),'patch':None}
 if base!=target:
  filename=rel.replace('/','__')+'.fgpatch.gz';spec['patch']=filename
  before=UnityPy.load(str(ROOT/'assets'/rel)).assets[0];after=UnityPy.load(str(ROOT/'assets-enhanced'/rel)).assets[0]
  spans=[]
  for id,obj in after.objects.items():
   old=before.objects.get(id)
   if old is not None and obj.get_raw_data()==old.get_raw_data():
    assert base[old.byte_start:old.byte_start+old.byte_size]==old.get_raw_data()
    assert target[obj.byte_start:obj.byte_start+obj.byte_size]==obj.get_raw_data()
    spans.append((obj.byte_start,old.byte_start,obj.byte_size))
  with (OUT/filename).open('wb') as raw:
   with gzip.GzipFile(filename='',mode='wb',compresslevel=6,fileobj=raw,mtime=0) as patch:
    patch.write(b'FGHD0001');cursor=0
    for start,offset,length in sorted(spans):
     assert start>=cursor
     if start>cursor:
      literal=target[cursor:start];patch.write(b'\0'+struct.pack('<i',len(literal))+literal)
     patch.write(b'\1'+struct.pack('<qi',offset,length));cursor=start+length
    if cursor<len(target):
     literal=target[cursor:];patch.write(b'\0'+struct.pack('<i',len(literal))+literal)
    patch.write(b'\xff')
  patch_count+=1
 manifest['enhanced'].append(spec)
(OUT/'rom-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
shutil.copy2(ROOT/'assets-enhanced/graphics-pack.json',OUT/'graphics-pack.json')
shutil.copy2(WORK/'RomIntegrator.exe',OUT/'RomIntegrator.exe')
shutil.copy2(ROOT/'installer/RomIntegrator.exe.config',OUT/'RomIntegrator.exe.config')
print(f'{len(original)} verified original files; {patch_count} HD delta patches; {sum(f.stat().st_size for f in OUT.iterdir())/1024**2:.1f} MiB support payload',flush=True)



