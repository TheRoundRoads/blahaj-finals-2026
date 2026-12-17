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