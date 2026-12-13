from sage.all import *
from Crypto.Util.number import long_to_bytes
import numpy as np

# # parameters that can be changed
# # 1. Decrease range of values
# MIN_VAL = 0
# MAX_VAL = 1 << 16

# # 2. Increase the scaling of scale
# SCALE_SCALE = 1 

# def decenter(val, min_val=MIN_VAL, max_val=MAX_VAL):
#     if (max_val - min_val) % 2 == 0:
#         return val + (max_val - min_val)//2
#     return (val + (max_val - min_val))//2

# def get_scale(n, min_val=MIN_VAL, max_val=MAX_VAL):
#     R = max_val - min_val

#     if R % 2 == 0:
#         parity = 1
#         r = R // 2
#         shift = (max_val + min_val) // 2
#     else:
#         parity = 2
#         r = R
#         shift = max_val + min_val

#     scale = SCALE_SCALE * (isqrt(n * r**2 + 1) + 1)

#     return parity, r, shift, scale

# def solve(a, c, P, debug=False):
#     n = len(a)
#     parity, r, shift, SCALE = get_scale(n)  # increase weightage of error in LLL
#     print(f"{parity=}, {r=}, {shift=}, {SCALE=}")
#     mat = []

#     check_row = n+1

#     for i in range(n):
#         cur_row = [0] * (check_row+1)

#         # center coordinate (multiply based on parity)
#         cur_row[i] = parity

#         # scale check row
#         cur_row[check_row] = SCALE*a[i]
#         mat.append(cur_row)

#     # add row for `k`
#     cur_row = [0] * (n+2)
#     cur_row[n] = 0
#     cur_row[check_row] = SCALE*(-P)  # scale check row
#     mat.append(cur_row)

#     # add final vector with constants
#     mat.append([-shift]*n + [MAX_VAL] + [-c*SCALE])
    
#     # debugging
#     if debug:
#         print(f"{mat[0]=}")
#         print(f"{mat[1]=}")
#         print(f"{mat[n]=}")
#         print(f"{mat[check_row]=}")

#     M = matrix(ZZ, mat)

#     print("Running LLL...")
#     candidates = M.LLL()

#     # for i, candidate in enumerate(candidates):
        
#     return candidates

def solve(a, c, P):
    import fieldmath
    f = fieldmath.PrimeField(P)
    N = 48
    mat = fieldmath.Matrix(N, N+1, f)

    for i in range(N):
        for j in range(N):
            mat[i, j] = a[i][j]
        mat[i, N] = c[i] 

    mat.reduced_row_echelon_form()
    print(mat)
    input("continue?")


N, Q, ETA = 48, 1 << 16, 8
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

def main():
    from out import ct
    P = Q
    c = 3397537861120654348115504693043115424595975257665434495266852673275323935114037001181334117709699898926904433261977513293965022498729427553138419011400063

    c = []
    a = []

    for error in range(-8, 8):
    # for error in range(1):
        bits = []
        known_bytes = b"bctf{"
        for byte in known_bytes:
            for shift in range(7, -1, -1):
                bits.append(byte >> shift & 1)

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

        # print(f"{a[0]=}")
        # print(f"{c=}")

        # c = [[val] for val in c]

        # inverted = gauss_jordan_elimination(a, c)

        # for i in range(N):
        #     for j in range(N):
        #         inverted[i][j] = int(inverted[i][j] + 0.5)

        # print(inverted)

        # try:
        #     solve(a, c, P)
        # except Exception as e:
        #     print(e)

        # M = []
        # for i, row in enumerate(a):
        #     M.append(row + [c[i]])

        # print(M[0])
        # print(len(M[0]))
        # print(len(M[1]))
        # # print(len(M))

        # mat = matrix(GF(P), M)
        # print(mat.echelon_form())

        A = matrix( GF(P), a )
        Y = matrix( GF(P), [[c[i]] for i in range(len(c))] )

        M = A.augment(Y)

        m1 = M.echelon_form()
        found = True
        for i in range(N):
            if m1[i, i] != 1:
                found = False
                break

        print("Error:", error)
        print(m1)
        for _ in range(5):
            print(30*"=")

        if found:
            print("FOund:", error)

if __name__ == "__main__":
    main()