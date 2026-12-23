Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
"""Import only actual original table targets recorded by the diagnostic build."""
import pathlib,re,json,sys,tomllib
root=pathlib.Path(__file__).resolve().parents[1]
records=json.loads((root/'analysis/mono-switch-sites.json').read_text())
for log in sys.argv[1:]:
    for module,slot,labels in re.findall(r'SWITCH_TABLE (\w+) slot=([0-9A-F]+) labels=([0-9A-F,]+)',(root/log).read_text(errors='replace')):
        addresses=[int(v,16) for v in labels.split(',')]
        hint=root/'hints'/(module+'.toml')
        text=hint.read_text()
        existing={s['address'] for s in tomllib.loads(text).get('switch_tables',[])}
        for record in records:
            if record['module']!=module or record['slot']!=int(slot,16):continue
            assert len(addresses)==record['count'] and all(a%4==0 for a in addresses)
            # Keep targets local to the original module; never register arbitrary heap pointers.
            header=(root/'generated'/module/'FroggerRecomp_pch.h').read_text()
            codebase=int(re.search(r'REX_CODE_BASE 0x([0-9A-F]+)',header)[1],16)
            codesize=int(re.search(r'REX_CODE_SIZE 0x([0-9A-F]+)',header)[1],16)
            assert all(codebase<=a<codebase+codesize for a in addresses)
            if record['address'] in existing:continue
            text+=f'\n# Original bounded GOT table captured in {pathlib.Path(log).name}.\n[[switch_tables]]\naddress = 0x{record["address"]:08X}\nregister = {record["index"]}\nlabels = ['+', '.join(f'0x{a:08X}' for a in addresses)+']\n'
            existing.add(record['address'])
            print(module,f'{record["address"]:08X}',len(addresses),'original targets imported')
        if text!=hint.read_text():hint.write_text(text)

