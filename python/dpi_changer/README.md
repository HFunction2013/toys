# dpi_changer

Batch-generate one image at many target sizes — the thing you need when an upload form asks
for the same picture at six resolutions.

## Usage

```bash
pip install pillow
python3 pp.py input.jpg -s 100x100 200x200 512x512 -o output
```

| Option | Meaning |
|---|---|
| `-s/--sizes` | target sizes, `WIDTHxHEIGHT`, one or more (required) |
| `-o/--output` | output directory, default `output` |
| `--prefix`, `--suffix` | decorate the generated file names |
| `--no-keep-ratio` | stretch instead of fitting the aspect ratio |
| `--background R G B` | fill colour for the bars left by aspect-ratio fitting |

Resampling is `LANCZOS`. Supported inputs: png, jpg, jpeg, bmp, tiff, webp.
