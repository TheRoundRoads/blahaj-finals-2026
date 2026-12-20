# Clutterfunk
## Overview
|Difficulty|Solves|
|-|-|
|Easy|3|

Concepts:
- Learning with Errors (LWE)
- Gaussian Elimination

Files:
- clutter.py
- out.txt

clutter.py:
```python
import secrets
import numpy as np

N, Q, ETA = 48, 1 << 16, 8

def _error(err=secrets.randbits(ETA.bit_length())-ETA):
	return err


def encrypt(key, plaintext):
	rows = []
	bits = []
	for byte in plaintext:
		for shift in range(7, -1, -1):
			bits.append(byte >> shift & 1)
			rows.append([secrets.randbelow(Q) for _ in range(N)])

	a_matrix = np.asarray(rows, dtype=np.int64).reshape((-1, N))
	products = a_matrix @ np.asarray(key, dtype=np.int64)
	return tuple(
		(row, int((product + _error() + bit * (Q // 2)) % Q))
		for row, product, bit in zip(rows, products, bits)
	)


def decrypt(key, ciphertext):
	if len(ciphertext) % 8:
		raise ValueError("ciphertext length must be a multiple of 8")
	a_matrix = np.asarray([a for a, _ in ciphertext], dtype=np.int64).reshape((-1, N))
	b_values = np.asarray([b for _, b in ciphertext], dtype=np.int64)
	residuals = (b_values - a_matrix @ np.asarray(key, dtype=np.int64)) % Q
	bits = (residuals > Q // 4) & (residuals < 3 * Q // 4)
	return bytes(
		sum(int(bits[i + j]) << (7 - j) for j in range(8))
		for i in range(0, len(bits), 8)
	)


key = [secrets.randbelow(Q) for _ in range(N)]
flag = b'bctf{??????????????????????????????}'
ct = encrypt(key, flag)
print(f'{ct = }')
```

## Analysis
Reference: https://cryptohack.org/challenges/post-quantum/

Define parameters:
- LWE dimension $n = 48$
- Ciphertext modulus $q = 65536$
- Error bound $\eta = 8$

Initialization:
1. Generate a random key vector $k$ in $\mathbb{Z}_q^n$
2. Convert plaintext message $m$ to bits

Encryption of each bit $m_i$:
1. Generate a uniformly random vector $A_i$ in $\mathbb{Z}_q^n$
2. Sample the error term $e_i \in [-\eta, +\eta)$
3. Compute $b_i = (A_i \cdot k + \lfloor \frac{q}{2} \rfloor m_i + e_i) \bmod q$
4. Return all pairs of $(A_i, b_i)$ as the ciphertext

Decryption:
1. Compute $x_i = (b_i - A_i \cdot k) \bmod q$
2. For each $x_i$ convert to bit $1$ if $x_i \in (\lfloor \frac{q}{4} \rfloor, \lfloor \frac{3q}{4} \rfloor)$ and $0$ otherwise
3. Reconstruct message $m$ from bits

## Vulnerability
### Constant error
I wanted to find the range of error values $e$ the program could produce, so I ran the `_error` function multiple times. In the process, I found that it returns a constant value.

This is because the default value is set only **once** when the function is defined:
```python
def _error(err=secrets.randbits(ETA.bit_length())-ETA):
	return err
```

Example run:
```python
>>> N, Q, ETA = 48, 1 << 16, 8
... 
... def _error(err=secrets.randbits(ETA.bit_length())-ETA):
...     return err
   ... 
>>> _error()
-1
>>> _error()
-1
>>> _error()
-1
>>> _error()
-1
>>> _error()
-1
```

This means that $e_i = e$ for some constant $e$ for all values $i$.

Defining it as intended, the values range from $-8$ to $7$ inclusive:
```python
def _error():
	return secrets.randbits(ETA.bit_length())-ETA  # correct implementation
```

```python
>>> sorted(list(set([_error() for _ in range(100)])))
[-8, -7, -6, -5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6, 7]
```

### Known flag prefix + Suffix

During encryption, the program computes: $b_i = A_i \cdot k + \lfloor \frac{q}{2} \rfloor m_i + e \bmod q$

We know:
- $A, b$

and we can brute force $e$.

In addition, we also know 48 bits of $m$
- 40 bits from prefix `bctf{` + 8 bits from suffix `}`

For each bit, with the same error $e$ every time:
$$
b_i = \left(A_i \cdot k + \lfloor \tfrac{q}{2} \rfloor m_i + e\right) \bmod q
$$
For a guessed $e \in [-\eta, \eta)$ and a known bit $m_i$, define:
$$
c_i = \left(b_i - \lfloor \tfrac{q}{2} \rfloor m_i - e\right) \bmod q
$$
so that $A_i \cdot k \equiv c_i \pmod q$.

Let $A' \in \mathbb{Z}_q^{48 \times 48}$ be the rows $A_i$ for the 48 known bits,
and $c \in \mathbb{Z}_q^{48}$ the corresponding values $c_i$:
$$
A'k \equiv c \pmod q
$$
This has a unique solution $k$ if $A'$ is invertible modulo $q$.
## Solution
Brute force each error value from -8 to 7 inclusive:
1. Compute the matrix $A$ using first 40 bits and last 8 bits
2. Compute vector $b$ using first 40 bits and last 8 bits
3. Solve for $k$ using `solve_right`
4. Call `decrypt(k, ct)` and try to print the flag

solve.py:
```python
from sage.all import *
import numpy as np

N, Q, ETA = 48, 1 << 16, 8
def decrypt(key, ciphertext):
	if len(ciphertext) % 8:
		raise ValueError("ciphertext length must be a multiple of 8")
	a_matrix = np.asarray([a for a, _ in ciphertext], dtype=np.int64).reshape((-1, N))
	b_values = np.asarray([b for _, b in ciphertext], dtype=np.int64)
	residuals = (b_values - a_matrix @ np.asarray(key, dtype=np.int64)) % Q
	bits = (residuals > Q // 4) & (residuals < 3 * Q // 4)
	return bytes(
		sum(int(bits[i + j]) << (7 - j) for j in range(8))
		for i in range(0, len(bits), 8)
	)

def main():
    # i renamed out.txt to out.py
    from out import ct

    # brute force error values
    for error in range(-8, 8):
        c = []
        a = []
        bits = []
        known_bytes = b"bctf{"  # known prefix
        for byte in known_bytes:
            for shift in range(7, -1, -1):
                bits.append(byte >> shift & 1)

        for i in range(40):
            weights, val = ct[i]
            a.append(weights)
            c.append((val - error - bits[i] * (Q//2)) % Q)

        bits = []
        known_bytes = b"}"  # known suffix
        for byte in known_bytes:
            for shift in range(7, -1, -1):
                bits.append(byte >> shift & 1)

        for i in range(len(ct)-8, len(ct)):
            weights, val = ct[i]
            a.append(weights)
            c.append((val - error - bits[i-len(ct)+8] * (Q//2)) % Q)

        R = Zmod(Q)
        A = matrix(R, a)
        b = vector(R, c)

        try:
            x = A.solve_right(b)  # solve for key
            key = [val for val in x]

            pt = decrypt(key, ct)
            print(pt.decode())
        except Exception as e:
            # pass
            print(f"Error on {error=}:", e)


if __name__ == "__main__":
    main()
```

Flag: `bctf{wow-such-LWEclutter-vERy-FUNky}`