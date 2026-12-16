import itertools
from sage.all import *
from Crypto.Util.number import long_to_bytes
import numpy as np


N, Q, ETA = 48, 1 << 16, 8
def decrypt(key, ciphertext):
	if len(ciphertext) % 8:
		raise ValueError("ciphertext length must be a multiple of 8")
	a_matrix = np.asarray([a for a, _ in ciphertext], dtype=np.int64).reshape((-1, N))
	b_values = np.asarray([b for _, b in ciphertext], dtype=np.int64)
	residuals = (b_values - a_matrix @ np.asarray(key, dtype=np.int64)) % Q
	bits = (residuals > Q // 4) & (residuals < 3 * Q // 4)
	# print("Bits:", bits)
	return bytes(
		sum(int(bits[i + j]) << (7 - j) for j in range(8))
		for i in range(0, len(bits), 8)
	)

def main():
    from out import ct
    P = Q
    # c = 3397537861120654348115504693043115424595975257665434495266852673275323935114037001181334117709699898926904433261977513293965022498729427553138419011400063

    for error in range(-8, 8):
    # for error in range(1):
        c = []
        a = []
        bits = []
        known_bytes = b"bctf{"
        for byte in known_bytes:
            for shift in range(7, -1, -1):
                bits.append(byte >> shift & 1)

        # print(len(bits))
        for i in range(40):
            weights, val = ct[i]
            a.append(weights)
            c.append((val - error - bits[i] * (Q//2)) % Q)
            # a = [pow(x, i, P) for i in range(msg_len)]

        bits = []
        known_bytes = b"}"
        for byte in known_bytes:
            for shift in range(7, -1, -1):
                bits.append(byte >> shift & 1)

        for i in range(len(ct)-8, len(ct)):
            weights, val = ct[i]
            a.append(weights)
            c.append((val - error - bits[i-len(ct)+8] * (Q//2)) % Q)

        # print(a)
        R = Zmod(P)
        A = matrix(R, a )
        b = vector(R, c )


        try:
            x = A.solve_right(b)

            candidate = [val for val in x]

            pt = decrypt(candidate, ct)
            print(pt.decode())
        except Exception as e:
            # pass
            print("Error:", e)
            print("Failed on error:", error)


if __name__ == "__main__":
    main()