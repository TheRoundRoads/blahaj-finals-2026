import zlib
contents = bytearray(open("iridescence.png", "rb").read())

# look for LOVE
love_pos = []

idx = 0
TARGET = b"LOVE"

cur_pair = [None, None]
while idx < len(contents) - len(TARGET) + 1:
    if contents[idx:idx+len(TARGET)] != TARGET:
        idx += 1
        continue

    # case 1: first LOVE
    if cur_pair[0] == None:
        cur_pair[0] = idx
    else:  # case 2: second LOVE (checksum)
        cur_pair[1] = idx
        love_pos.append(cur_pair)
        cur_pair = [None, None]

    idx += 4

# assert length check
for section_idx, checksum_idx in love_pos:
    section_length = int.from_bytes(contents[section_idx-4:section_idx], "big")
    assert section_idx + 4 + section_length == checksum_idx

section_names = [b"IDAT"] * len(love_pos)
section_names[0] = b"IHDR"
section_names[1] = b"PLTE"
section_names[-1] = b"IEND"

for i in range(len(love_pos)):
    section_idx, checksum_idx = love_pos[i]
    section_name = section_names[i]

    # replace section name
    contents[section_idx:section_idx+4] = section_name

    # compute checksum
    checksum = zlib.crc32(contents[section_idx:checksum_idx])
    # print("Checksum:", contents[section_idx:checksum_idx], hex(checksum))

    contents[checksum_idx:checksum_idx+4] = int.to_bytes(checksum, 4, "big")

open("out.png", "wb").write(contents)