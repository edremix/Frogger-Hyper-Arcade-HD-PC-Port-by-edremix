Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
"""Extract an STFS package to a local assets tree and write a local hash manifest."""
import sys, pathlib, hashlib, json
if len(sys.argv) not in (3, 4):
    raise SystemExit("Usage: python tools/extract_stfs.py <own-package> <assets-output> [manifest-output]")
source, target = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
manifest_path = pathlib.Path(sys.argv[3]) if len(sys.argv) == 4 else None
data = source.read_bytes()
assert data[:4] in (b'LIVE', b'PIRS', b'CON ')
be = lambda b: int.from_bytes(b, 'big')
le = lambda b: int.from_bytes(b, 'little')
base = (be(data[0x340:0x344]) + 4095) & ~4095
descriptor = data[0x379:0x39d]
assert descriptor[0] == 0x24
assert descriptor[2] & 1, 'Only single-hash-table read-only STFS supported'
def offset(block):
    physical = block
    level = 170
    for _ in range(3):
        physical += (block + level) // level
        if block < level: break
        level *= 170
    return base + physical * 4096
def next_block(block):
    if block < 170: h = 0
    else:
        h = (block // 170) * 171 + block // 28900 + 1
        if block >= 28900: h += 1
    pos = base + h * 4096 + (block % 170) * 24
    return be(data[pos+21:pos+24])
def read_chain(block, size):
    result = bytearray()
    seen = set()
    while len(result) < size:
        assert block != 0xffffff and block not in seen, 'Truncated/cyclic chain'
        seen.add(block)
        pos = offset(block)
        chunk = data[pos:pos+min(4096, size-len(result))]
        assert chunk, 'Out-of-range block'
        result.extend(chunk)
        block = next_block(block)
    return result
count = le(descriptor[3:5])
table = read_chain(le(descriptor[5:8]), count*4096)
entries, report = [], []
target.mkdir(parents=True, exist_ok=True)
for pos in range(0, len(table), 64):
    e = table[pos:pos+64]
    if not e[0]: continue
    name = e[:e[40]&63].decode('utf-8')
    assert name not in ('.', '..') and not any(c in name for c in '/\\:'), name
    parent = be(e[50:52])
    path = (entries[parent] if parent != 65535 else target) / name
    assert path.resolve().is_relative_to(target.resolve())
    entries.append(path)
    if e[40] & 128:
        path.mkdir(parents=True, exist_ok=True)
        continue
    size = be(e[52:56])
    content = read_chain(le(e[47:50]), size)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    report.append({'path': str(path.relative_to(target)).replace('\\', '/'), 'size': size, 'sha256': hashlib.sha256(content).hexdigest()})
document = {'magic': data[:4].decode(), 'header_size': base, 'files': report}
if manifest_path:
    manifest_path.write_text(json.dumps(document, indent=2), encoding='utf-8')
print(json.dumps(document, indent=2))

