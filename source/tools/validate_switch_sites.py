Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
import pathlib,json
root=pathlib.Path(__file__).resolve().parents[1]
records=json.loads((root/'analysis/mono-switch-sites.json').read_text())
by_address={r['address']:r for r in records}
assert len(by_address)==len(records)
expected={0x880D1094:(28,6,0x1e74),0x88495324:(27,8,0x1898),
          0x880CB1E0:(27,6,0x1d30),0x880CD6C0:(27,9,0x1dac),
          0x880A9668:(26,7,0x12dc),0x88B8ABEC:(3,11,0x32d0),
          0x880B493C:(3,3,0x1610)}
for address,values in expected.items():
    record=by_address[address]
    assert (record['index'],record['count'],record['slot'])==values
print('7 independently inspected switch sites validated, including copied and repeatedly loaded indices.')

