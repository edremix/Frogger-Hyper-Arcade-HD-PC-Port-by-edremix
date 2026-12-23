Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
"""Recover original Mono assembler entry addresses from XEX export ordinals."""
import pathlib,re,json,tomllib
root=pathlib.Path(__file__).resolve().parents[1]
manifest=tomllib.loads((root/'FroggerRecomp_manifest.toml').read_text())
result={}
u32=lambda data,offset:int.from_bytes(data[offset:offset+4],'big')
for module in manifest['modules']:
    source=root/module['file_path']
    name=source.name
    dirname=re.sub('[^A-Za-z0-9_]','_',name[:-4])
    xex=source.read_bytes()
    security=u32(xex,0x10)
    base=u32(xex,security+0x110)
    table=u32(xex,security+0x160)-base
    data=(root/'analysis'/(name+'.memory.bin')).read_bytes()
    assert 0<=table<len(data)-44
    export_base=u32(data,table+0x20)<<16
    count=u32(data,table+0x24)
    first=u32(data,table+0x28)
    header=(root/'generated'/dirname/'FroggerRecomp_pch.h').read_text()
    code={k:int(v,16) for k,v in re.findall(r'#define REX_(CODE_BASE|CODE_SIZE) 0x([0-9A-F]+)',header)}
    hint=root/'hints'/(dirname+'.toml')
    content=hint.read_text()
    existing={int(v,16) for v in re.findall(r'\[functions\.0x([0-9A-F]+)\]',content)}
    exports={}
    added=0
    for symbol,ordinal in re.findall(r'(\S+)\s+@(\d+)',source.with_suffix('.def').read_text()):
        index=int(ordinal)-first
        assert 0<=index<count,(name,symbol,index,count)
        address=export_base+u32(data,table+44+index*4)
        exports[symbol]=f'{address:08X}'
        helper=(symbol.startswith(('ut_','generic_trampoline_','rgctx_fetch_trampoline_','delegate_invoke_impl_')) or
                symbol in ('restore_context','call_filter','throw_exception','rethrow_exception','throw_corlib_exception',
                           'nullified_class_init_trampoline','generic_class_init_trampoline'))
        if not helper or symbol.endswith('_p'):continue
        assert code['CODE_BASE']<=address<code['CODE_BASE']+code['CODE_SIZE'],(symbol,address)
        if address not in existing:
            content+=f'\n# Original XEX export {symbol} @{ordinal}\n[functions.0x{address:08X}]\nshare_registers = true\n'
            existing.add(address)
            added+=1
    if added:hint.write_text(content)
    result[dirname]=exports
    print(name,added,'exported assembler entries added')
(root/'analysis'/'mono-exports.json').write_text(json.dumps(result,indent=2))

