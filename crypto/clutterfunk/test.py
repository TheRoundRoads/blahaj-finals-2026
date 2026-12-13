from fractions import Fraction
import fieldmath


def main() -> None:
	# Set up the matrix
	f = fieldmath.PrimeField(11)
	# f.modulus = 7
	mat: fieldmath.Matrix[int] = fieldmath.Matrix(3, 4, f)
	mat[0, 0] = 3
	mat[0, 1] = 1
	mat[0, 2] = 4
	mat[0, 3] =  1
	mat[1, 0] =  5
	mat[1, 1] =  2
	mat[1, 2] =  6
	mat[1, 3] =  5
	mat[2, 0] =  0
	mat[2, 1] =  5
	mat[2, 2] =  2
	mat[2, 3] =  1
	
	# Gauss-Jordan elimination
	mat.reduced_row_echelon_form()
	
	# Print resulting matrix
	for i in range(mat.row_count()):
		print(" ".join(str(mat[i, j]) for j in range(mat.column_count())))

main()