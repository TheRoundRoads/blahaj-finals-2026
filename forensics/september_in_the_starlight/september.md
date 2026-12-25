# september-in-the-starlight

For this challenge we are given a password protected zip file `september.zip`, which contains a single file `september.fits`.

Since we don't know the password, we likely need to use something like `bkcrack` with a known file format.

From the [wiki](https://en.wikipedia.org/wiki/List_of_file_signatures), we can search for the magic bytes:
```
53 49 4D 50 4C 45 20 20 3D 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 54
```

Write to file:
```python
open("prefix.bin", "wb").write(bytes.fromhex("53 49 4D 50 4C 45 20 20 3D 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 20 54"))
```

Refer to [this writeup](https://ctftime.org/writeup/39498) on bkcrack usage:
```sh
$ bkcrack -C september.zip -c september.fits -p prefix.bin     
bkcrack 1.8.2 - 2026-12-20
[11:53:39] Z reduction using 23 bytes of known plaintext
100.0 % (23 / 23)
[11:53:39] Attack on 351138 Z values at index 6
Keys: 8a4f0daf 3ea35529 929f34b1
27.1 % (95102 / 351138)
Found a solution. Stopping.
You may resume the attack with the option: --continue-attack 95102
[11:54:31] Keys
8a4f0daf 3ea35529 929f34b1
```

Remove password ans extract file:
```sh
$ bkcrack -C september.zip -k 8a4f0daf 3ea35529 929f34b1 -D decrypted.zip
bkcrack 1.8.2 - 2026-12-20
[11:58:34] Writing decrypted archive decrypted.zip
100.0 % (1 / 1)
$ unzip decrypted.zip 
Archive:  decrypted.zip
 extracting: september.fits
```

Use this website to view the image: https://www.npfcalculator.com/fits-viewer

![Resulting image](image.png)

We can flip it vertically to get the flag: `bctf{i can see! the world can be alive.}`