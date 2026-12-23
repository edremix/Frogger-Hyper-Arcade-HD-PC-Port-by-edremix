Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
"""Recover Mono AOT entries from a decoded image using its actual PPC prolog.

Only accepts mflr r0; std r0,16(r1); stdu r1,-N(r1), with a negative,
16-byte-aligned frame. This is the sequence at the two independently reached
missing methods 0x884977F0 and 0x8848ED20. It does not infer code from arbitrary
data pointers or suppress any unresolved instruction.
"""
import pathlib,re,tomllib,json
root=pathlib.Path(__file__).resolve().parents[1]
manifest=tomllib.loads((root/'FroggerRecomp_manifest.toml').read_text())
verified={}
for module in manifest['modules']:
    name=pathlib.Path(module['file_path']).name
    image_path=root/'analysis'/(name+'.memory.bin')
    if not image_path.exists():continue
    dirname=re.sub('[^A-Za-z0-9_]','_',name[:-4])
    header=(root/'generated'/dirname/'FroggerRecomp_pch.h').read_text()
    constants={key:int(value,16) for key,value in re.findall(r'#define REX_(IMAGE_BASE|CODE_BASE|CODE_SIZE) 0x([0-9A-F]+)',header)}
    data=image_path.read_bytes()
    start=constants['CODE_BASE']-constants['IMAGE_BASE']
    end=start+constants['CODE_SIZE']
    assert end<=len(data)
    hint=root/'hints'/(dirname+'.toml')
    content=hint.read_text()
    existing={int(a,16) for a in re.findall(r'\[functions\.0x([0-9A-F]+)\]',content)}
    seeds=[]
    funclets=[]
    trampolines=[]
    entries=[]
    for offset in range(start,end-12,4):
        address=constants['IMAGE_BASE']+offset
        words=([int.from_bytes(data[offset+j:offset+j+4],'big') for j in range(0,64,4)]
               if data[offset:offset+4] in (bytes.fromhex('801e0004'),bytes.fromhex('817e0004')) else [])
        specific_trampoline=(bool(words) and words[0]==0x801e0004 and words[1]&0xffff0000==0x3d600000 and
            words[2]&0xffff0000==0x616b0000 and words[3]==0x7d6b002e and
            words[4]==0x7d6903a6 and words[5]&0xffff0000==0x3d600000 and
            words[6]&0xffff0000==0x616b0000 and words[7]==0x7c0b002e and words[8]==0x4e800420)
        rgctx_trampoline=(bool(words) and words[0]==0x801e0004 and words[1]&0xffff0000==0x3d600000 and
            words[2]&0xffff0000==0x616b0000 and words[3]==0x7d8b002e and
            words[4]&0xffff0000==0x3d600000 and words[5]&0xffff0000==0x616b0000 and
            words[6:9]==[0x7d6b002e,0x7d6903a6,0x4e800420])
        imt_trampoline=(bool(words) and words[0]==0x817e0004 and words[1]&0xffff0000==0x3c000000 and
            words[2]&0xffff0000==0x60000000 and words[3:16]==[
                0x7d6b002e,0x800b0000,0x7c006000,0x41820014,0x2c000000,
                0x4182001c,0x396b0008,0x4bffffe8,0x816b0004,0x816b0000,
                0x7d6903a6,0x4e800420,0x7fe00008])
        if specific_trampoline or rgctx_trampoline or imt_trampoline:
            entries.append(address)
            if address not in existing:trampolines.append((address,64 if imt_trampoline else 36))
            continue
        stack_funclet=(data[offset:offset+6]==bytes.fromhex('800100009401') and
            data[offset+8:offset+12]==bytes.fromhex('7c0802a6') and
            int.from_bytes(data[offset+6:offset+8],'big',signed=True)<0 and
            int.from_bytes(data[offset+6:offset+8],'big',signed=True)%16==0)
        leaf_funclet=(data[offset:offset+6]==bytes.fromhex('7c0802a6901f') and
            data[offset+8:offset+10]==bytes.fromhex('807f') and
            int.from_bytes(data[offset+6:offset+8],'big')%4==0)
        exception_helper=(data[offset:offset+4]==bytes.fromhex('3c600200') and
            data[offset+4:offset+6]==bytes.fromhex('6063') and
            data[offset+8:offset+12]==bytes.fromhex('7c8802a6'))
        if stack_funclet or leaf_funclet or exception_helper:
            entries.append(address)
            if address not in existing:funclets.append(address)
            continue
        if data[offset:offset+10]!=bytes.fromhex('7c0802a6f8010010f821'):continue
        word=int.from_bytes(data[offset+8:offset+12],'big')
        displacement=(word&0xfffc)
        if displacement&0x8000:displacement-=65536
        if displacement>=0 or displacement%16:continue
        entries.append(address)
        if address not in existing:seeds.append(address)
    if seeds or funclets or trampolines:
        content+='\n# Mono method entries verified against decoded PPC prologs.\n'
        content+=''.join(f'[functions.0x{a:08X}]\n' for a in seeds)
        content+='\n# Mono local finally/filter funclets: shared parent registers.\n'
        content+=''.join(f'[functions.0x{a:08X}]\nshare_registers = true\n' for a in funclets)
        content+='\n# Complete original Mono specific, RGCTX and IMT trampoline slots.\n'
        content+=''.join(f'[functions.0x{a:08X}]\nsize = {size}\nshare_registers = true\n' for a,size in trampolines)
        hint.write_text(content)
    print(name,len(seeds),'verified prolog entries added')
    print(name,len(funclets),'verified finally/filter funclets added')
    print(name,len(trampolines),'verified specific trampoline slots added')
    verified[dirname]=[f'{a:08X}' for a in entries]
(root/'analysis'/'verified-mono-entries.json').write_text(json.dumps(verified,indent=2))

