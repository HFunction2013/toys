import sys
import pickle
import os
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
import asyncio
import aiofiles
from multiprocessing import cpu_count
import time
from typing import Set, Tuple, FrozenSet, List

# Predefined known polyomino counts
KNOWN_COUNTS = {
    1: 1, 2: 1, 3: 2, 4: 5, 5: 12, 6: 35, 7: 108, 8: 369,
    9: 1285, 10: 4655, 11: 17073, 12: 63600, 13: 238591,
    14: 901971, 15: 3426576, 16: 13079255
}

# Image configuration
CELL_SIZE = 5
BLUE_COLOR = (0, 0, 255)
BACKGROUND_COLOR = (255, 255, 255)
BORDER_COLOR = (200, 200, 200)

def rotate90(shape: FrozenSet[Tuple[int, int]]) -> FrozenSet[Tuple[int, int]]:
    """Rotate polyomino 90 degrees clockwise"""
    return frozenset((y, -x) for x, y in shape)

def rotate180(shape: FrozenSet[Tuple[int, int]]) -> FrozenSet[Tuple[int, int]]:
    """Rotate polyomino 180 degrees"""
    return frozenset((-x, -y) for x, y in shape)

def rotate270(shape: FrozenSet[Tuple[int, int]]) -> FrozenSet[Tuple[int, int]]:
    """Rotate polyomino 270 degrees clockwise"""
    return frozenset((-y, x) for x, y in shape)

def flip(shape: FrozenSet[Tuple[int, int]]) -> FrozenSet[Tuple[int, int]]:
    """Flip polyomino horizontally (mirror along x-axis)"""
    return frozenset((x, -y) for x, y in shape)

def translate(shape: FrozenSet[Tuple[int, int]]) -> FrozenSet[Tuple[int, int]]:
    """Translate polyomino so its minimum coordinates become (0,0)"""
    if not shape:
        return frozenset()
    min_x = min(x for x, y in shape)
    min_y = min(y for x, y in shape)
    return frozenset((x - min_x, y - min_y) for x, y in shape)

@lru_cache(maxsize=1000000)
def normalize_fast(shape_tuple: Tuple[Tuple[int, int], ...]) -> Tuple[Tuple[int, int], ...]:
    """
    Generate canonical form of polyomino by finding the minimal representation
    among all rotations and reflections.
    Uses a list instead of set to properly store all transformation candidates.
    """
    shape = frozenset(shape_tuple)
    
    # Store all transformation results in a list
    candidates = []
    
    # Original shape
    candidates.append(translate(shape))
    
    # Rotations
    candidates.append(translate(rotate90(shape)))
    candidates.append(translate(rotate180(shape)))
    candidates.append(translate(rotate270(shape)))
    
    # Reflection
    flipped = translate(flip(shape))
    candidates.append(flipped)
    
    # Reflected + rotated
    candidates.append(translate(rotate90(flip(shape))))
    candidates.append(translate(rotate180(flip(shape))))
    candidates.append(translate(rotate270(flip(shape))))
    
    # Convert to tuples, sort each, and pick the lexicographically smallest
    tuple_candidates = [tuple(sorted(c)) for c in candidates]
    return min(tuple_candidates)

def process_batch(batch_data: Tuple[List[Tuple], int]) -> Set[Tuple]:
    """
    Process a batch of polyominoes - designed for multi-processing.
    For each polyomino, adds all possible adjacent cells and normalizes.
    """
    batch, n = batch_data
    current_polyominoes = set()
    
    for poly in batch:
        # Find all neighbor cells
        poly_set = frozenset(poly)
        neighbors = set()
        
        for (x, y) in poly_set:
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                new_cell = (x + dx, y + dy)
                if new_cell not in poly_set:
                    neighbors.add(new_cell)
        
        # Create new polyomino for each neighbor and normalize
        for cell in neighbors:
            new_shape = list(poly) + [cell]
            new_shape_tuple = tuple(sorted(new_shape))
            norm = normalize_fast(new_shape_tuple)
            current_polyominoes.add(norm)
    
    return current_polyominoes

async def async_write_file(filename: str, content: str):
    """Write content to file asynchronously"""
    async with aiofiles.open(filename, 'w', encoding='utf-8') as f:
        await f.write(content)

async def async_create_image(poly, output_path: str):
    """Create a PNG image of the polyomino asynchronously"""
    from PIL import Image, ImageDraw
    
    if not poly:
        return
    
    xs = [x for x, y in poly]
    ys = [y for x, y in poly]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    
    width = (max_x - min_x + 1) * CELL_SIZE
    height = (max_y - min_y + 1) * CELL_SIZE
    
    loop = asyncio.get_event_loop()
    with ThreadPoolExecutor(max_workers=4) as executor:
        await loop.run_in_executor(
            executor,
            _create_image_sync,
            poly, output_path, min_x, min_y, width, height
        )

def _create_image_sync(poly, output_path, min_x, min_y, width, height):
    """Synchronous image creation (runs in thread pool)"""
    from PIL import Image, ImageDraw
    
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

class PolyominoGenerator:
    """Multi-process + async hybrid Polyomino generator"""
    
    def __init__(self, cache_dir: str = "./polyomino_cache"):
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
        # Use all available CPU cores minus one (leave one for system)
        self.num_processes = max(1, cpu_count() - 1)
        
    def generate(self, n: int) -> Set[Tuple]:
        """Generate all n-ominoes using multi-processing"""
        cache_file = os.path.join(self.cache_dir, f"polyominoes_{n}.pkl")
        
        # Check cache first
        if os.path.exists(cache_file):
            print(f"Loading {n}-ominoes from cache...")
            with open(cache_file, "rb") as f:
                return pickle.load(f)
        
        # Base case
        if n == 1:
            result = {((0, 0),)}
            self._save_cache(cache_file, result)
            return result
        
        # Recursively generate previous level
        prev_polyominoes = self.generate(n - 1)
        
        print(f"Generating {n}-ominoes using {self.num_processes} processes...")
        
        # Split into batches for parallel processing
        prev_list = list(prev_polyominoes)
        batch_size = max(1, len(prev_list) // (self.num_processes * 4))
        batches = []
        
        for i in range(0, len(prev_list), batch_size):
            batch = prev_list[i:i+batch_size]
            batches.append((batch, n))
        
        print(f"Split into {len(batches)} batches (batch size: {batch_size})")
        
        # Parallel processing
        start_time = time.time()
        current_polyominoes = set()
        
        with ProcessPoolExecutor(max_workers=self.num_processes) as executor:
            futures = {executor.submit(process_batch, batch): i 
                      for i, batch in enumerate(batches)}
            
            completed = 0
            total = len(futures)
            
            for future in as_completed(futures):
                try:
                    result = future.result()
                    current_polyominoes.update(result)
                except Exception as e:
                    print(f"Batch failed: {e}")
                
                completed += 1
                if completed % max(1, total // 20) == 0:
                    elapsed = time.time() - start_time
                    progress = (completed / total) * 100
                    print(f"Progress: {progress:.1f}% ({completed}/{total}), "
                          f"found {len(current_polyominoes)}, "
                          f"elapsed: {elapsed:.1f}s")
        
        elapsed = time.time() - start_time
        print(f"Generation completed in {elapsed:.1f}s")
        
        # Verify against known values
        if n in KNOWN_COUNTS and len(current_polyominoes) != KNOWN_COUNTS[n]:
            print(f"Warning: Generated {n}-omino count doesn't match known value "
                  f"({len(current_polyominoes)} vs {KNOWN_COUNTS[n]})")
        else:
            print(f"Successfully generated {n}-ominoes, total: {len(current_polyominoes)}")
        
        # Save to cache
        self._save_cache(cache_file, current_polyominoes)
        return current_polyominoes
    
    def _save_cache(self, cache_file: str, data: Set):
        """Save data to pickle cache file"""
        with open(cache_file, "wb") as f:
            pickle.dump(data, f)

class AsyncExporter:
    """Async exporter for polyominoes"""
    
    def __init__(self, output_dir: str = "./polyomino_output"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    async def export_all(self, polyominoes: Set[Tuple], n: int, 
                         gen_pictures: bool = False, sample_count: int = 200):
        """Export all polyominoes to files asynchronously"""
        sorted_polyominoes = sorted(polyominoes)
        total = len(sorted_polyominoes)
        
        # Write complete file with all polyominoes
        all_filename = os.path.join(self.output_dir, f"all_{n}_ominoes.txt")
        
        async with aiofiles.open(all_filename, 'w', encoding='utf-8') as f:
            await f.write(f"Total {n}-ominoes: {total}\n\n")
            
            # Write in batches to manage memory
            batch_size = 1000
            for i in range(0, total, batch_size):
                batch = sorted_polyominoes[i:i+batch_size]
                content = ""
                for j, poly in enumerate(batch):
                    idx = i + j + 1
                    content += f"Polyomino {idx}:\n"
                    content += self._polyomino_to_hash_string(set(poly)) + "\n\n"
                await f.write(content)
        
        print(f"All {n}-ominoes exported to {all_filename}")
        
        # Calculate sampling indices
        if total <= sample_count:
            sample_indices = list(range(total))
        else:
            interval = total / sample_count
            sample_indices = [int(i * interval) for i in range(sample_count)]
            sample_indices[-1] = total - 1
        
        print(f"Sampling {len(sample_indices)} out of {total} polyominoes")
        
        # Concurrently export sampled polyominoes
        tasks = []
        texts_dir = os.path.join(self.output_dir, f"{n}_ominoes_texts")
        os.makedirs(texts_dir, exist_ok=True)
        
        for idx, sample_idx in enumerate(sample_indices):
            poly = sorted_polyominoes[sample_idx]
            
            # Text file task
            text_path = os.path.join(texts_dir, f"{n}_omino_{sample_idx+1}.txt")
            content = f"{n}-omino #{sample_idx+1}:\n"
            content += self._polyomino_to_hash_string(set(poly)) + "\n"
            tasks.append(self._write_text_file(text_path, content))
            
            # Image task (optional)
            if gen_pictures:
                images_dir = os.path.join(self.output_dir, f"{n}_ominoes_images")
                os.makedirs(images_dir, exist_ok=True)
                image_path = os.path.join(images_dir, f"{n}_omino_{sample_idx+1}.png")
                tasks.append(async_create_image(set(poly), image_path))
            
            # Control concurrency - process in batches of 50
            if len(tasks) >= 50:
                await asyncio.gather(*tasks)
                tasks = []
                print(f"Processed {idx+1}/{len(sample_indices)} sampled polyominoes", end="\r")
        
        # Process remaining tasks
        if tasks:
            await asyncio.gather(*tasks)
        
        print(f"\nIndividual text files exported to {texts_dir} directory")
        if gen_pictures:
            images_dir = os.path.join(self.output_dir, f"{n}_ominoes_images")
            print(f"Images exported to {images_dir} directory")
    
    async def _write_text_file(self, path: str, content: str):
        """Write a single text file asynchronously"""
        async with aiofiles.open(path, 'w', encoding='utf-8') as f:
            await f.write(content)
    
    def _polyomino_to_hash_string(self, poly):
        """Convert polyomino to hash (#) character string representation"""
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

def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Usage: python polyomino_optimized.py <n> [options]")
        print("Options:")
        print("  --gen-all           Generate all polyominoes from 1 to n")
        print("  --gen-picture       Generate PNG images for sampled polyominoes")
        print("  --sample <count>    Number of samples to export (default: 200)")
        sys.exit(1)
    
    n = int(sys.argv[1])
    gen_pictures = '--gen-picture' in sys.argv
    gen_all = '--gen-all' in sys.argv
    sample_count = 200
    
    if '--sample' in sys.argv:
        idx = sys.argv.index('--sample')
        if idx + 1 < len(sys.argv):
            sample_count = int(sys.argv[idx + 1])
    
    # Validate input
    if n < 1 or n > 16:
        print("Please enter a positive integer n between 1 and 16")
        sys.exit(1)
    
    # Check PIL availability
    if gen_pictures:
        try:
            from PIL import Image
        except ImportError:
            print("PIL library required. Install: pip install pillow aiofiles")
            sys.exit(1)
    
    # Create generator and exporter
    generator = PolyominoGenerator()
    exporter = AsyncExporter()
    
    if gen_all:
        # Generate all polyominoes from 1 to n
        print(f"Generating all polyominoes from 1 to {n}")
        print(f"Using {generator.num_processes} CPU cores")
        print("-" * 40)
        
        for i in range(1, n + 1):
            if i > 10:
                print(f"\nWarning: Processing {i}-ominoes may take significant time")
                confirm = input(f"Continue with {i}-ominoes? (y/n): ")
                if confirm.lower() != 'y':
                    print(f"Skipping {i}-ominoes and above")
                    break
            
            print(f"\n{'='*60}")
            print(f"Processing {i}-ominoes")
            print(f"{'='*60}")
            
            polyominoes = generator.generate(i)
            print(f"Found {len(polyominoes)} distinct {i}-ominoes")
            
            asyncio.run(exporter.export_all(polyominoes, i, gen_pictures, sample_count))
    else:
        # Generate only the specified n
        if n > 10:
            print(f"Warning: Processing {n}-ominoes may take significant time")
            confirm = input("Continue? (y/n): ")
            if confirm.lower() != 'y':
                sys.exit(0)
        
        print(f"Generating {n}-ominoes using {generator.num_processes} CPU cores")
        
        polyominoes = generator.generate(n)
        print(f"Found {len(polyominoes)} distinct {n}-ominoes")
        
        asyncio.run(exporter.export_all(polyominoes, n, gen_pictures, sample_count))
    
    print("\nDone!")

if __name__ == "__main__":
    import multiprocessing as mp
    # Required for macOS compatibility
    mp.set_start_method('spawn', force=True)
    
    # Clear any old incorrect cache files
    import glob
    cache_files = glob.glob("./polyomino_cache/*.pkl")
    if cache_files:
        print("Clearing old cache files due to algorithm fix...")
        for f in cache_files:
            os.remove(f)
        print("Cache cleared!")
    
    main()
