Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
"""Preserve entry aliases lost when ReXGlue merges inline-literal code islands."""
import re
from collections import Counter
from ppc_branches import direct_branch


def repair(root):
    for folder in (root/'generated').iterdir():
        if not folder.is_dir():
            continue
        files = {p: p.read_text() for p in folder.glob('*_recomp.*.cpp')}
        label_counts=Counter(a for text in files.values() for a in re.findall(r'^loc_([0-9A-F]+):',text,re.M))
        misnamed=r'(\t// b 0x([0-9a-f]+)\n)\tsub_([0-9A-F]+)\(ctx, base\);'
        for path,text in files.items():
            files[path]=re.sub(misnamed,lambda m:m[1]+'\t(ctx, base);' if int(m[2],16)!=int(m[3],16) and label_counts[f'{int(m[2],16):08X}']==1 else m[0],text)
        pattern = r'\t// b 0x([0-9a-f]+)\n\t\(ctx, base\);'
        targets = {int(a,16) for text in files.values() for a in re.findall(pattern,text)}
        missing = r'REX_FATAL\("Unresolved call from 0x([0-9A-F]+) to 0x([0-9A-F]+)"\);'
        local_missing = {(int(s,16),int(t,16)) for text in files.values() for s,t in re.findall(missing,text)
                         if label_counts[t]==1}
        targets.update(t for _,t in local_missing)
        if not targets:
            continue
        pch=(folder/'FroggerRecomp_pch.h').read_text()
        base=int(re.search(r'REX_IMAGE_BASE 0x([0-9A-F]+)',pch)[1],16)
        image=next(p for p in (root/'analysis').glob('*.xex.memory.bin') if re.sub('[^A-Za-z0-9_]','_',p.name[:-len('.xex.memory.bin')])==folder.name).read_bytes()
        owners={}
        function_pattern=re.compile(r'^(?:DEFINE_REX_FUNC\((sub_[0-9A-F]+)\)|static void Run_(sub_[0-9A-F]+)\([^\n]*\)) \{\n[\s\S]*?^\}',re.M)
        for target in targets:
            # Original Mono PC capture: bl next; mflr r11; b over 8-byte literal.
            sources=[s for s,t in local_missing if t==target]
            if sources:
                assert all(direct_branch(image,base,s)==(target,False) for s in sources)
            else:
                pc=target-12
                assert image[pc-base-8:pc-base]==bytes.fromhex('480000057d6802a6')
                assert direct_branch(image,base,pc)==(target,False)
            matches=[]
            for path,text in files.items():
                for function in function_pattern.finditer(text):
                    if f'loc_{target:08X}:' in function[0]:
                        matches.append((path,function[1] or function[2]))
            assert len(matches)==1,(hex(target),matches)
            owners.setdefault(matches[0],[]).append(target)
        for (path,owner),entries in owners.items():
            text=files[path]
            function=next(m for m in function_pattern.finditer(text) if (m[1] or m[2])==owner)
            if function[2]:
                body=function[0].replace('\tdefault: REX_FATAL("Invalid merged Mono entry");',
                    ''.join(f'\tcase 0x{a:08X}: goto loc_{a:08X};\n' for a in entries)+'\tdefault: REX_FATAL("Invalid merged Mono entry");',1)
                wrappers=''.join(f'\nREX_EXTERN(mono_entry_{a:08X}) {{ Run_{owner}(ctx,base,0x{a:08X}); }}\n' for a in entries)
                files[path]=text[:function.start()]+body+wrappers+text[function.end():]
                continue
            prefix=text[:function.start()]
            body=function[0][len(f'DEFINE_REX_FUNC({owner})'):]
            suffix=text[function.end():]
            marker=body.index('\t// ')
            dispatch='\tswitch(entry) {\n\tcase 0: break;\n'+''.join(f'\tcase 0x{a:08X}: goto loc_{a:08X};\n' for a in entries)+'\tdefault: REX_FATAL("Invalid merged Mono entry");\n\t}\n'
            body=body[:marker]+dispatch+body[marker:]
            wrappers=f'\nDEFINE_REX_FUNC({owner}) {{ Run_{owner}(ctx,base,0); }}\n'
            wrappers+=''.join(f'REX_EXTERN(mono_entry_{a:08X}) {{ Run_{owner}(ctx,base,0x{a:08X}); }}\n' for a in entries)
            files[path]=prefix+f'static void Run_{owner}(PPCContext& ctx, uint8_t* base, uint32_t entry)'+body+wrappers+suffix
        for path,text in files.items():
            text=re.sub(pattern,lambda m:f'\t// b 0x{m[1]}\n\tmono_entry_{int(m[1],16):08X}(ctx, base);',text)
            text=re.sub(missing,lambda m:f'mono_entry_{int(m[2],16):08X}(ctx, base);' if (int(m[1],16),int(m[2],16)) in local_missing else m[0],text)
            if path.read_text()!=text:
                path.write_text(text)
        for header in folder.glob('*_funcs.*.h'):
            text=header.read_text()
            source=folder/(header.name.replace('_funcs.','_recomp.').removesuffix('.h')+'.cpp')
            used=source.read_text() if source.exists() else ''
            declarations='\n'.join(f'DECLARE_REX_FUNC(mono_entry_{a:08X});' for a in sorted(targets)
                                   if f'mono_entry_{a:08X}(ctx' in used and f'DECLARE_REX_FUNC(mono_entry_{a:08X});' not in text)
            if 'DECLARE_REX_FUNC();' in text:
                text=text.replace('DECLARE_REX_FUNC();',declarations)
            elif declarations:
                text+='\n'+declarations+'\n'
            if header.read_text()!=text:header.write_text(text)
        print(folder.name,len(targets),'byte-verified merged entry aliases restored')

