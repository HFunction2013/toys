# fake_encypted_zip

Flip the ZIP "pseudo encryption" bit. The archive still opens with no password, but tools
report it as encrypted — enough to make a file refuse to open in viewers that check the flag,
and reversible without touching the compressed data.

## Usage

```bash
python main.py input.zip output.zip 1   # set the encryption flag
python main.py input.zip output.zip 0   # clear it again
```

The flag lives in two places, and both are patched: the local file header (`PK\x03\x04`,
flag at offset 6) and the central directory entry (`PK\x01\x02`, flag at offset 8). Nothing is
decompressed or recompressed, so the archive contents are byte-identical and the original CRC
still matches.
