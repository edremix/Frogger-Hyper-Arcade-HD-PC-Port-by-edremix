Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
"""Recover native callbacks from contiguous code-pointer tables in PE data.

Only scans .rdata and .data, requires at least three adjacent aligned pointers
into this executable's code section, and records each table's original address.
"""
import pathlib,re,json
root=pathlib.Path(__file__).resolve().parents[1]
data=(root/'analysis/default.xex.memory.bin').read_bytes()
header=(root/'generated/default/FroggerRecomp_pch.h').read_text()
c={k:int(v,16) for k,v in re.findall(r'#define REX_(IMAGE_BASE|CODE_BASE|CODE_SIZE) 0x([0-9A-F]+)',header)}
u16=lambda o:int.from_bytes(data[o:o+2],'little')
u32=lambda o:int.from_bytes(data[o:o+4],'little')
pe=u32(60)
assert data[pe:pe+4]==b'PE\0\0'
section_start=pe+24+u16(pe+20)
registered={int(a,16) for a in re.findall(r'\{ 0x([0-9A-F]+),',(root/'generated/default/FroggerRecomp_init.cpp').read_text())}
tables=[]
targets=set()
for i in range(u16(pe+6)):
    o=section_start+i*40
    name=data[o:o+8].rstrip(b'\0').decode()
    if name not in ('.rdata','.data'):continue
    rva,size=u32(o+12),u32(o+8)
    run=[]
    for offset in range(rva,rva+size+4,4):
        value=int.from_bytes(data[offset:offset+4],'big') if offset<rva+size else 0
        if c['CODE_BASE']<=value<c['CODE_BASE']+c['CODE_SIZE'] and value%4==0:
            run.append(value)
        else:
            if len(run)>=3:
                targets.update(run)
                tables.append({'table':f"{c['IMAGE_BASE']+offset-len(run)*4:08X}",'entries':[f'{a:08X}' for a in run]})
            run=[]
hint=root/'frogger_hints.toml'
text=hint.read_text()
existing={int(a,16) for a in re.findall(r'\[functions\.0x([0-9A-F]+)\]',text)}
seeds=sorted(targets-registered-existing)
if seeds:
    text+='\n# Original native code-pointer tables (.rdata/.data, runs >= 3).\n'
    text+=''.join(f'[functions.0x{a:08X}]\n' for a in seeds)
    hint.write_text(text)
(root/'analysis/native-table-entries.json').write_text(json.dumps(tables,indent=2))
print(len(seeds),'native callback entries added from',len(tables),'tables')

