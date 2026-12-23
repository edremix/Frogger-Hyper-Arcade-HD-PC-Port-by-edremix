Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
"""Restore omitted Mono PLT bodies only when all six original opcodes match.

These are GOT-based tail dispatches, not no-op methods. No managed target is
hardcoded: Mono's original relocated GOT still selects the called function.
"""
from pathlib import Path
import json
import re
import struct


def plt_offset(data, offset):
    if offset < 0 or offset + 24 > len(data):
        return None
    words = struct.unpack_from('>6I', data, offset)
    if (words[0] == 0x3D600000 and words[1] & 0xFFFF0000 == 0x616B0000
            and words[2:] == (0x7D6BF214, 0x816B0000, 0x7D6903A6, 0x4E800420)):
        return words[1] & 0xFFFF
    return None


def repair(root):
    images = {}
    for path in (root / 'analysis').glob('*.xex.memory.bin'):
        name = path.name.removesuffix('.xex.memory.bin')
        module = re.sub('[^A-Za-z0-9_]', '_', name)
        header = root / 'generated' / module / 'FroggerRecomp_pch.h'
        if header.exists():
            image_base = int(re.search(r'REX_IMAGE_BASE 0x([0-9A-F]+)', header.read_text())[1], 16)
            images[module] = (image_base, path.read_bytes())
    pattern = re.compile(r'DEFINE_REX_FUNC\(sub_([0-9A-F]+)\) \{\s*REX_FUNC_PROLOGUE\(\);\s*\}')
    fixed = []
    for path in (root / 'generated').rglob('*.cpp'):
        if path.parent.name not in images:
            continue
        image_base, data = images[path.parent.name]
        original = path.read_text()
        def replace(match):
            address = int(match[1], 16)
            offset = plt_offset(data, address - image_base)
            if offset is None:
                return match[0]
            fixed.append({'module': path.parent.name, 'address': match[1], 'got_offset': offset})
            return f'''DEFINE_REX_FUNC(sub_{match[1]}) {{
\tREX_FUNC_PROLOGUE();
\t// Verified original Mono PLT: lis/ori/add/lwz/mtctr/bctr.
\tctx.r11.u64 = uint64_t({offset}) + ctx.r30.u64;
\tctx.r11.u64 = REX_LOAD_U32(ctx.r11.u32);
\tctx.ctr.u64 = ctx.r11.u64;
\tREX_CALL_INDIRECT_FUNC(ctx.ctr.u32);
\treturn;
}}'''
        updated = pattern.sub(replace, original)
        if updated != original:
            path.write_text(updated)
    if fixed:
        report = root / 'analysis' / 'repaired-empty-plt.json'
        previous = json.loads(report.read_text()) if report.exists() else []
        entries = {(item['module'], item['address']): item for item in previous + fixed}
        report.write_text(json.dumps(list(entries.values()), indent=2))
    print(f'Restored {len(fixed)} empty Mono PLT bodies from six matching original opcodes.')


if __name__ == '__main__':
    repair(Path(__file__).resolve().parents[1])

