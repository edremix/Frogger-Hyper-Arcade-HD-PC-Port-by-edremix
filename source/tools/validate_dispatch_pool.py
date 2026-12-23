Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
"""Check the relocated tables against the actual generated module layouts."""
import pathlib,re
root=pathlib.Path(__file__).resolve().parents[1]
source=(root/'src/runtime_compat.cpp').read_text()
begin=int(re.search(r'pool_begin=0x([0-9A-F]+)',source)[1],16)
end=int(re.search(r'pool_end=0x([0-9A-F]+)',source)[1],16)
used=0
count=0
images=[]
for path in (root/'generated').glob('*/FroggerRecomp_pch.h'):
    text=path.read_text()
    constants={k:int(v,16) for k,v in re.findall(r'#define REX_(IMAGE_BASE|IMAGE_SIZE|CODE_SIZE) 0x([0-9A-F]+)',text)}
    lo=constants['IMAGE_BASE']
    hi=lo+constants['IMAGE_SIZE']
    assert hi<=begin, f'Image overlaps table pool: {path.parent.name}'
    assert 'x + REX_IMAGE_BASE + REX_IMAGE_SIZE' not in text, f'Old inline lookup: {path}'
    assert 'ctx.last_indirect_target = u32(y)' in text, f'Missing relocated lookup diagnostics: {path}'
    used+=((constants['CODE_SIZE']+0x10000)*2+0xffff)&~0xffff
    images.append((lo,hi,path.parent.name))
    count+=1
for a,b in zip(sorted(images),sorted(images)[1:]):
    assert a[1]<=b[0], f'Overlapping original images: {a[2]}, {b[2]}'
assert count==14, f'Expected entrypoint plus 13 DLLs, found {count}'
assert begin+used<=end, 'Function tables exceed reserved pool'
print(f'{count} module layouts validated; tables end at 0x{begin+used:08X}, pool limit 0x{end:08X}.')

