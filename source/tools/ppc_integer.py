Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
"""Emit overflow-reporting PPC division from the original XO-form word.

Matches the SDK's deterministic zero result for undefined division cases,
while implementing the missing OE effects on XER and optional CR0 record.
"""
def division(data,base,address,mnemonic):
    offset=address-base
    if offset<0 or offset+4>len(data):return None
    word=int.from_bytes(data[offset:offset+4],'big')
    if word>>26!=31 or not word&0x400:return None
    operations={459:('divwu','u32',False),491:('divw','s32',True),
                457:('divdu','u64',False),489:('divd','s64',True)}
    operation=operations.get((word>>1)&511)
    if not operation:return None
    name,field,signed=operation
    if mnemonic!=name+'o'+('.' if word&1 else ''):return None
    target,a,b=((word>>shift)&31 for shift in (21,16,11))
    minimum='INT32_MIN' if field.endswith('32') else 'INT64_MIN'
    overflow='divisor == 0'+(f' || (dividend == {minimum} && divisor == -1)' if signed else '')
    cast='uint32_t' if field.endswith('32') else 'uint64_t'
    record=f'\n\tctx.cr0.compare<int32_t>(ctx.r{target}.s32, 0, ctx.xer);' if word&1 else ''
    return (f'{{ const auto dividend = ctx.r{a}.{field}; const auto divisor = ctx.r{b}.{field};\n'
            f'\tconst bool overflow = {overflow};\n'
            '\tctx.xer.ov = overflow; ctx.xer.so |= overflow;\n'
            f'\tctx.r{target}.u64 = overflow ? 0 : {cast}(dividend / divisor);'+record+'\n\t}')

