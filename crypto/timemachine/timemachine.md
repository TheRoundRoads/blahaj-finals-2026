# Time Machine
## Overview
|Difficulty|Solves|Solved during CTF|
|-|-|-|
|Medium|9|Yes|

Concepts:
- Linear Congruential Generator (LCG)

Challenge distribution (casino.py):
```python
from secrets import randbelow
from secret import timeTravel 

p = 2130337643528270306387356032104289214620487502002904523608734120755633244823
a = randbelow(p)
b = randbelow(p)
x = randbelow(p)


print(f"{a=}")
print(f"{b=}")
def roulette():
    global x
    for i in range(30):
        canoe = randbelow(x)
        guess = int(input(f"Guess {i+1}\n>> "))
        if guess != canoe:
            print(f"Ah tough. The ball fell in canoe {canoe}/{x}. You're broke now.")
            return False
    return True

def blackjack():
    print("Dealer Cards: 10, ?")
    print("Your Cards: 7, 8")
    print("You have 15. Do you want to hit or stand?")
    choice = input(">> ")
    if choice == "hit":
        print("You drew a K. You have 25. You lose.")
    else:
        print("You stand with 15. Dealer reveals Ace. Dealer has 21. You lose.")

YEAR = 2026
MONEY = 0
while True:
    print(f"Money: {MONEY}\n1. Farm money\n2. Time travel\n3. ALL IN ON 30 ROULETTE\n4. BlackJack\n5. Buy Flag\n6. Wait One Year\n7. Exit")
    choice = int(input(">> "))
    if choice == 1:
        MONEY += 1
        print("You farmed 1 money. Total money:", MONEY)
    elif choice == 2:
        n = int(input("Tardis zip me this many years to the future:\n>> "))
        print("ALLONS-Y!")
        timeTravel(n)
        YEAR += n
        print("Welcome to the Year", YEAR)
    elif choice == 3:
        if MONEY < 1:
            print("Buddy, you're broke. Go back to the mines.")
            continue
        print(f'{x = }')
        if roulette():
            print("OMG NO WAY HOW")
            MONEY += 1000000000000
        else:
            MONEY = 0
    elif choice == 4:
        blackjack()
    elif choice == 5:
        if MONEY >= 1000000000000:
            print("bctf{REDACTED}")
            exit()
        else:
            print("You don't have enough money to buy the flag.")
    elif choice == 6:
        print("You waited one year. The casino's rng changes to prevent rng attacks on past states.")
        x = (a * x + b) % p
    else:
        print("You leave the time-casino. All your money is forfeit as time travel is not free.")
        exit()
```

## Experimentation
Functions:
1. Farm money to spin roulette
2. Add to year
3. Spin roulette (guess a number between `[0, x)` 30 times in a row)
4. Blackjack (useless)
5. Buy flag with money from roulette
6. Update value of `x` using LCG `x = (a * x + b)% p`

The goal is to win **roulette**.

The function `timeTravel` isn't provided in the source, but after playing around with remote, we see that it can be used to update the value of `x` using LCG:
```python
def timeTravel(n): 
    global x, a, b
    for _ in range(n):
        x = (a * x + b) % p
```
> The input value `n` can be negative as well.

With the assumption that `secrets.randbelow` is secure, the only way we can win is by setting `x = 1` and guessing `0` 30 times in a row.

## Working Backwards
### Calculate n from (a, b, x)
Our goal is to set `x = 1`.

Let's say we have values `a, b, x`. If we know how many iterations `n` it takes to update the value of `x` to 1 via LCG, we can call `timeTravel(n)` and then `roulette`.

Suppose we have $x_0 = x$ and $x_n = 1$, where $x_{i+1} = ax_i + b \bmod p$. We can obtain a closed form for $x_n$:
```math
x_1 = ax_0+b \\ 
x_2 = a(ax_0+b)+b=a^2x_0+ab+b \\
x_3 = a(a^2x_0+ab+b)=a^3x_0+a^2b+ab+b \\
... \\
x_n = a^nx_0 + a^{n-1}b+a^{n-2}b+...+ab+b \\
x_n = a^nx_0 + b(\frac{a^n-1}{a-1})
```

Next we can isolate and solve for $n$:
```math
x_n = a^nx_0 + \frac{b}{a-1}a^n-\frac{b}{a-1} \\ 
a^n(x_0+\frac{b}{a-1}) = x_n + \frac{b}{a-1} \\
a^n = \frac{x_n+b/(a-1)}{x_0+b/(a-1)} \bmod p\\ 
```
In the last step we can just compute the discrete log to obtain $n$.

### Obtaining a, b
Now we know that if we have `a, b, x`, we can set `x = 1`. So how do we obtain them?

When we call `roulette`, it tells us the value of `x`.

Since we are solving for 2 unknowns, we need to equations:
```math
x_1 = ax_0+b \bmod p \\ 
x_2 = ax_1+b \bmod p \\ 

a(x_1-x_0) = x_2 - x_1 \bmod p \\ 
a = (x_1-x_0)^{-1}(x_2-x_1) \bmod p \\ 

b = x_1 - ax_0 \bmod p
```

So we need to spin roulette and advance 3 times in order to get 3 $x$ values, then use those to calculate $a, b$.

## Solve script
1. Spin roulette and advance 3 times to get 3 $x$ values
2. Calculate $a, b$
3. Calculate $n$ required to make `x = 1`
4. Call `timeTravel(n)`
5. Call `roulette` and guess `0` 30 times.
6. Win

My `timeTravel` function for local testing:
```python
def timeTravel(n):
    global a, b, p, x
    x = (pow(a, n, p)*x + b*(pow(a, n, p)-1)*pow(a-1, -1, p)) % p
    return
```

Solve script:
```python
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
```

Flag: `bctf{now-to-visit-stephen-hawking-on-28-June-2009}`