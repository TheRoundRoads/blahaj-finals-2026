# DryOut
## Overview
|Difficulty|Solves|Solved during CTF|
|-|-|-|
|Medium|3|No|

Concepts:
- RSA
- Branch and prune

dist.py:
```python
from Crypto.Util.number import bytes_to_long, isPrime
import random

def getDryPrime(nbits):
    # too many 0s --> too many ponds --> WET
    # less 0s, less ponds, DRY :>
    num_ones = int(0.55 * nbits)
    num = ['1'] * num_ones + ['0'] * (nbits - num_ones)
    for _ in range(100000):
        random.shuffle(num)
        n = int(''.join(num), 2)
        if isPrime(n) and n.bit_length() == nbits:
            return n

flag = bytes_to_long(b'bctf{?????????????????????????????????????????}')
p, q, r = getDryPrime(1024), getDryPrime(1024), getDryPrime(1024)
n = p * q
e = 65537
c = pow(flag, e, n)
hints = (p & r, q & r)

print(f'{n = }')
print(f'{e = }')
print(f'{c = }')
print(f'{r = }')
print(f'{hints = }')
"""
n = 20416032946497328201557669391217181116055603471568591529967724566052092730019400609879947617340459673011111091950234198402942408444538924182580819266584964586043967026133548102972797669146334743414644569581980455364935665970327169733457347414825123783244522843221015696742981211253583046284432545480318707363841613411996007370838864215577046594260769022093249199192707117558016669804372434047764449145653381401987569400064682607585300864101466440335956077610998539236363484578883506589284168432356740278514182775544829758602151550892817884673098422953692323976118990409687849922989425945260779778340809329309628507507
e = 65537
c = 20094059296730035049755390279282768547664142828057995293545202121413084014284989321937541024239986544704392437002847321993044986850647115538384926484623598159375885735428010211720843701834690234453168628850059118359189009908802820012597019782124478308077083127100844763967567980405364113126538909586804722207134448896478505603281704367228369896056536306847226805341418927883800543846345214217909101560105834895276654990333371614937834833945733153084441068740908894204754211009748361672594018953401772822423157463723599956062330636670006736811727262144602694881470436199880184719791883067028351233708609934179683608251
r = 166465245641658399855586096376746380743386744233912499935546072788555059116158715936825722546035982140263857683202072877754176619362326197852874517487546717464802017468468121053593202863222262686374902679622936450398214655951398921522392996346376186048835554050188990025855086053578518432146788711263433833351
hints = (115168263148351341121259631946304552523372179207024150520144777435217555491448990604641901904031559991777693328461696863991735897637064038774930059255406837007223068957938943313579339334850336421132289053338890935910016777144608141724558195411295140927867546646796528934092791773434681510266532638525471369473, 162951289418505319289940356577560909205854321291592502425704979133572223629674207598276874588150197025828427359370503759645530862719956156630024220752132661011285530702894179020090808980030764641699918721505941750823844100671117702213959986364144823190818541430480508501089439600621994205521450271440062913411)
"""
```

## Solution
### Partial bit recovery
AND table:
|a|b|a & b|
|-|-|-|
|0|0|0|
|0|1|0|
|1|0|0|
|1|1|1|

We can use the 1-bits of `r` to get the bits in the same positions for `p` and `q`, because `x & 1 = x`.

Next we can look at how many more 1 bits we are missing.

I wrote a simple script to achieve this:
```python
n = 2041603294...
e = 65537
c = 2009405929...
r = 16646524564165...
hints = (1151682631..., 1629512894...)

num_ones = int(0.55 * 1024)

# convert r to binary
r_bits = bin(r)[2:]

p_bits = ["?"] * 1024
q_bits = ["?"] * 1024

hint_0 = bin(hints[0])[2:]
hint_1 = bin(hints[1])[2:]

assert len(r_bits) == len(hint_0) == len(hint_1) == 1024
for i in range(1024):
    if r_bits[i] == "1":
        p_bits[i] = hint_0[i]
        q_bits[i] = hint_1[i]

print("".join(p_bits))
print("".join(q_bits))

print("Unknown bits:", 1024 - r_bits.count("1"))
print("Remaining 1-bits in p:", num_ones - p_bits.count("1"))
print("Remaining 1-bits in q:", num_ones - q_bits.count("1"))
```

Result:
```sh
$ python solve.py
p-bits: 101?01?0????...
q-bits: 111?10?0????...
Unknown bits: 461
Remaining 1-bits in p: 253
Remaining 1-bits in q: 245
```

If we check how many possible combinations it is (for q), we get:
```python
>>> from math import comb
>>> comb(461, 245)
88948685101964365385289609413117130721643570327711715568658254572742757272725829866425159563843583614373465994983905888686864488835518800
```

We get an extremely large number, so we cannot brute force. We need another way to do it.

### Failed approach: Brute force higher bits
My idea is to use the number `n` to help us determine the higher unknown bits of `p` and `q`. 

Let's say we fix the highest unknown bit of `p` to 1 and then fill in the highest remaining positions of `p` and `q` with 0. If the resulting product is greater than `n`, we know that the highest unknown bit of `p` must be 0.

We can do the same for fixing the highest bit to 0 and filling the remaining positions with 1. Then check if the resulting product is less than `n`.

Sample script:
```python
def bits_to_int(arr):
    return int("".join(arr), 2)

def fill_highest_bits(arr, bit):
    idx = 0

    if bit == 0:
        target_count = 1024 - num_ones
    else:
        target_count = num_ones
    while arr.count(str(bit)) != target_count:
        if arr[idx] == "?":
            arr[idx] = str(bit)
        idx += 1

    while idx < len(arr):
        if arr[idx] == "?":
            arr[idx] = str(1-bit)
        idx += 1

    return arr


p_bits_copy = p_bits[:]
q_bits_copy = q_bits[:]

highest_index = p_bits_copy.index("?")
p_bits_copy[highest_index] = "1"

fill_highest_bits(p_bits_copy, 0)
fill_highest_bits(q_bits_copy, 0)

p_candidate = bits_to_int(p_bits_copy)
q_candidate = bits_to_int(q_bits_copy)

if p_candidate * q_candidate > n:
    print("Highest bit must be 0")
else:
    print("we failed")
```

Output: 
```sh
$ python solve.py
Highest bit must be 0
```

This approach seems promising, we just need to implement the script to do this for each "highest bit" in both p and q.

For each unknown position, we need to try 4 possibilities. If all 4 fail, then we need to think of a new approach:
|Possibility|Fill in highest bit of|Value|Remaining highest bit values|Condition|If condition is True, fill highest bit with|
|-|-|-|-|-|-|
|1|`p`|1|0|`product > n`|0|
|2|`q`|1|0|`product > n`|0|
|3|`p`|0|1|`product < n`|1|
|4|`q`|0|1|`product < n`|1|

I tried this approach, but it seems to only work for the highest bit. Using this approach for the remaining bits doesn't work, i.e. all 4 possibilities doesn't match any conditions.

This is because the high bits of `p*q` depends on carries of every lower bit which are still unknown, making the bounds too loose.

### Cheating
At this point I was a bit stuck so I asked Claude for a hint. It told me to consider checking lower bits instead using this check: `p * q == n (mod 2^k)` for each position `k`.

We can follow their advice and write the recursive function accordingly:
```python
def get_valid_primes(n, p_bits, q_bits, positions, pos_idx):
    if pos_idx == len(positions):
        p, q = bits_to_int(p_bits), bits_to_int(q_bits)
        if p*q == n:
            return p, q
        return None

    cur_pos = positions[pos_idx]
    for p_val, q_val in itertools.product((0, 1), (0, 1)):
        p_bits[cur_pos] = str(p_val)
        q_bits[cur_pos] = str(q_val)

        # check mod
        k = 1024 - cur_pos
        mod_val = 2**k
        prod = bits_to_int(p_bits[cur_pos:]) * bits_to_int(q_bits[cur_pos:])
        if prod % mod_val == n % mod_val:
            result = get_valid_primes(n, p_bits, q_bits, positions, pos_idx+1)
            if result:
                return result

    return None 
```

Basically we brute force each unknown position with 4 possibilities, then check the remainder of the product `mod 2^k` against `n`.

At the end of all positions, we need to check `p*q == n`, because the previous checks only satisfied `p*q == n (mod 2^1024)`.

### Solve script
solve.py:
```python
from Crypto.Util.number import long_to_bytes
import itertools
n = 20416032946497328201557669391217181116055603471568591529967724566052092730019400609879947617340459673011111091950234198402942408444538924182580819266584964586043967026133548102972797669146334743414644569581980455364935665970327169733457347414825123783244522843221015696742981211253583046284432545480318707363841613411996007370838864215577046594260769022093249199192707117558016669804372434047764449145653381401987569400064682607585300864101466440335956077610998539236363484578883506589284168432356740278514182775544829758602151550892817884673098422953692323976118990409687849922989425945260779778340809329309628507507
e = 65537
c = 20094059296730035049755390279282768547664142828057995293545202121413084014284989321937541024239986544704392437002847321993044986850647115538384926484623598159375885735428010211720843701834690234453168628850059118359189009908802820012597019782124478308077083127100844763967567980405364113126538909586804722207134448896478505603281704367228369896056536306847226805341418927883800543846345214217909101560105834895276654990333371614937834833945733153084441068740908894204754211009748361672594018953401772822423157463723599956062330636670006736811727262144602694881470436199880184719791883067028351233708609934179683608251
r = 166465245641658399855586096376746380743386744233912499935546072788555059116158715936825722546035982140263857683202072877754176619362326197852874517487546717464802017468468121053593202863222262686374902679622936450398214655951398921522392996346376186048835554050188990025855086053578518432146788711263433833351
hints = (115168263148351341121259631946304552523372179207024150520144777435217555491448990604641901904031559991777693328461696863991735897637064038774930059255406837007223068957938943313579339334850336421132289053338890935910016777144608141724558195411295140927867546646796528934092791773434681510266532638525471369473, 162951289418505319289940356577560909205854321291592502425704979133572223629674207598276874588150197025828427359370503759645530862719956156630024220752132661011285530702894179020090808980030764641699918721505941750823844100671117702213959986364144823190818541430480508501089439600621994205521450271440062913411)

num_ones = int(0.55 * 1024)

# convert r to binary
r_bits = bin(r)[2:]

p_bits = ["?"] * 1024
q_bits = ["?"] * 1024

hint_0 = bin(hints[0])[2:]
hint_1 = bin(hints[1])[2:]

assert len(r_bits) == len(hint_0) == len(hint_1) == 1024
for i in range(1024):
    if r_bits[i] == "1":
        p_bits[i] = hint_0[i]
        q_bits[i] = hint_1[i]

def bits_to_int(arr):
    return int("".join(arr), 2)

def get_valid_primes(n, p_bits, q_bits, positions, pos_idx):
    if pos_idx == len(positions):
        p, q = bits_to_int(p_bits), bits_to_int(q_bits)
        if p*q == n:
            return p, q
        return None

    cur_pos = positions[pos_idx]
    for p_val, q_val in itertools.product((0, 1), (0, 1)):
        p_bits[cur_pos] = str(p_val)
        q_bits[cur_pos] = str(q_val)

        # check mod
        k = 1024 - cur_pos
        mod_val = 2**k
        prod = bits_to_int(p_bits[cur_pos:]) * bits_to_int(q_bits[cur_pos:])
        if prod % mod_val == n % mod_val:
            result = get_valid_primes(n, p_bits, q_bits, positions, pos_idx+1)
            if result:
                return result

    return None 

# start from least significant bit
positions = [i for i in range(1024) if p_bits[i] == "?"][::-1]

p, q = get_valid_primes(n, p_bits, q_bits, positions, 0)

assert p*q == n
phi = (p-1)*(q-1)
d = pow(e, -1, phi)
print(long_to_bytes(pow(c, d, n)))
```

Running the script we get the flag: `bctf{i-l1k3-th3-yel10w-gr4v1ty-p0rtal-mechanic}`