# file-pic

Turn any file into a **lossless PNG** and turn it back again. Pure standard library —
`zlib` and `struct` only, no Pillow.

## Usage

```bash
python3 fpic.py encode secret.dat secret.png          # optional: --width 320 --base 200
python3 fpic.py decode secret.png --out-dir restored
```

`--base` (2–255) is the numeral base each byte is expanded into; larger bases pack more
pixels per byte, smaller bases make a bigger but more colourful image. `--width` sets the
image width in pixels, the height follows from the data length.

## How it works

The pixel stream is read row by row, left to right:

| Pixel | Meaning |
|---|---|
| 0, 1, 2 | red / green / blue markers |
| 3 | header: `r` = checksum of body, `g` = filename length, `b` = base |
| 4 … 4+base-1 | colour table, one rainbow-hued pixel per digit |
| … | filename, one pixel per UTF-8 byte |
| last | body, each byte split into digits and drawn with the colour table |

The checksum is verified on decode, so a re-encoded or edited PNG is rejected instead of
silently producing garbage.
