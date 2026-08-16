import sys
import pickle
import os
from functools import lru_cache
from PIL import Image, ImageDraw

# 预定义已知的连块数量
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

# 图片配置
CELL_SIZE = 5  # 每个格子的像素大小（5x5像素）
BLUE_COLOR = (0, 0, 255)  # 蓝色RGB值
BACKGROUND_COLOR = (255, 255, 255)  # 白色背景
BORDER_COLOR = (200, 200, 200)  # 格子边框颜色
SAMPLE_COUNT = 200  # 总共采样200个连块

def rotate90(shape):
    """将连块旋转90度"""
    return frozenset((y, -x) for x, y in shape)

def rotate180(shape):
    """将连块旋转180度"""
    return frozenset((-x, -y) for x, y in shape)

def rotate270(shape):
    """将连块旋转270度"""
    return frozenset((-y, x) for x, y in shape)

def flip(shape):
    """将连块沿x轴翻转"""
    return frozenset((x, -y) for x, y in shape)

def translate(shape):
    """将连块平移到原点，使最小x和最小y为0"""
    if not shape:
        return frozenset()
    min_x = min(x for x, y in shape)
    min_y = min(y for x, y in shape)
    return frozenset((x - min_x, y - min_y) for x, y in shape)

@lru_cache(maxsize=None)
def normalize(shape_tuple):
    """生成连块的标准形式（所有等价形态中字典序最小的）"""
    shape = frozenset(shape_tuple)
    
    # 生成所有8种可能的等价形态（旋转和翻转组合）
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
    
    # 对每种形态进行平移标准化
    normalized = [translate(t) for t in transformations]
    
    # 将集合转换为排序后的元组，以便比较
    tuple_list = [tuple(sorted(s)) for s in normalized]
    
    # 返回字典序最小的元组作为标准形式
    return min(tuple_list)

def generate_polyominoes(n, cache_dir="./polyomino_cache"):
    """生成所有n连块，使用缓存机制加速计算"""
    # 检查缓存目录是否存在，不存在则创建
    if not os.path.exists(cache_dir):
        os.makedirs(cache_dir)
    
    # 检查是否有缓存文件
    cache_file = os.path.join(cache_dir, f"polyominoes_{n}.pkl")
    if os.path.exists(cache_file):
        print(f"从缓存加载 {n} 连块...")
        with open(cache_file, "rb") as f:
            return pickle.load(f)
    
    # 基础情况
    if n == 1:
        result = {((0, 0),)}
        with open(cache_file, "wb") as f:
            pickle.dump(result, f)
        return result
    
    # 递归生成n-1连块
    prev_polyominoes = generate_polyominoes(n - 1, cache_dir)
    current_polyominoes = set()
    
    # 进度跟踪
    total_prev = len(prev_polyominoes)
    progress_interval = max(1, total_prev // 100)  # 每1%显示一次进度
    
    for i, poly in enumerate(prev_polyominoes):
        # 显示进度
        if i % progress_interval == 0:
            progress = (i / total_prev) * 100
            print(f"生成 {n} 连块: {progress:.1f}% ({len(current_polyominoes)} 种)", end="\r")
        
        # 找到所有可能的扩展位置
        neighbors = set()
        for (x, y) in poly:
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                new_cell = (x + dx, y + dy)
                if new_cell not in poly:
                    neighbors.add(new_cell)
        
        # 尝试添加每个相邻空位
        for cell in neighbors:
            new_shape_tuple = tuple(sorted(list(poly) + [cell]))
            # 计算标准形式并添加到集合中
            norm = normalize(new_shape_tuple)
            current_polyominoes.add(norm)
    
    # 验证生成的数量是否与已知数据一致
    if n in KNOWN_COUNTS and len(current_polyominoes) != KNOWN_COUNTS[n]:
        print(f"警告: 生成的 {n} 连块数量与已知值不符 "
              f"({len(current_polyominoes)} vs {KNOWN_COUNTS[n]})")
    else:
        print(f"成功生成 {n} 连块，共 {len(current_polyominoes)} 种")
    
    # 保存到缓存
    with open(cache_file, "wb") as f:
        pickle.dump(current_polyominoes, f)
    
    return current_polyominoes

def polyomino_to_hash_string(poly):
    """将连块转换为#字符表示的字符串"""
    if not poly:
        return ""
    
    # 确定边界
    xs = [x for x, y in poly]
    ys = [y for x, y in poly]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    
    # 创建网格并填充#字符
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
    """创建连块的蓝色方块图片（5x5像素）"""
    if not poly:
        return
    
    # 确定边界
    xs = [x for x, y in poly]
    ys = [y for x, y in poly]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    
    # 计算图像尺寸（5x5像素/格子）
    width = (max_x - min_x + 1) * CELL_SIZE
    height = (max_y - min_y + 1) * CELL_SIZE
    
    # 创建图像
    image = Image.new("RGB", (width, height), BACKGROUND_COLOR)
    draw = ImageDraw.Draw(image)
    
    # 绘制每个格子（5x5像素的蓝色方块）
    for (x, y) in poly:
        # 计算在图像中的位置
        img_x = (x - min_x) * CELL_SIZE
        img_y = (y - min_y) * CELL_SIZE
        
        # 绘制蓝色方块（带边框）
        draw.rectangle(
            [img_x, img_y, img_x + CELL_SIZE - 1, img_y + CELL_SIZE - 1],
            fill=BLUE_COLOR,
            outline=BORDER_COLOR,
            width=1
        )
    
    # 保存图像
    image.save(output_path)

def export_to_files_and_images(polyominoes, n, output_dir="./polyomino_output"):
    """间隔采样生成200个连块的图片和单独文本，总文本包含全部连块"""
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # 排序连块以便均匀采样
    sorted_polyominoes = sorted(polyominoes)
    total = len(sorted_polyominoes)
    
    # 生成包含所有连块的总文本文件（如all_14_ominoes.txt）
    all_filename = os.path.join(output_dir, f"all_{n}_ominoes.txt")
    with open(all_filename, "w", encoding="utf-8") as f:
        f.write(f"{n}连块总共有 {total} 种，以下是全部连块:\n\n")
        for i, poly in enumerate(sorted_polyominoes):
            f.write(f"第 {i+1} 种:\n")
            f.write(polyomino_to_hash_string(set(poly)) + "\n\n")
    
    print(f"已将所有{ n }连块的#字符表示输出到 {all_filename}")
    
    # 计算采样间隔（每隔NUM(N)/200取一个）
    if total <= SAMPLE_COUNT:
        # 如果总数小于等于200，则全部采样
        sample_indices = list(range(total))
        interval = 1
    else:
        interval = total / SAMPLE_COUNT
        sample_indices = [int(i * interval) for i in range(SAMPLE_COUNT)]
        # 确保最后一个元素是最后一个连块
        sample_indices[-1] = total - 1
    
    print(f"将从{total}个连块中均匀采样{len(sample_indices)}个（间隔约{interval:.1f}）")
    
    # 创建单独文本文件目录
    texts_dir = os.path.join(output_dir, f"{n}_ominoes_texts")
    os.makedirs(texts_dir, exist_ok=True)
    
    # 创建图片目录
    images_dir = os.path.join(output_dir, f"{n}_ominoes_images")
    os.makedirs(images_dir, exist_ok=True)
    
    # 处理采样的连块
    for idx, sample_idx in enumerate(sample_indices):
        poly = sorted_polyominoes[sample_idx]
        # 生成单独文本文件（文件名包含原始索引）
        text_path = os.path.join(texts_dir, f"{n}_omino_{sample_idx+1}.txt")
        with open(text_path, "w", encoding="utf-8") as f:
            f.write(f"{n}连块 第 {sample_idx+1} 种:\n")
            f.write(polyomino_to_hash_string(set(poly)) + "\n")
        
        # 生成图片文件（文件名包含原始索引）
        image_path = os.path.join(images_dir, f"{n}_omino_{sample_idx+1}.png")
        create_polyomino_image(set(poly), image_path)
        
        # 显示进度
        if (idx + 1) % 20 == 0:
            print(f"已生成 {idx+1}/{len(sample_indices)} 个采样连块的文件和图片", end="\r")
    
    print(f"\n已将{len(sample_indices)}个采样连块的单独文本输出到 {texts_dir} 目录")
    print(f"已将{len(sample_indices)}个采样连块的图片输出到 {images_dir} 目录")

if __name__ == "__main__":
    # 检查是否安装了PIL库
    try:
        import PIL
    except ImportError:
        print("请先安装PIL库：pip install pillow")
        sys.exit(1)
    
    if len(sys.argv) != 2:
        print("用法: python polyomino_spaced_exporter.py <n>")
        print("示例: python polyomino_spaced_exporter.py 14")
        sys.exit(1)
    
    try:
        n = int(sys.argv[1])
        if n < 1 or n > 16:
            raise ValueError
    except ValueError:
        print("请输入1到16之间的正整数n")
        sys.exit(1)
    
    # 对于较大的n，给出警告
    if n > 10:
        print(f"警告: 处理 {n} 连块可能需要大量时间和内存")
        print(f"已知 {n} 连块的数量为: {KNOWN_COUNTS.get(n, '未知')}")
        print(f"生成完整总文本文件可能需要较大磁盘空间")
        confirm = input("是否继续? (y/n) ")
        if confirm.lower() != 'y':
            sys.exit(0)
    
    # 生成连块
    polyominoes = generate_polyominoes(n)
    print(f"共找到 {len(polyominoes)} 种不同的 {n} 连块")
    
    # 导出文件和图片
    export_to_files_and_images(polyominoes, n)
