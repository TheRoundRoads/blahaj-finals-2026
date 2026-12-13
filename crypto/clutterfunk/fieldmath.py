# 
# Gauss-Jordan elimination over any field (Python)
# 
# Copyright (c) 2026 Project Nayuki
# All rights reserved. Contact Nayuki for licensing.
# https://www.nayuki.io/page/gauss-jordan-elimination-over-any-field
# 

from __future__ import annotations
import math
from fractions import Fraction
from typing import Generic, TypeVar


E = TypeVar("E")
T = TypeVar("T")


# ---- Field abstract class ----

class Field(Generic[T]):
	"""An abstract base class representing a field in abstract algebra. Every field must
	satisfy all these axioms, where x, y, z are arbitrary elements of the field:
	- 0 is an element of the field, and 0 + x = x. (Existence of additive identity)
	- 1 is an element of the field, and 1 * x = x. (Existence of multiplicative identity)
	- 0 != 1. (Distinctness of additive and multiplicative identities)
	- x + y = y + x. (Commutativity of addition)
	- x * y = y * x. (Commutativity of multiplication)
	- (x + y) + z = x + (y + z). (Associativity of addition)
	- (x * y) * z = x * (y * z). (Associativity of multiplication)
	- x * (y + z) = (x * y) + (x * z). (Distributivity of multiplication over addition)
	- -x is an element of the field, such that x + (-x) = 0. (Existence of additive inverse)
	- If x != 0, then x^-1 is an element of the field, such that x * (x^-1) = 1. (Existence of multiplicative inverse)
	Each Field object should be stateless and immutable. The field element objects should be immutable too."""
	
	
	# -- Constant values --
	
	def zero(self) -> T:
		"""Returns the additive identity constant of this field."""
		raise NotImplementedError()
	
	
	def one(self) -> T:
		"""Returns the multiplicative identity constant of this field."""
		raise NotImplementedError()
	
	
	# -- Comparison --
	
	def equals(self, x: T, y: T) -> bool:
		"""Tests whether the two given elements are equal.
		Note that the elements are not required to implement their own __eq__() correctly.
		This means x == y is allowed to mismatch f.equals(x, y)."""
		raise NotImplementedError()
	
	
	# -- Addition/subtraction --
	
	def negate(self, x: T) -> T:
		"""Returns the additive inverse of the given element."""
		raise NotImplementedError()
	
	
	def add(self, x: T, y: T) -> T:
		"""Returns the sum of the two given elements."""
		raise NotImplementedError()
	
	
	def subtract(self, x: T, y: T) -> T:
		"""Returns the difference of the two given elements.
		A correct default implementation is provided."""
		return self.add(x, self.negate(y))
	
	
	# -- Multiplication/division --
	
	def reciprocal(self, x: T) -> T:
		"""Returns the multiplicative inverse of the given non-zero element."""
		raise NotImplementedError()
	
	
	def multiply(self, x: T, y: T) -> T:
		"""Returns the product of the two given elements."""
		raise NotImplementedError()
	
	
	def divide(self, x: T, y: T) -> T:
		"""Returns the quotient of the given elements.
		A correct default implementation is provided."""
		return self.multiply(x, self.reciprocal(y))



# ---- RationalField class ----

class RationalField(Field[Fraction]):
	"""The field of rational numbers (fractions)."""
	
	
	FIELD: RationalField
	
	
	# Private constructor.
	def __init__(self) -> None:
		pass
	
	
	def zero(self) -> Fraction:
		return Fraction(0)
	
	def one(self) -> Fraction:
		return Fraction(1)
	
	def equals(self, x: Fraction, y: Fraction) -> bool:
		return x == y
	
	
	def negate(self, x: Fraction) -> Fraction:
		return -x
	
	def add(self, x: Fraction, y: Fraction) -> Fraction:
		return x + y
	
	def subtract(self, x: Fraction, y: Fraction) -> Fraction:
		return x - y
	
	
	def reciprocal(self, x: Fraction) -> Fraction:
		return 1 / x
	
	def multiply(self, x: Fraction, y: Fraction) -> Fraction:
		return x * y
	
	def divide(self, x: Fraction, y: Fraction) -> Fraction:
		return x / y

# The singleton instance of the field.
RationalField.FIELD = RationalField()



# ---- PrimeField class ----

class PrimeField(Field[int]):
	"""A finite field of the form Z_p, where p is a prime number.
	Each element of this kind of field is an integer in the range [0, p).
	Both the field and the elements are immutable and thread-safe."""
	
	
	modulus: int
	
	
	def __init__(self, mod: int):
		"""Constructs a prime field with the given modulus. The modulus must be a
		prime number, but this crucial property is not checked by the constructor."""
		if mod < 2:
			raise ValueError("Modulus must be prime")
		# The modulus of this field, which is also the number of elements in this finite field. Must be prime.
		self.modulus = mod
	
	
	def zero(self) -> int:
		return 0
	
	def one(self) -> int:
		return 1
	
	
	def equals(self, x: int, y: int) -> bool:
		return self._check(x) == self._check(y)
	
	def negate(self, x: int) -> int:
		return -self._check(x) % self.modulus
	
	def add(self, x: int, y: int) -> int:
		return (self._check(x) + self._check(y)) % self.modulus
	
	def subtract(self, x: int, y: int) -> int:
		return (self._check(x) - self._check(y)) % self.modulus
	
	
	def multiply(self, x: int, y: int) -> int:
		return (self._check(x) * self._check(y)) % self.modulus
	
	
	def reciprocal(self, w: int) -> int:
		return pow(self._check(w), -1, self.modulus)
	
	
	# Checks if the given object is within the range of valid values, and returns the value itself.
	def _check(self, x: int) -> int:
		if not (0 <= x < self.modulus):
			raise ValueError("Not an element of this field: " + str(x))
		return x



# ---- BinaryField class ----

class BinaryField(Field[int]):
	"""A Galois field of the form GF(2^n/mod). Each element of this kind of field is a
	polynomial of degree less than n where each monomial coefficient is either 0 or 1.
	Both the field and the elements are immutable and thread-safe."""
	
	
	modulus: int
	size: int
	
	
	def __init__(self, mod: int):
		"""Constructs a binary field with the given modulus. The modulus must have
		degree at least 1. Also the modulus must be irreducible (not factorable) in Z_2,
		but this critical property is not checked by the constructor."""
		if mod <= 1:
			raise ValueError("Invalid modulus")
		
		# The modulus of this field represented as a string of bits in natural order.
		# For example, the modulus x^5 + x^1 + x^0 is represented by the integer value 0b100011 (binary) or 35 (decimal).
		self.modulus = mod
		
		# The number of (unique) elements in this field. It is a positive power of 2, e.g. 2, 4, 8, 16, etc.
		# The size of the field is equal to 2 to the power of the degree of the modulus.
		self.size = 1 << (mod.bit_length() - 1)
	
	
	def zero(self) -> int:
		return 0
	
	def one(self) -> int:
		return 1
	
	
	def equals(self, x: int, y: int) -> bool:
		return self._check(x) == self._check(y)
	
	def negate(self, x: int) -> int:
		return self._check(x)
	
	def add(self, x: int, y: int) -> int:
		return (self._check(x) + self._check(y)) % self.size
	
	def subtract(self, x: int, y: int) -> int:
		# return self.add(x, y)
		return (self._check(x) - self._check(y)) % self.size
	
	
	def multiply(self, x: int, y: int) -> int:
		self._check(x)
		self._check(y)
		result: int = 0
		while y != 0:
			if y & 1 != 0:
				result ^= x
			x <<= 1
			if x >= self.size:
				x ^= self.modulus
			y >>= 1
		return result
	
	
	def reciprocal(self, w: int) -> int:
		# Extended Euclidean GCD algorithm
		x: int = self.modulus
		y: int = self._check(w)
		
        
		return pow(y, -1, 65536)
		# if y == 0:
		# 	raise ValueError("Division by zero")
		# a: int = 0
		# b: int = 1
		# while y != 0:
		# 	q, r = self._divide_and_remainder(x, y)
		# 	if q == self.modulus:
		# 		q = 0
		# 	x, y = y, r
		# 	a, b = b, (a ^ self.multiply(q, b))
		# if x == 1:
		# 	return a
		# else:  # All non-zero values must have a reciprocal
		# 	raise AssertionError("Field modulus is not irreducible")
	
	
	# Returns a new tuple containing the pair of values (x div y, x mod y).
	def _divide_and_remainder(self, x: int, y: int) -> tuple[int,int]:
		quotient: int = 0
		ylen: int = y.bit_length()
		for i in reversed(range(x.bit_length() - ylen + 1)):
			if x.bit_length() == ylen + i:
				x ^= y << i
				quotient |= 1 << i
		return (quotient, x)
	
	
	# Checks if the given object is within the range of valid values, and returns the same value.
	def _check(self, x: int) -> int:
		if not (0 <= x < self.size):
			raise ValueError("Not an element of this field: " + str(x))
		return x



# ---- QuadraticSurdField class ----

class QuadraticSurdField(Field["QuadraticSurd"]):
	
	d: int
	
	
	def __init__(self, d: int):
		# The value under the square root. All arguments and return values must have d equal to this value.
		self.d = d
	
	
	def zero(self) -> QuadraticSurd:
		return QuadraticSurd(0, 0, 1, self.d)
	
	def one(self) -> QuadraticSurd:
		return QuadraticSurd(1, 0, 1, self.d)
	
	
	def equals(self, x: QuadraticSurd, y: QuadraticSurd) -> bool:
		self._check(x)
		self._check(y)
		return x == y
	
	
	def negate(self, x: QuadraticSurd) -> QuadraticSurd:
		self._check(x)
		return QuadraticSurd(-x.a, -x.b, x.c, x.d)
	
	
	def add(self, x: QuadraticSurd, y: QuadraticSurd) -> QuadraticSurd:
		self._check(x)
		self._check(y)
		return QuadraticSurd(x.a * y.c + y.a * x.c,
			x.b * y.c + y.b * x.c, x.c * y.c, self.d)
	
	
	def reciprocal(self, x: QuadraticSurd) -> QuadraticSurd:
		self._check(x)
		return QuadraticSurd(-x.a * x.c, x.b * x.c,
			x.b * x.b * self.d - x.a * x.a, self.d)
	
	
	def multiply(self, x: QuadraticSurd, y: QuadraticSurd) -> QuadraticSurd:
		self._check(x)
		self._check(y)
		return QuadraticSurd(x.a * y.a + x.b * y.b * self.d,
			x.a * y.b + y.a * x.b, x.c * y.c, self.d)
	
	
	def _check(self, x: QuadraticSurd) -> None:
		if x.d != self.d:
			raise ValueError(("The value under the square root must match that of the field"))



# ---- QuadraticSurd class ----

class QuadraticSurd:
	
	a: int
	b: int
	c: int
	d: int
	
	
	def __init__(self, a: int, b: int, c: int, d: int):
		if c == 0:
			raise ValueError("Division by zero")
		
		# Simplify
		if c < 0:
			a = -a
			b = -b
			c = -c
		gcd: int = math.gcd(math.gcd(a, b), c)
		if gcd != 1:
			a //= gcd
			b //= gcd
			c //= gcd
		
		self.a = a
		self.b = b
		self.c = c
		self.d = d
	
	
	def __eq__(self, other: object) -> bool:
		return isinstance(other, QuadraticSurd) and \
			(self.a, self.b, self.c, self.d) == (other.a, other.b, other.c, other.d)
	
	
	def __str__(self) -> str:
		return f"({self.a} + {self.b}*sqrt({self.c})) / {self.d}"



# ---- Matrix class ----

class Matrix(Generic[E]):
	"""Represents a mutable matrix of field elements, supporting linear algebra operations.
	Note that the dimensions of a matrix cannot be changed after construction. Not thread-safe."""
	
	
	f: Field[E]
	values: list[list[E]]
	
	
	def __init__(self, rows: int, cols: int, f: Field[E], val: E|None = None):
		"""Constructs a blank matrix with the given number of rows and columns, filled with
		the given value (defaulting to f.zero(), with operations from the given field."""
		if (rows <= 0) or (cols <= 0):
			raise ValueError("Invalid number of rows or columns")
		
		# The field used to operate on the values in the matrix.
		self.f = f
		if val is None:
			val = f.zero()
		# The values of the matrix stored in row-major order
		self.values = [[val] * cols for _ in range(rows)]
	
	
	# -- Basic matrix methods --
	
	def row_count(self) -> int:
		"""Returns the number of rows in this matrix, which is a positive integer."""
		return len(self.values)
	
	
	def column_count(self) -> int:
		"""Returns the number of columns in this matrix, which is a positive integer."""
		return len(self.values[0])
	
	
	def __getitem__(self, index: tuple[int,int]) -> E:
		"""Returns the element at the given location in this matrix."""
		row, col = index
		if not ((0 <= row < len(self.values)) and (0 <= col < len(self.values[row]))):
			raise IndexError("Row or column index out of bounds")
		return self.values[row][col]
	
	
	def __setitem__(self, index: tuple[int,int], val: E) -> None:
		"""Stores the given element at the given location in this matrix."""
		row, col = index
		if not ((0 <= row < len(self.values)) and (0 <= col < len(self.values[row]))):
			raise IndexError("Row or column index out of bounds")
		self.values[row][col] = val
	
	
	def clone(self) -> Matrix[E]:
		"""Returns a clone of this matrix. The field and elements are
		shallow-copied because they are assumed to be immutable."""
		result: Matrix[E] = Matrix(self.row_count(), self.column_count(), self.f)
		result.values = [list(row) for row in self.values]
		return result
	
	
	def transpose(self) -> Matrix[E]:
		"""Returns a new matrix that is equal to the transpose of this matrix. The field
		and elements are shallow-copied because they are assumed to be immutable."""
		rows: int = self.row_count()
		cols: int = self.column_count()
		result: Matrix[E] = Matrix(cols, rows, self.f)
		for i in range(rows):
			for j in range(cols):
				result.values[j][i] = self.values[i][j]
		return result
	
	
	def __str__(self) -> str:
		"""Returns a string representation of this matrix. The format is subject to change."""
		result: str = "["
		for (i, row) in enumerate(self.values):
			if i > 0:
				result += ",\n "
			result += "[" + ", ".join(str(val) for val in row) + "]"
		return result + "]"
	
	
	# -- Simple matrix row operations --
	
	def swap_rows(self, row0: int, row1: int) -> None:
		"""Swaps the two given rows of this matrix. If the two row indices are the same, the swap is a no-op."""
		if not ((0 <= row0 < len(self.values)) and (0 <= row1 < len(self.values))):
			raise IndexError("Row index out of bounds")
		self.values[row0], self.values[row1] = self.values[row1], self.values[row0]
	
	
	def multiply_row(self, row: int, factor: E) -> None:
		"""Multiplies the given row in this matrix by the given factor. In other words, row *= factor."""
		if not (0 <= row < len(self.values)):
			raise IndexError("Row index out of bounds")
		self.values[row] = [self.f.multiply(val, factor) for val in self.values[row]]
	
	
	def add_rows(self, srcrow: int, destrow: int, factor: E) -> None:
		"""Adds the first given row in this matrix multiplied by the given factor
		to the second given row. In other words, destdow += srcrow * factor."""
		if not ((0 <= srcrow < len(self.values)) and (0 <= destrow < len(self.values))):
			raise IndexError("Row index out of bounds")
		self.values[destrow] = [self.f.add(destval, self.f.multiply(srcval, factor))
			for (srcval, destval) in zip(self.values[srcrow], self.values[destrow])]
	
	
	def multiply(self, other: Matrix[E]) -> Matrix[E]:
		"""Returns a new matrix representing this matrix multiplied by the given matrix. Requires the given matrix to have
		the same number of rows as this matrix's number of columns. Remember that matrix multiplication is not commutative.
		The time complexity of this operation is O(self.rows * self.cols * other.cols)."""
		rows: int = self.row_count()
		cols: int = other.column_count()
		cells: int = self.column_count()
		result: Matrix[E] = Matrix(rows, cols, self.f)
		for i in range(rows):
			for j in range(cols):
				sum: E = self.f.zero()
				for k in range(cells):
					sum = self.f.add(self.f.multiply(self[i, k], other[k, j]), sum)
				result[i, j] = sum
		return result
	
	
	# -- Advanced matrix operations --
	
	def reduced_row_echelon_form(self) -> None:
		"""Converts this matrix to reduced row echelon form (RREF) using Gauss-Jordan elimination.
		Always succeeds, as long as the field follows the mathematical rules and does not raise an exception.
		If a field operation raises an exception, then this matrix is left in an unspecified state with valid field elements.
		The time complexity of this operation is O(rows * cols * min(rows, cols))."""
		rows: int = self.row_count()
		cols: int = self.column_count()
		
		# Compute row echelon form (REF)
		numpivots: int = 0
		for j in range(cols):  # For each column
			if numpivots >= rows:
				break
			pivotrow: int = numpivots
			while (pivotrow < rows) and self.f.equals(self[pivotrow, j], self.f.zero()):
				pivotrow += 1
			if pivotrow == rows:
				continue  # Cannot eliminate on this column
			self.swap_rows(numpivots, pivotrow)
			pivotrow = numpivots
			numpivots += 1
			
			# Simplify the pivot row
			self.multiply_row(pivotrow, self.f.reciprocal(self[pivotrow, j]))
			
			# Eliminate rows below
			for i in range(pivotrow + 1, rows):
				self.add_rows(pivotrow, i, self.f.negate(self[i, j]))
		
		# Compute reduced row echelon form (RREF)
		for i in reversed(range(numpivots)):
			# Find pivot
			pivotcol: int = 0
			while (pivotcol < cols) and self.f.equals(self[i, pivotcol], self.f.zero()):
				pivotcol += 1
			if pivotcol == cols:
				continue  # Skip this all-zero row
			
			# Eliminate rows above
			for j in range(i):
				self.add_rows(i, j, self.f.negate(self[j, pivotcol]))
	
	
	def invert(self) -> None:
		"""Replaces the values of this matrix with the inverse of this matrix. Requires the matrix to be square.
		Raises an exception if the matrix is singular (not invertible). If an exception is raised, this matrix is unchanged.
		The time complexity of this operation is O(rows^3)."""
		rows: int = self.row_count()
		cols: int = self.column_count()
		if rows != cols:
			raise RuntimeError("Matrix dimensions are not square")
		
		# Build augmented matrix: [this | identity]
		temp: Matrix[E] = Matrix(rows, cols * 2, self.f)
		for i in range(rows):
			for j in range(cols):
				temp[i, j] = self[i, j]
				temp[i, j + cols] = (self.f.one() if i == j else self.f.zero())
		
		# Do the main calculation
		temp.reduced_row_echelon_form()
		
		# Check that the left half is the identity matrix
		for i in range(rows):
			for j in range(cols):
				if not self.f.equals(temp[i, j], (self.f.one() if i == j else self.f.zero())):
					raise RuntimeError("Matrix is not invertible")
		
		# Extract inverse matrix from: [identity | inverse]
		for i in range(rows):
			for j in range(cols):
				self[i, j] = temp[i, j + cols]
	
	
	def determinant_and_ref(self) -> E:
		"""Returns the determinant of this matrix, and as a side effect converts the matrix to row echelon form (REF).
		Requires the matrix to be square. The leading coefficient of each row is not guaranteed to be one.
		Always succeeds, as long as the field follows the mathematical rules and does not raise an exception.
		The time complexity of this operation is O(rows^3)."""
		rows: int = self.row_count()
		cols: int = self.column_count()
		if rows != cols:
			raise RuntimeError("Matrix dimensions are not square")
		det: E = self.f.one()
		
		# Compute row echelon form (REF)
		numpivots: int = 0
		for j in range(cols):  # For each column
			# Find a pivot row for this column
			pivotrow: int = numpivots
			while (pivotrow < rows) and self.f.equals(self[pivotrow, j], self.f.zero()):
				pivotrow += 1
			
			if pivotrow < rows:
				# This column has a nonzero pivot
				if numpivots != pivotrow:
					self.swap_rows(numpivots, pivotrow)
					det = self.f.negate(det)
				pivotrow = numpivots
				numpivots += 1
			
				# Simplify the pivot row
				temp: E = self[pivotrow, j]
				self.multiply_row(pivotrow, self.f.reciprocal(temp))
				det = self.f.multiply(temp, det)
				
				# Eliminate rows below
				for i in range(pivotrow + 1, rows):
					self.add_rows(pivotrow, i, self.f.negate(self[i, j]))
			
			# Update determinant
			det = self.f.multiply(self[j, j], det)
		return det
