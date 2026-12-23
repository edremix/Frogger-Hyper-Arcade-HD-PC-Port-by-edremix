Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
"""Use original CTR targets when Mono's dispatcher overwrites the index register."""
import json,re


def repair(root):
    records=json.loads((root/'analysis/mono-switch-targets.json').read_text())
    expected={(r['module'],r['index'],tuple(r['labels'])) for r in records if r['index'] in (0,3,4)}
    pattern=re.compile(r'(\t// bctr \n)\tswitch \(ctx\.r(0|3|4)\.u32\) \{\n([\s\S]*?)\t\}')
    changed=0
    for file in (root/'generated').rglob('*_recomp.*.cpp'):
        original=file.read_text()
        def fix(match):
            nonlocal changed
            cases=re.findall(r'\tcase (\d+):\n\t\tgoto loc_([0-9A-F]+);',match[3])
            labels=tuple(int(a,16) for _,a in cases)
            if (file.parent.name,int(match[2]),labels) not in expected:return match[0]
            assert [int(i) for i,_ in cases]==list(range(len(labels)))
            assert match[3].endswith('\tdefault:\n\t\t__builtin_trap(); // Switch case out of range\n')
            # The exact original sequence loads the target into r3 and mtctr r3.
            # Thus r3 no longer holds the index; r4 is scaled and r0 is a slot.
            # Dispatch on the real bctr operand rather than a clobbered index.
            changed+=1
            return match[1]+'\t// Original Mono table target is already in CTR.\n\tswitch (ctx.ctr.u32) {\n'+''.join(
                f'\tcase 0x{a:08X}:\n\t\tgoto loc_{a:08X};\n' for a in dict.fromkeys(labels)
            )+'\tdefault:\n\t\tREX_FATAL("Unexpected original Mono switch target {:08X}", ctx.ctr.u32);\n\t}'
        updated=pattern.sub(fix,original)
        if updated!=original:file.write_text(updated)
    print(changed,'Mono switches repaired using their original CTR target')

