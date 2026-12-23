Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
"""Decode CR-only PowerPC conditional branches (BO ignores CTR).

LK updates LR to PC+4 regardless of the branch condition. See IBM PowerPC
Architecture, Book I, Branch Processor / Branch Conditional instruction.
"""
def conditional_branch(data,base,address):
    offset=address-base
    if offset<0 or offset+4>len(data):return None
    word=int.from_bytes(data[offset:offset+4],'big')
    if word>>26!=16:return None
    bo=(word>>21)&31
    bi=(word>>16)&31
    if bo&0x14!=4:return None  # CR tested, CTR not decremented/tested
    displacement=word&0xfffc
    if displacement&0x8000:displacement-=0x10000
    target=(displacement if word&2 else address+displacement)&0xffffffff
    field=('lt','gt','eq','so')[bi%4]
    condition=('' if bo&8 else '!')+f'ctx.cr{bi//4}.{field}'
    return target,condition,bool(word&1)

def direct_branch(data,base,address):
    offset=address-base
    if offset<0 or offset+4>len(data):return None
    word=int.from_bytes(data[offset:offset+4],'big')
    if word>>26!=18:return None
    displacement=word&0x3fffffc
    if displacement&0x2000000:displacement-=0x4000000
    return ((displacement if word&2 else address+displacement)&0xffffffff,bool(word&1))

