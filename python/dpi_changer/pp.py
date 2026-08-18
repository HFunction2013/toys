#!/usr/bin/env python3
"""
图片多分辨率批量生成工具
功能：将一张输入图片自动转换为多种指定尺寸的输出图片
"""

import os
import argparse
from PIL import Image
import sys

class ImageResizer:
    def __init__(self, resize_algorithm=Image.LANCZOS):
        """
        初始化图片处理器
        Args:
            resize_algorithm: 缩放算法，默认为LANCZOS（高质量）
        """
        self.resize_algorithm = resize_algorithm
        self.supported_formats = {'.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.webp'}
    
    def check_image_file(self, file_path):
        """检查图片文件是否存在且格式支持"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"错误：输入文件 '{file_path}' 不存在")
        
        _, ext = os.path.splitext(file_path)
        if ext.lower() not in self.supported_formats:
            raise ValueError(f"错误：不支持的图片格式 '{ext}'，支持格式: {', '.join(self.supported_formats)}")
        
        return True
    
    def resize_single_image(self, input_path, output_path, target_size, keep_aspect_ratio=True, fill_background=None):
        """
        调整单张图片尺寸
        Args:
            input_path: 输入图片路径
            output_path: 输出图片路径
            target_size: 目标尺寸 (width, height)
            keep_aspect_ratio: 是否保持宽高比
            fill_background: 填充背景色，如 (255, 255, 255) 为白色，None为透明
        """
        try:
            with Image.open(input_path) as img:
                original_size = img.size
                print(f"原始尺寸: {original_size} -> 目标尺寸: {target_size}")
                
                if keep_aspect_ratio:
                    # 计算等比例缩放后的尺寸
                    width, height = target_size
                    original_width, original_height = original_size
                    
                    # 计算缩放比例
                    width_ratio = width / original_width
                    height_ratio = height / original_height
                    ratio = min(width_ratio, height_ratio)
                    
                    new_width = int(original_width * ratio)
                    new_height = int(original_height * ratio)
                    
                    # 缩放图片
                    resized_img = img.resize((new_width, new_height), self.resize_algorithm)
                    
                    # 如果需要填充背景
                    if fill_background is not None or new_width != width or new_height != height:
                        if fill_background is None:
                            # 透明背景
                            background = Image.new('RGBA', (width, height), (0, 0, 0, 0))
                        else:
                            # 指定颜色背景
                            background = Image.new('RGB', (width, height), fill_background)
                        
                        # 计算粘贴位置（居中）
                        x_offset = (width - new_width) // 2
                        y_offset = (height - new_height) // 2
                        
                        # 如果是RGBA模式且背景是RGB，需要转换
                        if resized_img.mode == 'RGBA' and background.mode == 'RGB':
                            resized_img_rgb = Image.new('RGB', resized_img.size, fill_background or (255, 255, 255))
                            resized_img_rgb.paste(resized_img, mask=resized_img.split()[3])
                            resized_img = resized_img_rgb
                        
                        background.paste(resized_img, (x_offset, y_offset))
                        final_img = background
                    else:
                        final_img = resized_img
                else:
                    # 直接拉伸到目标尺寸
                    final_img = img.resize(target_size, self.resize_algorithm)
                
                # 确保输出目录存在
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                
                # 保存图片
                final_img.save(output_path)
                print(f"✓ 已生成: {output_path}")
                return True
                
        except Exception as e:
            print(f"✗ 处理图片时出错: {e}")
            return False
    
    def batch_resize(self, input_path, output_dir, sizes, prefix="", suffix="", keep_aspect_ratio=True, fill_background=None):
        """
        批量调整图片尺寸
        Args:
            input_path: 输入图片路径
            output_dir: 输出目录
            sizes: 尺寸列表，如 [(100, 100), (200, 200), (300, 300)]
            prefix: 输出文件名前缀
            suffix: 输出文件名后缀
            keep_aspect_ratio: 是否保持宽高比
            fill_background: 填充背景色
        """
        # 检查输入文件
        self.check_image_file(input_path)
        
        # 获取文件名（不含扩展名）
        filename = os.path.splitext(os.path.basename(input_path))[0]
        file_ext = os.path.splitext(input_path)[1].lower()
        
        # 确保输出目录存在
        os.makedirs(output_dir, exist_ok=True)
        
        print(f"开始处理图片: {input_path}")
        print(f"输出目录: {output_dir}")
        print(f"目标尺寸: {sizes}")
        print("-" * 50)
        
        success_count = 0
        failed_count = 0
        
        for i, size in enumerate(sizes):
            # 构建输出文件名
            size_suffix = f"_{size[0]}x{size[1]}"
            output_filename = f"{prefix}{filename}{suffix}{size_suffix}{file_ext}"
            output_path = os.path.join(output_dir, output_filename)
            
            # 调整图片尺寸
            if self.resize_single_image(input_path, output_path, size, keep_aspect_ratio, fill_background):
                success_count += 1
            else:
                failed_count += 1
        
        print("-" * 50)
        print(f"处理完成！成功: {success_count}, 失败: {failed_count}")
        
        return success_count, failed_count

def main():
    parser = argparse.ArgumentParser(description='图片多分辨率批量生成工具')
    parser.add_argument('input', help='输入图片路径')
    parser.add_argument('-o', '--output', default='output', help='输出目录 (默认: output)')
    parser.add_argument('-s', '--sizes', nargs='+', required=True, 
                       help='目标尺寸列表，格式: 宽x高 如: 100x100 200x200 300x300')
    parser.add_argument('--prefix', default='', help='输出文件名前缀')
    parser.add_argument('--suffix', default='', help='输出文件名后缀')
    parser.add_argument('--no-keep-ratio', action='store_true', 
                       help='不保持宽高比，直接拉伸图片')
    parser.add_argument('--background', nargs=3, type=int, 
                       help='填充背景色 RGB值，如: 255 255 255 (白色)')
    
    args = parser.parse_args()
    
    # 解析尺寸参数
    sizes = []
    for size_str in args.sizes:
        try:
            width, height = map(int, size_str.split('x'))
            sizes.append((width, height))
        except ValueError:
            print(f"错误: 无效的尺寸格式 '{size_str}'，请使用 宽x高 格式，如: 100x100")
            sys.exit(1)
    
    # 创建处理器实例
    resizer = ImageResizer()
    
    try:
        # 执行批量处理
        success, failed = resizer.batch_resize(
            input_path=args.input,
            output_dir=args.output,
            sizes=sizes,
            prefix=args.prefix,
            suffix=args.suffix,
            keep_aspect_ratio=not args.no_keep_ratio,
            fill_background=tuple(args.background) if args.background else None
        )
        
        if failed > 0:
            sys.exit(1)
            
    except Exception as e:
        print(f"程序执行出错: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
