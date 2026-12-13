def process_function(func_name):
    print("Processing:", func_name)
    start_ea = idaapi.get_name_ea(0, func_name)
    f = ida_funcs.get_func(start_ea)

    instructions = []

    count = 0
    for ea in Heads(f.start_ea, f.start_ea+0x1000):
        insn = idaapi.insn_t()
        length = idaapi.decode_insn(insn, ea)


        if count > 0:
            instructions.append((insn, length, ea))

        if insn.itype == ida_allins.NN_xor:
            count += 1
        if insn.itype == ida_allins.NN_retn:
            break

    # scan for "not"
    instructions = instructions[::-1]

    result = 0x0
    for insn, length, ea in instructions:
        if insn.itype == ida_allins.NN_not:
            print(ea)
            result = (0xff - result) & 0xff
            print(result)
        elif insn.itype == ida_allins.NN_xor:
            result ^= ida_bytes.get_byte(ea+length-1)
            print("xoring with:", ida_bytes.get_byte(ea+length-1))
    print(result)
    return result

    # f = ida_funcs.get_func(start_ea)


    # xor_bytes = []

    # count = 0
    # result = 0
    # for ea in Heads(f.start_ea, f.start_ea+0x1000):
    #     insn = idaapi.insn_t()
    #     length = idaapi.decode_insn(insn, ea)
    #     if insn.itype == ida_allins.NN_xor:
    #         # xor byte
    #         count += 1
    #         if count > 1:
    #             result ^= ida_bytes.get_byte(ea+length-1)

    #     elif insn.itype == ida_allins.NN_not:
    #         result = (0x100 - result) & 0xff

    #     elif insn.itype == ida_allins.NN_retn:
    #         return result

    # return result


res = []
for i in range(43130):
    xor_byte = process_function(f"chud{i}")
    if xor_byte == -1:
        print("Error on:", i)

    res.append(xor_byte)


open("out.jpg", "wb").write(bytes(res))
print("done!")
