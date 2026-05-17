from PIL import Image, ImageFilter
import os

# 输入和输出路径
input_path = r"D:\Mods\MySelf\NTE\assets\img\map Point.png"
output_path = r"D:\Mods\MySelf\NTE\frame\public\assets\map-base.png"

# 打开图片
img = Image.open(input_path)
print(f"原始尺寸: {img.size}")

# 目标尺寸 (放大到 6x，约 7200x6834)
target_width = 7200
target_height = int(img.height * (target_width / img.width))
print(f"目标尺寸: {target_width}x{target_height}")

# 使用 LANCZOS 高质量重采样放大
img_resized = img.resize((target_width, target_height), Image.LANCZOS)

# 轻微锐化以增强细节
img_sharpened = img_resized.filter(ImageFilter.SHARPEN)

# 确保输出目录存在
os.makedirs(os.path.dirname(output_path), exist_ok=True)

# 保存
img_sharpened.save(output_path, "PNG", optimize=True)
print(f"Saved to: {output_path}")

# 检查文件大小
file_size = os.path.getsize(output_path)
print(f"文件大小: {file_size / 1024 / 1024:.2f} MB")
