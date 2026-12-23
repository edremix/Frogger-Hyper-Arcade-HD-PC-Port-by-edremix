Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
"""Use original AOT method bounds for missing branches within the same method."""
import bisect,json,pathlib,re,sys,tomllib
root=pathlib.Path(__file__).resolve().parents[1]
all_exports=json.loads((root/'analysis/mono-exports.json').read_text())
pending={};report=[]
for module,raw_exports in all_exports.items():
    folder=root/'generated'/module
    exports={k:int(v,16) for k,v in raw_exports.items()}
    header=(folder/'FroggerRecomp_pch.h').read_text()
    base=int(re.search(r'REX_IMAGE_BASE 0x([0-9A-F]+)',header)[1],16)
    data=next(p for p in (root/'analysis').glob('*.xex.memory.bin') if re.sub('[^A-Za-z0-9_]','_',p.name[:-len('.xex.memory.bin')])==module).read_bytes()
    start=exports['code_offsets']-base
    end=min(a for a in exports.values() if a>exports['code_offsets'])-base
    offsets=sorted({int.from_bytes(data[o:o+4],'big') for o in range(start,end,4) if int.from_bytes(data[o:o+4],'big')<exports['methods_end']-exports['methods']})
    addresses=[exports['methods']+o for o in offsets]+[exports['methods_end']]
    candidates={}
    for file in folder.glob('*_recomp.*.cpp'):
        for source,target in re.findall(r'REX_FATAL\("Unresolved (?:branch|call) from 0x([0-9A-F]+) to 0x([0-9A-F]+)"\)',file.read_text()):
            source,target=int(source,16),int(target,16)
            i=bisect.bisect_right(addresses,source)-1
            if 0<=i<len(addresses)-1 and addresses[i]<=target<addresses[i+1]:
                candidates.setdefault(addresses[i],(addresses[i+1],set()))[1].add((source,target))
    if not candidates:continue
    hint=root/'hints'/(module+'.toml');text=hint.read_text();parsed=tomllib.loads(text).get('functions',{})
    added=0
    for owner,(end,branches) in sorted(candidates.items()):
        # The metadata's final span can include shared assembler trampolines.
        # Restrict this repair to independently verified ordinary methods.
        if data[owner-base:owner-base+10]!=bytes.fromhex('7c0802a6f8010010f821') or end-owner>0x10000:
            continue
        key=f'0x{owner:08X}';config=parsed.get(key,{})
        if 'size' in config or 'end' in config:continue
        # Drop a trailing Mono throw helper only if all missing targets precede
        # it and the ordinary method has an immediately preceding return.
        for address in range(max(max(s,t) for s,t in branches)+4,end-12,4):
            p=address-base
            if data[p-4:p+6]==bytes.fromhex('4e8000203c6002006063') and data[p+8:p+12]==bytes.fromhex('7c8802a6'):
                end=address;break
        assert owner<end and all(owner<=s<end and owner<=t<end for s,t in branches)
        if key in parsed:
            declaration=f'[functions.{key}]'
            assert text.count(declaration)==1
            text=text.replace(declaration,declaration+f'\n# Original Mono code_offsets extent for local control flow.\nend = 0x{end:08X}',1)
        else:
            text+=f'\n[functions.{key}]\n# Original Mono code_offsets extent for local control flow.\nend = 0x{end:08X}\n'
        report.append(dict(module=module,address=owner,end=end,branches=sorted(branches)))
        added+=1
    if added:
        pending[hint]=text
        print(module,added,'original method extents;',sum(len(v[1]) for v in candidates.values()),'missing local branches')
if '--write' in sys.argv:
    for hint,text in pending.items():hint.write_text(text)
    (root/'analysis/mono-method-extents.json').write_text(json.dumps(report,indent=2))
print(len(report),'verified extent hints', 'written' if '--write' in sys.argv else '(dry run)')

