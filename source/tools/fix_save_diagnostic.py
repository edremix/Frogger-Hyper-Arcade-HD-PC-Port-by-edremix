Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
"""Replace every compiled path through the byte-verified debug-only method."""
from pathlib import Path
import hashlib
import re


def repair(root):
    data=(root/'analysis/Assembly-CSharp.dll.xex.memory.bin').read_bytes()
    assert hashlib.sha256(data[0x410B0:0x411D0]).hexdigest()=='c77fd4de5b9d5545e2afb2d15a291524fad78a4ed1d64bdd5b38f0d114db9db3'
    pattern=re.compile(r'DEFINE_REX_FUNC\(sub_880A10B0\) \{.*?(?=\nDEFINE_REX_FUNC|\Z)',re.S)
    body='''DEFINE_REX_FUNC(sub_880A10B0) {
\tREX_FUNC_PROLOGUE();
\t// PC: read-only native replacement of the original debug byte printer.
\textern void FroggerSaveDiagnostic(PPCContext&, uint8_t*);
\tFroggerSaveDiagnostic(ctx, base);
}
'''
    found=0;changed=0
    for path in (root/'generated/Assembly_CSharp_dll').glob('*.cpp'):
        original=path.read_text()
        if not pattern.search(original):continue
        found+=1;updated=pattern.sub(body,original)
        if updated!=original:path.write_text(updated);changed+=1
    assert found==1,found
    print(f'Connected {changed} verified save diagnostic body to the native printer.')


if __name__=='__main__':repair(Path(__file__).resolve().parents[1])

