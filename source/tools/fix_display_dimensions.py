Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
"""Expose the byte-verified Xbox backbuffer constants to PC display profiles."""
from pathlib import Path
import re


def repair(root):
    data = (root / 'analysis/default.xex.memory.bin').read_bytes()
    expected = {0x823EE82C: bytes.fromhex('3b400500'), 0x823EE834: bytes.fromhex('3b6002d0')}
    for address, code in expected.items():
        assert data[address-0x82000000:address-0x82000000+4] == code, hex(address)
    count = 0
    for path in (root / 'generated/default').glob('*.cpp'):
        original = path.read_text()
        match = re.search(r'DEFINE_REX_FUNC\(sub_823EE7F0\) \{.*?(?=\nDEFINE_REX_FUNC|\Z)', original, re.S)
        if not match:
            continue
        body = match[0]
        for register, value, function in [(26, 1280, 'FroggerRenderWidth'), (27, 720, 'FroggerRenderHeight')]:
            old = f'\t// li r{register},{value}\n\tctx.r{register}.s64 = {value};'
            new = f'\t// li r{register},{value} (PC display profile)\n\textern int {function}();\n\tctx.r{register}.s64 = {function}();'
            if new not in body:
                assert body.count(old) == 1, (function, 'missing original constant')
                body = body.replace(old, new)
                count += 1
        updated = original[:match.start()] + body + original[match.end():]
        if updated != original:
            path.write_text(updated)
    print(f'Connected {count} verified backbuffer constants to PC display profiles.')


if __name__ == '__main__':
    repair(Path(__file__).resolve().parents[1])

