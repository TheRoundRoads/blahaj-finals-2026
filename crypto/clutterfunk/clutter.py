import secrets
import numpy as np

N, Q, ETA = 48, 1 << 16, 8

def _error(err=secrets.randbits(ETA.bit_length())-ETA):
	# print(err)
	return err


def encrypt(key, plaintext):
	rows = []
	bits = []
	for byte in plaintext:
		for shift in range(7, -1, -1):
			bits.append(byte >> shift & 1)  # append each bit of byte
			rows.append([secrets.randbelow(Q) for _ in range(N)])  # N integers each in [0, Q)
	# print(len(rows), len(rows[0]))
	a_matrix = np.asarray(rows, dtype=np.int64).reshape((-1, N))
	# print("N=", N)
	# print(rows[0], len(rows[0]))
	# print(a_matrix.shape)
	# print("Keys:", len(key))
	products = a_matrix @ np.asarray(key, dtype=np.int64)
	# print(products.shape)
	# print(products)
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
	print("Bits:", bits)
	return bytes(
		sum(int(bits[i + j]) << (7 - j) for j in range(8))
		for i in range(0, len(bits), 8)
	)


key = [secrets.randbelow(Q) for _ in range(N)]
flag = b'bctf{??????????????????????????????}'
ct = encrypt(key, flag)
# print(decrypt(key, ct))
print(f'{key = }')
print(f'{ct = }')