Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
"""Describe original out-of-line finally bodies separately from their owner."""
import pathlib,json,re,tomllib
from ppc_branches import direct_branch
root=pathlib.Path(__file__).resolve().parents[1]
for record in json.loads((root/'analysis/mono-method-extents.json').read_text()):
    module,owner,end=record['module'],record['address'],record['end']
    hint=root/'hints'/(module+'.toml');text=hint.read_text()
    functions=tomllib.loads(text)['functions']
    if functions[f'0x{owner:08X}'].get('end')!=end:continue
    internal=sorted(int(k,16) for k,v in functions.items() if owner<int(k,16)<end and not v.get('parent'))
    if not internal:continue
    if any(not functions[f'0x{entry:08X}'].get('share_registers') for entry in internal):
        declaration=f'[functions.0x{owner:08X}]'
        block=re.search(re.escape(declaration)+r'\n[^\[]*',text)[0]
        hint.write_text(text.replace(block,re.sub(r'end = 0x[0-9A-F]+\n','',block),1))
        print(module,f'{owner:08X}','extent omitted: independent nested entry')
        continue
    header=(root/'generated'/module/'FroggerRecomp_pch.h').read_text()
    base=int(re.search(r'REX_IMAGE_BASE 0x([0-9A-F]+)',header)[1],16)
    image=next(p for p in (root/'analysis').glob('*.xex.memory.bin') if re.sub('[^A-Za-z0-9_]','_',p.name[:-len('.xex.memory.bin')])==module).read_bytes()
    chunks=[]
    for i,entry in enumerate(internal):
        assert functions[f'0x{entry:08X}']['share_registers']
        assert direct_branch(image,base,entry-8)==(entry,True)
        skip=direct_branch(image,base,entry-4)
        limit=internal[i+1] if i+1<len(internal) else end
        assert skip and not skip[1] and entry<skip[0]<limit
        chunks.append((skip[0],limit))
    declaration=f'[functions.0x{owner:08X}]'
    block=re.search(re.escape(declaration)+r'\n[^\[]*',text)[0]
    updated=re.sub(r'end = 0x[0-9A-F]+',f'end = 0x{internal[0]:08X}',block)
    assert updated!=block
    text=text.replace(block,updated,1)
    for start,limit in chunks:
        assert f'0x{start:08X}' not in functions
        text+=f'\n# Continuation after original callable finally body.\n[functions.0x{start:08X}]\nparent = 0x{owner:08X}\nend = 0x{limit:08X}\nshare_registers = true\n'
    hint.write_text(text)
    print(module,f'{owner:08X}',len(chunks),'finally continuations separated')

