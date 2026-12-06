# ImagePixelator

Pixelate every image in the current directory at nine block sizes, one JPEG per level —
handy for "how does this look as 8-bit art" browsing.

## Usage

```bash
javac ImagePixelator.java
java ImagePixelator          # runs on the current directory
```

For each image it writes `<name>_<n>px.jpg` for `n` in `1, 2, 4, 8, 16, 32, 64, 128, 256`. Each
level is a block size in pixels: the picture is averaged into square blocks of that size and
scaled back up, so `1px` is the original and `256px` is a handful of colour fields. Block size
is capped so it never exceeds the shorter image side.

Reads `.jpg`, `.jpeg`, `.png`, `.bmp`, `.gif`; output is always JPEG, so transparency is lost.
