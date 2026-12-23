Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
"""Recover bounded Mono AOT switches from the original compressed patch metadata.

Format: mono/mono mono-2-10/mono/mini/aot-runtime.c,
decode_value(), mono_aot_get_offset(), MONO_PATCH_INFO_SWITCH.
Validate every table before modifying any hint file.
"""
import bisect
import json
import pathlib
import re
import tomllib

root = pathlib.Path(__file__).resolve().parents[1]


def value(data, p):
    b = data[p]
    if b < 0x80:
        return b, p + 1
    if b < 0xc0:
        return ((b & 0x3f) << 8) | data[p + 1], p + 2
    if b != 0xff:
        return ((b & 0x1f) << 24) | int.from_bytes(data[p + 1:p + 4], 'big'), p + 4
    return int.from_bytes(data[p + 1:p + 5], 'big', signed=True), p + 5


def offset(data, p, index):
    count, group_size, groups, width = [int.from_bytes(data[p+j:p+j+4], 'big') for j in range(0, 16, 4)]
    assert 0 <= index < count and 0 < group_size <= 1024 and width in (2, 4)
    group = index // group_size
    q = p + 16 + groups * width + int.from_bytes(data[p+16+group*width:p+16+(group+1)*width], 'big')
    result, q = value(data, q)
    for _ in range(group * group_size + 1, index + 1):
        delta, q = value(data, q)
        result += delta
    return result


def main():
    exports_by_module = json.loads((root/'analysis/mono-exports.json').read_text())
    sites = json.loads((root/'analysis/mono-switch-sites.json').read_text())
    pending = {}
    verified = []
    for module in sorted({s['module'] for s in sites}):
        exports = {k: int(v, 16) for k, v in exports_by_module[module].items()}
        header = (root/'generated'/module/'FroggerRecomp_pch.h').read_text()
        defines = {k: int(v, 16) for k, v in re.findall(r'#define REX_(IMAGE_BASE|CODE_BASE|CODE_SIZE) 0x([0-9A-F]+)', header)}
        base = defines['IMAGE_BASE']
        images = [p for p in (root/'analysis').glob('*.xex.memory.bin') if re.sub('[^A-Za-z0-9_]', '_', p.name[:-len('.xex.memory.bin')]) == module]
        assert len(images) == 1
        data = images[0].read_bytes()
        code_table = exports['code_offsets'] - base
        following = min(a for a in exports.values() if a > exports['code_offsets'])
        method_offsets = sorted({int.from_bytes(data[o:o+4], 'big') for o in range(code_table, following-base, 4)} - {0xffffffff})
        method_offsets = [o for o in method_offsets if o < exports['methods_end'] - exports['methods']]
        hint = root/'hints'/(module+'.toml')
        text = hint.read_text()
        existing = {s['address']: s for s in tomllib.loads(text).get('switch_tables', [])}
        added = 0
        for site in [s for s in sites if s['module'] == module]:
            pc = site['address']
            patch = exports['blob'] - base + offset(data, exports['got_info_offsets']-base, site['slot']//4)
            kind, q = value(data, patch)
            count, q = value(data, q)
            assert kind == 8 and count == site['count'], (module, hex(pc), kind, count)
            position = bisect.bisect_right(method_offsets, pc - exports['methods']) - 1
            assert position >= 0
            owner = exports['methods'] + method_offsets[position]
            end = exports['methods'] + method_offsets[position+1] if position+1 < len(method_offsets) else exports['methods_end']
            labels = []
            for _ in range(count):
                relative, q = value(data, q)
                labels.append((owner + relative) & 0xffffffff)
            assert all(a % 4 == 0 and owner <= a < end for a in labels), (module, hex(pc), hex(owner), hex(end), [hex(a) for a in labels])
            if pc in existing:
                assert existing[pc]['labels'] == labels and existing[pc]['register'] == site['index'], (module, hex(pc), 'existing capture differs')
            else:
                text += f'\n# Original Mono AOT patch metadata, GOT byte offset 0x{site["slot"]:X}.\n[[switch_tables]]\naddress = 0x{pc:08X}\nregister = {site["index"]}\nlabels = [' + ', '.join(f'0x{a:08X}' for a in labels) + ']\n'
                added += 1
            verified.append(dict(site, owner=owner, labels=labels))
        pending[hint] = text
        print(module, 'verified', sum(s['module'] == module for s in sites), 'new', added)
    for hint, text in pending.items():
        if hint.read_text() != text:
            hint.write_text(text)
    (root/'analysis/mono-switch-targets.json').write_text(json.dumps(verified, indent=2))
    print(len(verified), 'tables validated against original metadata and existing runtime captures')


if __name__ == '__main__':
    main()

