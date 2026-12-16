# Clutterfunk
## Overview
|Difficulty|Solves|Solved during CTF|
|-|-|-|
|Easy|3|No|

Concepts:
- Learning with Errors (LWE)
- Gaussian Elimination

Challenge distribution (clutter.py):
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
Encryption:
1. Generate a random key $k$ of size `N=48` with numbers of range `[0, 65536)`
2. Convert the 36-character plaintext message $m$ into a list of bits
3. Generate a random `48x48` matrix $A$ of weights with values in range `[0, 65536)`
4. Compute the product of matrix $A$ and key $k$: $P = Ak$
5. 

## Vulnerability


## Solution

Flag is 28 characters long --> 228 bits

Convert input to list of bits

Store a 228x48 matrix, 228 rows of 48 random integers each.

Compute product which is the `a_matrix` times the `key`, creating a list of 228 integers.

Returns a list of:
- row
- product + error + bit * (Q//2)

When I ran the `_error` function, I found that the error is always the same.

Since error is constant, we should be able to solve in polynomial time.

The range of values of `_error` is from -8 to 7 inclusive.

This means we only have 16 values of error to brute force.

After subtracting the error, we are given an LLL problem.

You have the first 5 characters and the last character: `bctf{` and `}`. This gives us 48 known `bit * Q//2` values.

Flag: `bctf{wow-such-LWEclutter-vERy-FUNky}`