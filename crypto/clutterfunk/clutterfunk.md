# Clutterfunk
## Overview
|Difficulty|Solves|Solved during CTF|
|-|-|-|
|Easy|3|No|

Concepts:
- Learning with Errors (LWE)
- Gaussian Elimination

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


