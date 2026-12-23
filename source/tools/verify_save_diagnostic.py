Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
"""Guard the native replacement of the read-only save-buffer debug printer."""
from pathlib import Path
import hashlib

root=Path(__file__).resolve().parents[1]
data=(root/'analysis/Assembly-CSharp.dll.xex.memory.bin').read_bytes()
expected='c77fd4de5b9d5545e2afb2d15a291524fad78a4ed1d64bdd5b38f0d114db9db3'
assert hashlib.sha256(data[0x410B0:0x411D0]).hexdigest()==expected, 'CheckBuffer original method changed'
print('CheckBuffer diagnostic-only method: original bytes verified')

