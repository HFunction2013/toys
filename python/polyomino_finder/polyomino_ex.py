import sys
import pickle
import os
from functools import lru_cache

# Predefined known polyomino counts
KNOWN_COUNTS = {
    1: 1,
    2: 1,
    3: 2,
    4: 5,
    5: 12,
    6: 35,
    7: 108,
    8: 369,
    9: 1285,
    10: 4655,
    11: 17073,
    12: 63600,
    13: 238591,
    14: 901971,
    15: 3426576,
    16: 13079255
}

# Image configuration
CELL_SIZE = 5
BLUE_COLOR = (0, 0, 255)
BACKGROUND_COLOR = (255, 255, 255)
BORDER_COLOR = (200, 200, 200)

def rotate90(shape):
    """Rotate polyomino 90 degrees"""
    return frozenset((y, -x) for x, y in shape)

def rotate180(shape):
    """Rotate polyomino 180 degrees"""
    return frozenset((-x, -y) for x, y in shape)

def rotate270(shape):
    """Rotate polyomino 270 degrees"""
    return frozenset((-y, x) for x, y in shape)

def flip(shape):
    """Flip polyomino along x-axis"""
    return frozenset((x, -y) for x, y in shape)

def translate(shape):
    """Translate polyomino to origin"""
    if not shape:
        return frozenset()
    min_x = min(x for x, y in shape)
    min_y = min(y for x, y in shape)
    return frozenset((x - min_x, y - min_y) for x, y in shape)

@lru_cache(maxsize=None)
def normalize(shape_tuple):
    """Generate canonical form of polyomino"""
    shape = frozenset(shape_tuple)

    transformations = [
        shape,
        rotate90(shape),
        rotate180(shape),
        rotate270(shape),
        flip(shape),
        rotate90(flip(shape)),
        rotate180(flip(shape)),
        rotate270(flip(shape))
    ]

    normalized = [translate(t) for t in transformations]
    tuple_list = [tuple(sorted(s)) for s in normalized]
    return min(tuple_list)

def generate_polyominoes(n, cache_dir="./polyomino_cache"):
    """Generate all n-ominoes with caching"""
    if not os.path.exists(cache_dir):
        os.makedirs(cache_dir)

    cache_file = os.path.join(cache_dir, f"polyominoes_{n}.pkl")
    if os.path.exists(cache_file):
        print(f"Loading {n}-ominoes from cache...")
        with open(cache_file, "rb") as f:
            return pickle.load(f)

    if n == 1:
        result = {((0, 0),)}
        with open(cache_file, "wb") as f:
            pickle.dump(result, f)
        return result

    prev_polyominoes = generate_polyominoes(n - 1, cache_dir)
    current_polyominoes = set()

    total_prev = len(prev_polyominoes)
    progress_interval = max(1, total_prev // 100)

    for i, poly in enumerate(prev_polyominoes):
        if i % progress_interval == 0:
            progress = (i / total_prev) * 100
            print(f"Generating {n}-ominoes: {progress:.1f}% ({len(current_polyominoes)} found)", end="\r")

        neighbors = set()
        for (x, y) in poly:
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                new_cell = (x + dx, y + dy)
                if new_cell not in poly:
                    neighbors.add(new_cell)

        for cell in neighbors:
            new_shape_tuple = tuple(sorted(list(poly) + [cell]))
            norm = normalize(new_shape_tuple)
            current_polyominoes.add(norm)

    if n in KNOWN_COUNTS and len(current_polyominoes) != KNOWN_COUNTS[n]:
        print(f"Warning: Generated {n}-omino count doesn't match known value "
              f"({len(current_polyominoes)} vs {KNOWN_COUNTS[n]})")
    else:
        print(f"Successfully generated {n}-ominoes, total: {len(current_polyominoes)}")

    with open(cache_file, "wb") as f:
        pickle.dump(current_polyominoes, f)

    return current_polyominoes

def polyomino_to_hash_string(poly):
    """Convert polyomino to hash character string representation"""
    if not poly:
        return ""

    xs = [x for x, y in poly]
    ys = [y for x, y in poly]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    lines = []
    for y in range(min_y, max_y + 1):
        row = []
        for x in range(min_x, max_x + 1):
            if (x, y) in poly:
                row.append("#")
            else:
                row.append(" ")
        lines.append("".join(row))
    return "\n".join(lines)

def create_polyomino_image(poly, output_path):
    """Create blue square image of polyomino (5x5 pixels per cell)"""
    from PIL import Image, ImageDraw
    
    if not poly:
        return

    xs = [x for x, y in poly]
    ys = [y for x, y in poly]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    width = (max_x - min_x + 1) * CELL_SIZE
    height = (max_y - min_y + 1) * CELL_SIZE

    image = Image.new("RGB", (width, height), BACKGROUND_COLOR)
    draw = ImageDraw.Draw(image)

    for (x, y) in poly:
        img_x = (x - min_x) * CELL_SIZE
        img_y = (y - min_y) * CELL_SIZE
        draw.rectangle(
            [img_x, img_y, img_x + CELL_SIZE - 1, img_y + CELL_SIZE - 1],
            fill=BLUE_COLOR,
            outline=BORDER_COLOR,
            width=1
        )

    image.save(output_path)

def export_polyominoes(polyominoes, n, gen_pictures=False, sample_count=200, output_dir="./polyomino_output"):
    """Export polyominoes to text files and optionally images"""
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    sorted_polyominoes = sorted(polyominoes)
    total = len(sorted_polyominoes)

    # Generate complete text file with all polyominoes
    all_filename = os.path.join(output_dir, f"all_{n}_ominoes.txt")
    with open(all_filename, "w", encoding="utf-8") as f:
        f.write(f"Total {n}-ominoes: {total}\n\n")
        for i, poly in enumerate(sorted_polyominoes):
            f.write(f"Polyomino {i+1}:\n")
            f.write(polyomino_to_hash_string(set(poly)) + "\n\n")

    print(f"All {n}-ominoes exported to {all_filename}")

    # Calculate sampling indices
    if total <= sample_count:
        sample_indices = list(range(total))
        interval = 1
    else:
        interval = total / sample_count
        sample_indices = [int(i * interval) for i in range(sample_count)]
        sample_indices[-1] = total - 1

    print(f"Sampling {len(sample_indices)} out of {total} polyominoes (interval ~{interval:.1f})")

    # Create directories for individual files
    texts_dir = os.path.join(output_dir, f"{n}_ominoes_texts")
    os.makedirs(texts_dir, exist_ok=True)

    # Process sampled polyominoes
    for idx, sample_idx in enumerate(sample_indices):
        poly = sorted_polyominoes[sample_idx]
        
        # Always generate text file
        text_path = os.path.join(texts_dir, f"{n}_omino_{sample_idx+1}.txt")
        with open(text_path, "w", encoding="utf-8") as f:
            f.write(f"{n}-omino #{sample_idx+1}:\n")
            f.write(polyomino_to_hash_string(set(poly)) + "\n")

        # Only generate picture if --gen-picture is specified
        if gen_pictures:
            images_dir = os.path.join(output_dir, f"{n}_ominoes_images")
            os.makedirs(images_dir, exist_ok=True)
            image_path = os.path.join(images_dir, f"{n}_omino_{sample_idx+1}.png")
            create_polyomino_image(set(poly), image_path)

        if (idx + 1) % 50 == 0:
            print(f"Processed {idx+1}/{len(sample_indices)} sampled polyominoes", end="\r")

    print(f"\nIndividual text files exported to {texts_dir} directory")
    if gen_pictures:
        images_dir = os.path.join(output_dir, f"{n}_ominoes_images")
        print(f"Images exported to {images_dir} directory")

def process_n_value(n, gen_pictures=False, sample_count=200):
    """Generate and export polyominoes for a specific n value"""
    print(f"\n{'='*60}")
    print(f"Processing {n}-ominoes")
    print(f"{'='*60}")
    
    polyominoes = generate_polyominoes(n)
    print(f"Found {len(polyominoes)} distinct {n}-ominoes")
    
    output_dir = "./polyomino_output"
    export_polyominoes(polyominoes, n, gen_pictures, sample_count, output_dir)

def parse_args():
    """Parse command line arguments"""
    args = {
        'n': None,
        'gen_all': False,
        'gen_pictures': False,
        'sample_count': 200
    }
    
    i = 1
    while i < len(sys.argv):
        arg = sys.argv[i]
        if arg == '--gen-all':
            args['gen_all'] = True
        elif arg == '--gen-picture':
            args['gen_pictures'] = True
        elif arg == '--sample':
            i += 1
            if i < len(sys.argv):
                try:
                    args['sample_count'] = int(sys.argv[i])
                except ValueError:
                    print(f"Error: Invalid sample count '{sys.argv[i]}'")
                    sys.exit(1)
            else:
                print("Error: --sample requires a number argument")
                sys.exit(1)
        else:
            try:
                args['n'] = int(arg)
            except ValueError:
                print(f"Error: Unknown argument '{arg}'")
                sys.exit(1)
        i += 1
    
    return args

if __name__ == "__main__":
    args = parse_args()
    
    if args['n'] is None:
        print("Usage: python polyomino_ex.py <n> [options]")
        print("Options:")
        print("  --gen-all           Generate all polyominoes from 1 to n")
        print("  --gen-picture       Generate PNG images for sampled polyominoes")
        print("  --sample <count>    Number of samples to export (default: 200)")
        print("\nExamples:")
        print("  python polyomino_ex.py 14")
        print("  python polyomino_ex.py 14 --gen-picture --sample 500")
        print("  python polyomino_ex.py 10 --gen-all")
        print("  python polyomino_ex.py 10 --gen-all --gen-picture")
        sys.exit(1)
    
    n = args['n']
    gen_pictures = args['gen_pictures']
    sample_count = args['sample_count']
    gen_all = args['gen_all']
    
    # Validate n
    if n < 1 or n > 18:
        print("Please enter a positive integer n between 1 and 16")
        sys.exit(1)
    
    # Check PIL availability if generating pictures
    if gen_pictures:
        try:
            from PIL import Image
        except ImportError:
            print("PIL library required for picture generation. Install it: pip install pillow")
            sys.exit(1)
    
    if gen_all:
        # Generate all polyominoes from 1 to n
        print(f"Generating all polyominoes from 1 to {n}")
        print(f"Sample count per n: {sample_count}")
        if gen_pictures:
            print("Picture generation enabled")
        print("-" * 40)
        
        for i in range(1, n + 1):
            if i > 10:
                print(f"\nWarning: Processing {i}-ominoes may take significant time")
                print(f"Known count for {i}-ominoes: {KNOWN_COUNTS.get(i, 'unknown')}")
                confirm = input(f"Continue with {i}-ominoes? (y/n): ")
                if confirm.lower() != 'y':
                    print(f"Skipping {i}-ominoes and above")
                    break
            
            process_n_value(i, gen_pictures, sample_count)
    else:
        # Generate only the specified n
        if n > 10:
            print(f"Warning: Processing {n}-ominoes may require significant time and memory")
            print(f"Known count for {n}-ominoes: {KNOWN_COUNTS.get(n, 'unknown')}")
            confirm = input("Continue? (y/n): ")
            if confirm.lower() != 'y':
                sys.exit(0)
        
        process_n_value(n, gen_pictures, sample_count)
    
    print("\nDone!")
