Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
"""Reject a named direct call that disagrees with its original guest operand."""
import pathlib,re
root=pathlib.Path(__file__).resolve().parents[1]
errors=[]
pattern=re.compile(r'\t// (b|bl) 0x([0-9a-f]+)\n(?:\tctx\.lr = 0x[0-9A-F]+;\n)?\tsub_([0-9A-F]+)\(ctx, base\);')
count=0
for file in (root/'generated').rglob('*_recomp.*.cpp'):
    for match in pattern.finditer(file.read_text()):
        count+=1
        if int(match[2],16)!=int(match[3],16):
            errors.append((str(file.relative_to(root)),match[0]))
for error in errors[:20]:print(*error,sep='\n')
print(count,'named direct targets checked;',len(errors),'mismatches')
raise SystemExit(bool(errors))

