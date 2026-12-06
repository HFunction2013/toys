# Polyomino Generator

A simple tool to generate, sample, and visualize polyominoes.

## Quick Start

```bash
# Install dependency (only needed for images)
pip install pillow

# Generate 14-ominoes (default 200 samples)
python polyomino_ex.py 14

# Generate 14-ominoes with images
python polyomino_ex.py 14 --gen-picture

# Generate all polyominoes from 1 to 10
python polyomino_ex.py 10 --gen-all
```

## Usage

```
python polyomino_ex.py <n> [options]
```

### Options

| Option | Description |
|--------|-------------|
| `<n>` | Required. Polyomino size (1~16) |
| `--gen-all` | Generate all polyominoes from 1 to n |
| `--gen-picture` | Generate PNG images (requires pillow) |
| `--sample <count>` | Number of samples to export (default: 200) |

### Examples

```bash
# Just generate 14-ominoes
python polyomino_ex.py 14

# Generate 14-ominoes, 500 samples with images
python polyomino_ex.py 14 --gen-picture --sample 500

# Generate all from 1 to 10
python polyomino_ex.py 10 --gen-all

# Generate all from 1 to 10 with images
python polyomino_ex.py 10 --gen-all --gen-picture

# Generate 1 to 5, 100 samples each
python polyomino_ex.py 5 --gen-all --sample 100
```

## Output

Everything goes into `polyomino_output` folder:

```
polyomino_output/
├── all_14_ominoes.txt          ← All polyominoes in one file
├── 14_ominoes_texts/           ← Individual text files for each sample
│   ├── 14_omino_1.txt
│   └── ...
└── 14_ominoes_images/          ← Images (only with --gen-picture)
    ├── 14_omino_1.png
    └── ...
```

### Text Format Example

A 2-omino looks like this:
```
##
##
```

### Image Style

Each cell is a 5×5 pixel blue square with a gray border.

## Notes

- n > 10 can be slow. The program will ask before proceeding
- Results are cached. Running the same n again is instant
- Images need `pillow`. Without it, text output works fine
