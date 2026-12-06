import javax.imageio.ImageIO;
import java.awt.*;
import java.awt.image.BufferedImage;
import java.io.File;
import java.io.IOException;
import java.util.Arrays;
import java.util.List;

public class ImagePixelator {
    
    // 定义不同的分辨率级别
    private static final List<Integer> RESOLUTIONS = Arrays.asList(1, 2, 4, 8, 16, 32, 64, 128, 256);
    
    public static void main(String[] args) {
        // 获取当前目录
        File currentDir = new File(".");
        
        // 支持的图片格式
        String[] imageExtensions = {".jpg", ".jpeg", ".png", ".bmp", ".gif"};
        
        // 遍历当前目录下的所有文件
        File[] files = currentDir.listFiles();
        if (files != null) {
            for (File file : files) {
                if (isImageFile(file, imageExtensions)) {
                    try {
                        processImage(file);
                    } catch (IOException e) {
                        System.err.println("处理图片 " + file.getName() + " 时出错: " + e.getMessage());
                    }
                }
            }
        }
    }
    
    /**
     * 检查文件是否为图片文件
     */
    private static boolean isImageFile(File file, String[] extensions) {
        if (!file.isFile()) {
            return false;
        }
        
        String fileName = file.getName().toLowerCase();
        for (String ext : extensions) {
            if (fileName.endsWith(ext)) {
                return true;
            }
        }
        return false;
    }
    
    /**
     * 处理单张图片
     */
    private static void processImage(File originalFile) throws IOException {
        // 读取原始图片
        BufferedImage originalImage = ImageIO.read(originalFile);
        if (originalImage == null) {
            return;
        }
        
        String baseName = getBaseName(originalFile.getName());
        int originalWidth = originalImage.getWidth();
        int originalHeight = originalImage.getHeight();
        
        System.out.println("处理图片: " + originalFile.getName() + 
                          " (大小: " + originalWidth + "x" + originalHeight + ")");
        
        // 为每个分辨率级别生成像素化图片
        for (int resolution : RESOLUTIONS) {
            // 确保分辨率不大于原图尺寸
            int blockSize = Math.min(originalWidth, originalHeight) / resolution;
            if (blockSize < 1) blockSize = 1;
            
            // 创建像素化后的图片
            BufferedImage pixelatedImage = pixelateImage(originalImage, blockSize);
            
            // 生成输出文件名
            String outputName = String.format("%s_%dpx.jpg", baseName, resolution);
            File outputFile = new File(originalFile.getParent(), outputName);
            
            // 保存为JPG格式
            ImageIO.write(pixelatedImage, "jpg", outputFile);
            
            System.out.println("  生成: " + outputName + " (块大小: " + blockSize + "px)");
        }
    }
    
    /**
     * 获取文件名（不含扩展名）
     */
    private static String getBaseName(String fileName) {
        int dotIndex = fileName.lastIndexOf('.');
        if (dotIndex > 0) {
            return fileName.substring(0, dotIndex);
        }
        return fileName;
    }
    
    /**
     * 对图片进行像素化处理
     */
    private static BufferedImage pixelateImage(BufferedImage originalImage, int blockSize) {
        int width = originalImage.getWidth();
        int height = originalImage.getHeight();
        
        // 创建相同大小的输出图片
        BufferedImage pixelatedImage = new BufferedImage(
            width, height, BufferedImage.TYPE_INT_RGB);
        
        // 使用Graphics2D进行绘制，开启抗锯齿
        Graphics2D g2d = pixelatedImage.createGraphics();
        g2d.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_OFF);
        g2d.setRenderingHint(RenderingHints.KEY_INTERPOLATION, RenderingHints.VALUE_INTERPOLATION_NEAREST_NEIGHBOR);
        
        // 计算块的数量
        int blocksX = (int) Math.ceil((double) width / blockSize);
        int blocksY = (int) Math.ceil((double) height / blockSize);
        
        // 遍历每个块
        for (int y = 0; y < blocksY; y++) {
            for (int x = 0; x < blocksX; x++) {
                // 计算当前块的边界
                int blockStartX = x * blockSize;
                int blockStartY = y * blockSize;
                int blockEndX = Math.min(blockStartX + blockSize, width);
                int blockEndY = Math.min(blockStartY + blockSize, height);
                
                // 计算块的平均颜色
                Color avgColor = calculateAverageColor(originalImage, 
                    blockStartX, blockStartY, blockEndX, blockEndY);
                
                // 用平均颜色填充整个块
                g2d.setColor(avgColor);
                g2d.fillRect(blockStartX, blockStartY, 
                    blockEndX - blockStartX, blockEndY - blockStartY);
            }
        }
        
        g2d.dispose();
        return pixelatedImage;
    }
    
    /**
     * 计算矩形区域的平均颜色
     */
    private static Color calculateAverageColor(BufferedImage image, 
                                              int startX, int startY, 
                                              int endX, int endY) {
        long totalRed = 0, totalGreen = 0, totalBlue = 0;
        int pixelCount = 0;
        
        for (int y = startY; y < endY; y++) {
            for (int x = startX; x < endX; x++) {
                int rgb = image.getRGB(x, y);
                
                // 从ARGB中提取RGB分量
                int red = (rgb >> 16) & 0xFF;
                int green = (rgb >> 8) & 0xFF;
                int blue = rgb & 0xFF;
                
                totalRed += red;
                totalGreen += green;
                totalBlue += blue;
                pixelCount++;
            }
        }
        
        if (pixelCount == 0) {
            return Color.BLACK;
        }
        
        int avgRed = (int) (totalRed / pixelCount);
        int avgGreen = (int) (totalGreen / pixelCount);
        int avgBlue = (int) (totalBlue / pixelCount);
        
        return new Color(avgRed, avgGreen, avgBlue);
    }
}