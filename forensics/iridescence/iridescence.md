# Iridescence

For this challenge, we are given a single image `iridescence.png`, and the goal is to recover the PNG.

Opening in hex editor, we see that both the section names and checksums have been replace with `LOVE`. The goal is just to replace them.

We can write a script to do this:
1. Get all positions of `LOVE` in the image
2. Pair them up for `(section_name_idx, checksum_idx)`
3. Replace with corresponding section names in order: IHDR, PLTE, IDAT, IDAT, ..., IDAT, IEND
4. Compute checksums and replace checksums

Running the script we get [out.png](./out.png) containing the flag: `bctf{what do you fi-i-i-ind? in white collar tri-i-i-ibes? i'll be condescending about the other si-i-i-de can you decide tonight? that you will fi-i-i-ind answers to why you love him, when he's still forty five?}`