Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
"""Verify the pinned Xbox dialog call site used by the offline sign-in hook."""
from pathlib import Path
import hashlib

root = Path(__file__).resolve().parents[1]
image = (root / 'analysis/default.xex.memory.bin').read_bytes()
handler = image[0x404F20:0x404FF8]
assert hashlib.sha256(handler).hexdigest() == '2f2903f46d9a9e7bce3d6ba657e3f658db1691cf981a886d80229538fae2e330', 'Sign-in-change handler changed'
assert image[0x404FC0:0x404FC4] == bytes.fromhex('48002729')
instruction = int.from_bytes(image[0x404FC0:0x404FC4], 'big')
assert 0x82404FC0 + (instruction & 0x03FFFFFC) == 0x824076E8
hook = (root / 'src/offline_signin.cpp').read_text()
assert 'ctx.lr == 0x82404FC4' in hook
assert '__imp__sub_824076E8(ctx, base)' in hook
assert hashlib.sha256(image[0x405B78:0x405C48]).hexdigest() == '905f82f84846e08d6704829666fc46d38b6378e0e1ca028ae6f2e3de81b4966f'
for site in [0x82405BD0,0x82405C40]:
    ins=int.from_bytes(image[site-0x82000000:site-0x82000000+4],'big')
    assert site+(ins & 0x03FFFFFC)==0x82407480
assert '__imp__sub_82407480(ctx, base)' in hook
print('Verified original sign-in handler, dialog call and unrelated-dialog fallback')

