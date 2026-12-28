"""Retry ReXGlue codegen, adding only branch targets verified in local images."""
import pathlib
import re
import subprocess
import sys
import tomllib

from hint_files import files as hint_files

ROOT = pathlib.Path(__file__).resolve().parents[1]
LOG = ROOT / "analysis" / "codegen.log"


def module_image(module: str) -> tuple[bytes, int]:
    path = next(p for p in (ROOT / "analysis").glob("*.xex.memory.bin")
                if p.name[:-len(".xex.memory.bin")].replace(".", "_") == module)
    xex_name = path.name[:-len(".memory.bin")]
    xex = next(p for p in (ROOT / "assets").rglob("*.xex") if p.name == xex_name)
    data = xex.read_bytes()
    read_u32 = lambda offset: int.from_bytes(data[offset:offset + 4], "big")
    image_base = read_u32(read_u32(0x10) + 0x110)
    return path.read_bytes(), image_base


def branch_target(word: int, source: int) -> int | None:
    opcode = word >> 26
    if opcode == 18:
        displacement = word & 0x03FFFFFC
        if displacement & 0x02000000:
            displacement -= 0x04000000
    elif opcode == 16:
        displacement = word & 0x0000FFFC
        if displacement & 0x00008000:
            displacement -= 0x00010000
    else:
        return None
    return (displacement if word & 2 else source + displacement) & 0xFFFFFFFF


def add_targets(module: str, records: list[tuple[int, int]]) -> int:
    image, image_base = module_image(module)
    hint_module = module.replace("-", "_")
    paths = hint_files(ROOT, hint_module)
    texts = {path: path.read_text() for path in paths}
    parsed = [(path, tomllib.loads(texts[path])) for path in paths]
    function_meta = {}
    for path, doc in parsed:
        for key, meta in doc.get("functions", {}).items():
            start = int(key, 16)
            function_meta[start] = {"end": meta.get("end"), "path": path}

    for target, source in records:
        offset = source - image_base
        if offset < 0 or offset + 4 > len(image):
            raise ValueError(f"branch source outside local image: {module} {source:08X}")
        word = int.from_bytes(image[offset:offset + 4], "big")
        if branch_target(word, source) != target:
            raise ValueError(f"branch byte check failed: {module} {source:08X} -> {target:08X}")

    additions = []
    shortened = {}
    added = 0
    for target, _source in records:
        if target in function_meta:
            continue
        owner_candidates = []
        if image_base <= target < image_base + len(image):
            for start, info in function_meta.items():
                end = info["end"]
                if end and start < target < end:
                    owner_candidates.append((end - start, start, end, info["path"]))
        if owner_candidates:
            _span, owner, end, path = min(owner_candidates)
            shortened.setdefault(owner, target)
            function_meta[owner]["end"] = target
            function_meta[target] = {"end": end, "path": path}
            additions.append((path, f"[functions.0x{target:08X}]\nparent = 0x{owner:08X}\nend = 0x{end:08X}\nshare_registers = true\n"))
        else:
            path = paths[0]
            function_meta[target] = {"end": None, "path": path}
            additions.append((path, f"[functions.0x{target:08X}]\nshare_registers = true\n"))
        added += 1

    for path, text in texts.items():
        if path in {p for p, _ in additions} or any(function_meta[s]["path"] == path for s in shortened):
            lines = text.splitlines()
            active = None
            for index, line in enumerate(lines):
                header = re.match(r"^\[functions\.0x([0-9A-Fa-f]{8})\]$", line)
                if header:
                    active = int(header.group(1), 16)
                    continue
                if line.startswith("["):
                    active = None
                if active in shortened and re.match(r"^end\s*=", line):
                    lines[index] = f"end = 0x{shortened[active]:08X}"
                    active = None
            text = "\n".join(lines).rstrip()
            text += "\n\n# Branch entries validated against local image instructions.\n"
            text += "".join(block for dest, block in additions if dest == path)
            path.write_text(text)
    return added


def run_codegen() -> int:
    for attempt in range(1, 31):
        result = subprocess.run(["cmake", "--build", "--preset", "win-amd64-release",
                                 "--target", "FroggerRecomp_codegen"],
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, errors="replace")
        LOG.write_text(result.stdout, errors="replace")
        if result.returncode == 0:
            print(f"Codegen passed after {attempt} run(s).")
            return 0
        failed = re.findall(r"Analysis failed for '([^']+)'", result.stdout)
        if not failed:
            print(result.stdout[-5000:])
            return result.returncode
        module = failed[-1]
        records = re.findall(r"^\s+(0x[0-9A-Fa-f]{8}) from (0x[0-9A-Fa-f]{8}):", result.stdout, re.M)
        if not records:
            print(f"No branch records for {module}.")
            return result.returncode
        pairs = sorted(set((int(t, 16), int(s, 16)) for t, s in records))
        added = add_targets(module, pairs)
        print(f"Run {attempt}: {module}, added {added} verified target(s).")
        if not added:
            print("Codegen still fails and no new verified target was available.")
            return result.returncode
    print("Codegen did not pass within 30 runs.")
    return 1


if __name__ == "__main__":
    if sys.argv[1:] == ["--run"]:
        raise SystemExit(run_codegen())
    raise SystemExit("Usage: python tools/seed_codegen_targets.py --run")
