# zipbin

Hide files inside plain-text files. Each file is base85-encoded, which keeps it printable
ASCII, so the result can live in a `.txt` where a binary would be refused.

## Usage

```bash
python3 encoder.py photo.jpg        # writes photo.jpg.bin  (text)
python3 decoder.py photo.jpg        # reads  photo.jpg.bin  -> photo.jpg

python3 mergebins.py a.bin b.bin c.bin   # writes merge.bins
python3 decode_bins.py merge.bins        # restores a.bin, b.bin, c.bin
```

`encoder.py` writes the Python representation of the base85 bytes and `decoder.py` reads it
back with `eval`, so the pair only trusts files it produced itself — treat `.bin` input as
code, not as data. `mergebins.py` concatenates name/value lines, `decode_bins.py` splits them
back into one file per line pair.
