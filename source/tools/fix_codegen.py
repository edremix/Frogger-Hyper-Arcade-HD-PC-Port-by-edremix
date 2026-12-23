Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
"""Repair verified ReXGlue 0.10.1 translation gaps used by this Mono AOT game.

Handles PC capture, validated local labels/calls, CR-linked branches, original
overflow divisions and relocated dispatcher lookup. Unsupported instructions
without an implemented and byte-checked translation remain explicit failures.
"""
import pathlib,re,json
from ppc_branches import conditional_branch,direct_branch
from ppc_integer import division
root=pathlib.Path(__file__).resolve().parents[1]
# The runtime compatibility layer relocates table storage to keep packed XEX
# images separate. Generated headers otherwise hardcode IMAGE_BASE+IMAGE_SIZE.
# Route through the SDK's existing host dispatcher, including all DLLs.
for header in (root/'generated').rglob('*_pch.h'):
    original=header.read_text()
    old='  (*(PPCFunc**)(x + REX_IMAGE_BASE + REX_IMAGE_SIZE + (u64(u32(y) - REX_CODE_BASE) * 2)))'
    new='  ((ctx.last_indirect_target = u32(y)), rex::runtime::ResolveIndirectFunction(u32(y)))'
    updated=original.replace(old,new)
    updated=updated.replace('  (rex::runtime::ResolveIndirectFunction(u32(y)))',new)
    if updated!=original:header.write_text(updated)
pattern=re.compile(r'(\t// bl 0x([0-9a-fA-F]+)\n\tctx\.lr = 0x([0-9a-fA-F]+);\n)\t(?:goto loc_|sub_)([0-9a-fA-F]+)(?:\(ctx, base\))?;')
count=0
def fix(m):
    global count
    if len({int(m[i],16) for i in (2,3,4)}) != 1: return m[0]
    count+=1
    return m[1]+'\t// bl-next: LR is set above; execution continues here.'
for path in (root/'generated').rglob('*_recomp.*.cpp'):
    text=path.read_text()
    updated=pattern.sub(fix,text)
    # SSE blend_ps has four lanes and accepts a four-bit immediate. The
    # recompiler sometimes retains unused upper bits from the guest mask.
    updated=re.sub(r'(simde_mm_blend_ps\([^\n]*, )(\d+)(\)\))',
                   lambda m:m[1]+str(int(m[2])&15)+m[3],updated)
    if updated != text: path.write_text(updated)
print(f'Preserved bl-next semantics at {count} sites.')

# The same SDK misses labels for some intra-function branches. Reconstruct
# emitted instruction addresses from function starts and explicit block labels.
# Every assembly comment represents one 4-byte PPC instruction. A BL's emitted
# LR value independently checks the address reconstruction before using it.
inserted=0
resolved=0
remaining=[]
verified_path=root/'analysis'/'verified-mono-entries.json'
verified=json.loads(verified_path.read_text()) if verified_path.exists() else {}
exports_path=root/'analysis'/'mono-exports.json'
if exports_path.exists():
    for module,exports in json.loads(exports_path.read_text()).items():
        verified.setdefault(module,[]).extend(address for name,address in exports.items()
            if not name.endswith('_p') and (name.startswith(('ut_','generic_trampoline_','rgctx_fetch_trampoline_','delegate_invoke_impl_'))
                or name in ('restore_context','call_filter','throw_exception','rethrow_exception','throw_corlib_exception',
                            'nullified_class_init_trampoline','generic_class_init_trampoline')))
calls=0
linked_branches=0
guard_islands=0
divisions=0
image_files={re.sub('[^A-Za-z0-9_]','_',p.name[:-len('.xex.memory.bin')]):p
             for p in (root/'analysis').glob('*.xex.memory.bin')}
images={}
for path in (root/'generated').rglob('*_recomp.*.cpp'):
    original=path.read_text()
    sections=original.split('DEFINE_REX_FUNC(')
    mappings=path.parent/'FroggerRecomp_init.cpp'
    registered={a for a in re.findall(r'\{ 0x([0-9A-F]+),',mappings.read_text())} if mappings.exists() else set()
    callable_entries=set(verified.get(path.parent.name,[])) & registered
    image=None
    image_base=0
    if path.parent.name in image_files:
        if path.parent.name not in images:images[path.parent.name]=image_files[path.parent.name].read_bytes()
        image=images[path.parent.name]
        pch=(path.parent/'FroggerRecomp_pch.h').read_text()
        image_base=int(re.search(r'REX_IMAGE_BASE 0x([0-9A-F]+)',pch)[1],16)
    for section_index in range(1,len(sections)):
        section=sections[section_index]
        name=re.match(r'sub_([0-9A-F]+)',section)
        labels=set(re.findall(r'^(loc_[0-9A-F]+):',section,re.M))
        def local_branch(m):
            global resolved
            label='loc_'+m[1]
            if label not in labels:return m[0]
            resolved+=1
            return 'goto '+label+';'
        section=re.sub(r'REX_FATAL\("Unresolved branch from 0x[0-9A-F]+ to 0x([0-9A-F]+)"\);',local_branch,section)
        def linked_condition(m):
            global linked_branches
            if image is None:return m[0]
            pc=int(m[1],16)
            branch=conditional_branch(image,image_base,pc)
            if not branch or not branch[2] or f'{branch[0]:08X}' not in registered:return m[0]
            linked_branches+=1
            return f'ctx.lr = 0x{pc+4:08X};\n\tif ({branch[1]}) {{ REX_CALL_INDIRECT_FUNC(0x{branch[0]:08X}); }}'
        section=re.sub(r'REX_UNIMPLEMENTED\(0x([0-9A-F]+), "[a-z0-9_]+"\);',linked_condition,section)
        def integer_division(m):
            global divisions
            if image is None:return m[0]
            emitted=division(image,image_base,int(m[1],16),m[2])
            if emitted is None:return m[0]
            divisions+=1
            return emitted
        section=re.sub(r'REX_UNIMPLEMENTED\(0x([0-9A-F]+), "(div(?:w|d)u?o\.?)"\);',integer_division,section)
        def guard_call(m):
            global guard_islands
            if image is None:return m[0]
            target=int(m[2],16)
            if target!=int(m[4],16):return m[0]
            condition=conditional_branch(image,image_base,target)
            back=direct_branch(image,image_base,target+4)
            if not condition or condition[2] or not back or back[1] or back[0]!=int(m[3],16):return m[0]
            if f'{condition[0]:08X}' not in callable_entries:return m[0]
            guard_islands+=1
            return m[1]+f'\tif ({condition[1]}) {{ REX_CALL_INDIRECT_FUNC(0x{condition[0]:08X}); }}'
        section=re.sub(r'(\t// bl 0x([0-9a-fA-F]+)\n\tctx\.lr = 0x([0-9A-F]+);\n)\tgoto loc_([0-9A-F]+);',guard_call,section)
        def local_call(m):
            global calls
            address=m[2].upper()
            if address not in callable_entries or address!=m[3]:return m[0]
            calls+=1
            return m[1]+'\tREX_CALL_INDIRECT_FUNC(0x'+address+');'
        section=re.sub(r'(\t// bl 0x([0-9a-fA-F]+)\n\tctx\.lr = 0x[0-9A-F]+;\n)\tgoto loc_([0-9A-F]+);',local_call,section)
        sections[section_index]=section
        missing=set(re.findall(r'goto (loc_[0-9A-F]+)',section))-labels
        # A BL to a separately emitted entry is a call, not a local goto.
        # Keep the generated LR assignment and dispatch the existing entry.
        for label in list(missing):
            address=label[4:]
            if address not in registered:continue
            call=re.compile(r'(\t// bl 0x'+address.lower()+r'\n\tctx\.lr = 0x[0-9A-F]+;\n)\tgoto '+label+r';')
            section,n=call.subn(lambda m:m[1]+'\tREX_CALL_INDIRECT_FUNC(0x'+address+');',section)
            if n:missing.remove(label)
        sections[section_index]=section
        if not missing or not name: continue
        pc=int(name[1],16)
        lines=section.splitlines(keepends=True)
        locations={}
        valid=True
        instructions=[]
        anchors={0:pc}
        pending_label=None
        for i,line in enumerate(lines):
            label=re.match(r'(loc_([0-9A-F]+)):',line)
            if label:
                pc=int(label[2],16)
                pending_label=pc
            asm=re.match(r'\t// ([a-z.][a-z0-9_.]*)(?:\s|$)',line)
            if not asm or line.startswith('\t// bl-next'): continue
            index=len(instructions)
            if pending_label is not None:
                anchors[index]=pending_label
                pending_label=None
            if asm[1] in ('bl','bctrl','bclrl') and i+1<len(lines):
                lr=re.search(r'ctx\.lr = 0x([0-9A-F]+);',lines[i+1])
                if lr: anchors[index]=int(lr[1],16)-4
            instructions.append(i)
            pc+=4
        checked={}
        ordered=sorted(anchors.items())
        for index,address in ordered: checked[index]=address
        for (a,addr),(b,end) in zip(ordered,ordered[1:]):
            if end-addr == (b-a)*4:
                for index in range(a,b):checked[index]=addr+(index-a)*4
        for index,address in checked.items():
            target=f'loc_{address:08X}'
            if target in missing:locations.setdefault(target,[]).append(instructions[index])
        repaired={m for m in missing if len(locations.get(m,[]))==1}
        if repaired:
            for label in repaired:
                i=locations[label][0]
                lines[i]=label+':\n'+lines[i]
                inserted+=1
            sections[section_index]=''.join(lines)
        if missing-repaired:
            remaining.append((str(path.relative_to(root)),name[1],sorted(missing-repaired)))
    updated='DEFINE_REX_FUNC('.join(sections)
    if updated!=original:path.write_text(updated)
print(f'Restored {inserted} missing labels with checked instruction addresses.')
print(f'Resolved {resolved} conditional branches to labels present in the same function.')
print(f'Restored {calls} calls to byte-verified Mono entries.')
print(f'Translated {linked_branches} CR-linked branches and {guard_islands} verified guard islands.')
print(f'Translated {divisions} original overflow-reporting divisions.')
(root/'analysis').mkdir(exist_ok=True)
(root/'analysis'/'unrepaired-labels.json').write_text(json.dumps(remaining,indent=2))
if remaining:
    print(f'Unrepaired functions: {len(remaining)}; details: analysis/unrepaired-labels.json')
    raise SystemExit(1)

from merged_entries import repair
repair(root)
from fix_mono_switch_registers import repair as repair_switch_registers
repair_switch_registers(root)
from fix_vector_pack import repair as repair_vector_pack
repair_vector_pack(root)
from fix_empty_plt import repair as repair_empty_plt
repair_empty_plt(root)
from fix_display_dimensions import repair as repair_display_dimensions
repair_display_dimensions(root)
from fix_save_diagnostic import repair as repair_save_diagnostic
repair_save_diagnostic(root)

