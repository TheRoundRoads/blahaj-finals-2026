from pwn import *
from sage.all import *

sla = lambda a, b: io.sendlineafter(a, b)
sa = lambda a, b: io.sendafter(a, b)
sl = lambda a: io.sendline(a)
s = lambda a: io.send(a)
rl = lambda: io.recvline()
ru = lambda a: io.recvuntil(a)
rn = lambda a: io.recvn(a)
uu32 = lambda data: u32(data.ljust(4, b'\x00'))
uu64 = lambda data: u64(data.ljust(8, b'\x00'))

token = b">>"

p = 2130337643528270306387356032104289214620487502002904523608734120755633244823

def earn_money():
    sla(token, b"1")

def roulette(inputs):
    earn_money()
    sla(token, b"3")
    ru(b"x =")
    x = int(rl().decode())

    guesses = 0
    for val in inputs:
        sla(token, str(val).encode())
        guesses += 1
        if b"Ah" in rn(5):
            break

    return x, guesses

def time_travel(n):
    sla(token, b"2")
    sla(token, str(n).encode())

def advance():
    sla(token, b"6")

LOCAL = False

if LOCAL:
    io = process(["python3", "casino.py"])
else:
    io = remote("challs.ctf.blahaj.sg", 5019)

# obtain a and b
x = []

for i in range(3):
    cur_x, _ = roulette([0])
    advance()
    x.append(cur_x)

a = (pow(x[1] - x[0], -1, p) * (x[2] - x[1])) % p
b = (x[1] - a*x[0]) % p
print(f"{a=}")
print(f"{b=}")

# obtain n
x_n = 1
x_0, _ = roulette([0])

a_inv = pow(a-1, -1, p)
b_over = (b*a_inv) % p
numer = (x_n + b_over) % p
denom = (x_0 + b_over) % p

target = (numer * pow(denom, -1, p)) % p

base = Mod(a, p)
target = Mod(target, p)

n = target.log(base)

print(f"{n=}")

# time travel and get flag
time_travel(n)

roulette([0]*30)

sla(token, b"5")
io.interactive()
