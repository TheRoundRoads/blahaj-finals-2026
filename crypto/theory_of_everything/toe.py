from secrets import randbelow
from random import choices
from string import ascii_letters

# https://eprint.iacr.org/2015/017.pdf

class ExpEl:
    def __init__(self, p, g):
        self.p = p
        self.g = g

    def C(self, r):
        return pow(self.g, r, self.p)
    
    def Enc(self, pk, x, r):
        return pow(pk, r, self.p) * pow(self.g, x, self.p) % self.p

class IPFE:
    def __init__(self, Cipher, ell, B):
        self.cipher = Cipher
        self.ell = ell
        self.B = B
        self.sk = [randbelow(B) for _ in range(ell)]
        self.pk = [pow(Cipher.g, self.sk[i], Cipher.p) for i in range(ell)]
        self.pub = [Cipher.g, Cipher.p, self.pk]
    
    def pub(self):
        return str(self.pub)

    def KeyDer(self, y):
        if not y:
            y = [randbelow(self.B) for _ in range(self.ell)]
        skder = sum(y[i] * self.sk[i] for i in range(self.ell))
        return (y, skder)

    def Encrypt(self, x):
        r = randbelow(self.B)
        ct0 = self.cipher.C(r)
        return (ct0, [self.cipher.Enc(pk, xi, r) for pk, xi in zip(self.pk, x)])


g, N, k, ell = 2, 3, 4, 96
p = 37869814756562817071457257441563321931819   # Clubstep prime!
K = "".join(choices(ascii_letters, k=ell))
Cipher = IPFE(ExpEl(p**k, g), ell, p**k)

for _ in range(N):
    print("1. Get PublicKey\n2. Encrypt K")
    choice = int(input(">> "))
    if choice == 1:
        print(Cipher.pub())
    elif choice == 2:
        y, sky = Cipher.KeyDer(None)
        ct = Cipher.Encrypt([ord(i) for i in K])
        print(f'{y = }\n{sky = }\n{ct = }')
    else:
        exit()

print("Enter K:")
userK = str(input(">> "))
if userK == K:
    print('bctf{REDACTED}')
else:
    print(f'Alas, {K = }')