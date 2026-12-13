from random import randint

# Standard parameters for secp256r1
p256 = 0xFFFFFFFF00000001000000000000000000000000FFFFFFFFFFFFFFFFFFFFFFFF
a256 = p256 - 3
b256 = 0x5AC635D8AA3A93E7B3EBBD55769886BC651D06B0CC53B0F63BCE3C3E27D2604B
gx = 0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296
gy = 0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5
qq = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551

def point_add(P, Q):
    if P is None:
        return Q
    if Q is None:
        return P

    px, py = P
    qx, qy = Q
    if px == qx and (py + qy) % p256 == 0:
        return None

    if P == Q:
        if py % p256 == 0:
            return None
        slope = (3 * px**2 + a256) * pow(2 * py, -1, p256) % p256
    else:
        slope = (qy - py) * pow((qx - px) % p256, -1, p256) % p256

    rx = (slope**2 - px - qx) % p256
    ry = (slope * (px - rx) - py) % p256
    return rx, ry

def point_mul(P, d):
    dbits = bin(d)[2:][::-1]
    result = None
    addend = P
    for bit in dbits:
        if bit == "1":
            result = addend if result is None else point_add(result, addend)
        addend = point_add(addend, addend)
    return result

G = (gx, gy)

# Our parameters
z = 88354088740583760421673255318210479047698926043050548293558967744683335577407
print("Message to sign: ", z)

FLAG = "bctf{REDACTED}"
d = int.from_bytes(FLAG.encode(), "big")
Q = point_mul(G, d)
print(f"Public key (Q): [{Q[0]}, {Q[1]}]")
k = randint(1, qq)

# Sign the message
R = point_mul(G, k)
r = R[0]
s = (z + r * d) * pow(k, -1, qq) % qq

print("--Signature--")
print(f"r: {r}, s: {s}")

# Sign the message..?
mask = 1 << randint(0, 256)
k = k ^ mask  # flip a random bit
R = point_mul(G, k)
r = R[0]
s = (z + r * d) * pow(k, -1, qq) % qq

print("--Faulty Signature--")
print(f"r: {r}, s: {s}")

"""
Message to sign:  88354088740583760421673255318210479047698926043050548293558967744683335577407
Public key (Q): [16503816069208343773198671237863785321284784960179484325431090292534662057718, 114067729548310334050110212602342401724422170172709904295523104277006555942674]
--Signature--
r: 95407374636126213770583032320097978374444080069990967986338570717992051186142, s: 9644946563114159373586371864702829093044321901575472289832615760624639658334
--Faulty Signature--
r: 40423737826421207110986728769919955103213659162515037954715036925237683874797, s: 16262955082882148229738404479775640068575654415183651796435222487023747945600
"""