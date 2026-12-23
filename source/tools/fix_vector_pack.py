Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
"""Keep VMX pack input immutable when source and destination alias.

ReXGlue 0.10.1 emits sequential half-word writes for FLOAT16_4. Those
writes can overwrite subsequent input lanes (and the sign of the same lane).
PPC vector instructions read all source operands before writing the result.
"""
import re


def repair(root):
    count = 0
    pattern = re.compile(r'(\t// vpkd3d128 v(\d+),v\2,5,\d+,\d+\n)(.*?)(?=\t// |\nloc_|\n})', re.S)
    for path in (root / 'generated').rglob('*.cpp'):
        original = path.read_text()
        def replace(match):
            nonlocal count
            body = match[3]
            if 'pack_source' in body:
                return match[0]
            operand = 'ctx.v' + match[2]
            # Only replace reads. Destination assignments retain the guest register.
            lines = []
            for line in body.splitlines(keepends=True):
                if '=' in line:
                    lhs, rhs = line.split('=', 1)
                    line = lhs + '=' + rhs.replace(operand + '.', 'pack_source.')
                lines.append(line)
            count += 1
            return match[1] + '\t{\n\tconst auto pack_source = ' + operand + ';\n' + ''.join(lines) + '\t}\n'
        updated = pattern.sub(replace, original)
        if updated != original:
            path.write_text(updated)
    print(f'Preserved immutable inputs for {count} aliased FLOAT16_4 vector packs.')


if __name__ == '__main__':
    from pathlib import Path
    repair(Path(__file__).resolve().parents[1])

