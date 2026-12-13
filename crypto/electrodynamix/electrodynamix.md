# Electrodynamix
|Difficulty|Solves|Solved during CTF|
|-|-|-|
|Medium|2|No|

Concepts:
- Elliptic Curve
- ECDSA
- Simultaneous equations

chall.py:
```python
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
k = k ^ mask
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
```

This challenge uses conventional ECDSA signing with the secp256r1 curve.

We have 2 signatures $(r_0, s_0)$ and $(r_1, s_1)$ with the following relationship ([ECDSA wiki](https://en.wikipedia.org/wiki/Elliptic_Curve_Digital_Signature_Algorithm)):
```math
s_0 = k_0^{-1}(z+r_0d) \\
s_1 = k_1^{-1}(z+r_1d)
```

$k_1$ is almost the same as $k_0$, but it is flipped by one bit:
```python
mask = 1 << randint(0, 256)
k = k ^ mask
```

We can brute force $256 \times 2 = 512$ times to know which bit is flipped, by checking when
1. `R_0 + point_mul(G, 1<<shift) == R_1`
2. `R_1 + point_mul(G, 1<<shift) == R_0`

Found shift to be 168, so `R_1 + point_mul(G, 1<<168) == R_0`

In order words, `k_1 + (1<<168) = k_0`.

For simplicity we will write `c = 1<<168`.

Now we have 2 equations with 2 unknowns $k_1, d$:
```math
s_0 = (k_1+c)^{-1}(z+r_0d) \\
s_1 = k_1^{-1}(z+r_1d)
```

Clear the inverse:
```math
s_0(k_1+c) = z+r_0d \\
s_1k_1 = z+r_1d
```

Making $k_1$ the subject of equation 2:
```math
k_1 = s_1^{-1}(z+r_1d)
```

Then substitute in equation 1 to get a single equation in $d$:
```math
s_0(s_1^{-1}(z+r_1d) + c) = z+r_0d \\ 
s_0s_1^{-1}z+s_0s_1^{-1}r_1d + s_0c = z+r_0d
```

Move all $d$ terms to the left:
```math
(s_0s_1^{-1}r_1 - r_0)d = z - s_0s_1^{-1}z - s_0c \\ 
d = (z - s_0s_1^{-1}z - s_0c)(s_0s_1^{-1}r_1 - r_0)^{-1}
```

Solving for $d$ we get the flag: `bctf{v0lt4ge_f1ips_n0nc3s!}`

Solve script:
```python
from Crypto.Util.number import long_to_bytes
from sage.all import *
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

# define curve and get corresponding r points
E = EllipticCurve(GF(p256), [a256, b256])
G = (gx, gy)

r_0 = 95407374636126213770583032320097978374444080069990967986338570717992051186142
r_0_y = E.lift_x(r_0)[1]

r_1 = 40423737826421207110986728769919955103213659162515037954715036925237683874797
r_1_y = E.lift_x(r_1)[1]

R_0 = (r_0, r_0_y)
R_1 = (r_1, r_1_y)

# brute force shift value
for shift in range(257):
    other_point = point_mul(G, 1<<shift)

    if point_add(R_0, other_point)[0] == R_1[0]:
        print("r1 bigger")
        print("Shift found:", shift)
    if point_add(R_1, other_point)[0] == R_0[0]:
        print("r0 bigger")
        print("Shift found:", shift)

# Output:
# r0 bigger
# Shift found: 168

# solve equation based on shift
z = 88354088740583760421673255318210479047698926043050548293558967744683335577407

r_0 = 95407374636126213770583032320097978374444080069990967986338570717992051186142
s_0 = 9644946563114159373586371864702829093044321901575472289832615760624639658334

r_1 = 40423737826421207110986728769919955103213659162515037954715036925237683874797
s_1 = 16262955082882148229738404479775640068575654415183651796435222487023747945600

c = 1<<168

N = E.lift_x(gx).order()

numer = (z - s_0*pow(s_1, -1, N)*z - s_0*c) % N
denom = (s_0*pow(s_1, -1, N)*r_1 - r_0) % N

d = (numer*pow(denom, -1, N))%N

print(long_to_bytes(d))
```