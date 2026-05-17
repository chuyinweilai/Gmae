from PIL import Image, ImageEnhance, ImageFilter, ImageOps
import os

# Load original image
img = Image.open('assets/img/家具.jpg')
w, h = img.size

# Load detected locations
import json
with open('assets/img/crops2/locations.json') as f:
    locations = json.load(f)

print(f"Enhancing {len(locations)} crops...")

enhanced_dir = 'assets/img/enhanced'
os.makedirs(enhanced_dir, exist_ok=True)

for i, loc in enumerate(locations):
    px_x = int(loc['x_percent'] / 100 * w)
    px_y = int(loc['y_percent'] / 100 * h)
    
    # Crop with padding
    pad = 80
    x1 = max(0, px_x - pad)
    y1 = max(0, px_y - pad)
    x2 = min(w, px_x + pad)
    y2 = min(h, px_y + pad)
    
    crop = img.crop((x1, y1, x2, y2))
    
    # Enhance: increase contrast and sharpness
    # 1. Convert to grayscale
    gray = crop.convert('L')
    
    # 2. Increase contrast
    enhancer = ImageEnhance.Contrast(gray)
    high_contrast = enhancer.enhance(3.0)
    
    # 3. Apply threshold to isolate bright text
    threshold = 160
    pixels = high_contrast.load()
    bw = Image.new('L', high_contrast.size)
    bw_pixels = bw.load()
    for y in range(high_contrast.size[1]):
        for x in range(high_contrast.size[0]):
            bw_pixels[x, y] = 255 if pixels[x, y] > threshold else 0
    
    # 4. Scale up 3x
    bw_scaled = bw.resize((bw.width * 3, bw.height * 3), Image.NEAREST)
    
    # 5. Add red label
    from PIL import ImageDraw
    draw = ImageDraw.Draw(bw_scaled)
    draw.rectangle([0, 0, 60, 30], fill='red')
    draw.text((5, 5), str(i+1), fill='white')
    
    bw_scaled.save(f'{enhanced_dir}/{i+1:03d}.png')

# Create contact sheet of enhanced crops
crops_list = []
for i in range(len(locations)):
    crop = Image.open(f'{enhanced_dir}/{i+1:03d}.png')
    crops_list.append(crop)

cols = 6
cell_size = crops_list[0].size[0]  # should be 480
rows_count = (len(crops_list) + cols - 1) // cols
sheet = Image.new('L', (cols * cell_size, rows_count * cell_size), 0)

for i, crop in enumerate(crops_list):
    col = i % cols
    row = i // cols
    sheet.paste(crop, (col * cell_size, row * cell_size))

sheet.save(f'{enhanced_dir}/enhanced_sheet.png')
print(f"Created enhanced contact sheet: {sheet.size}")
print(f"Saved to {enhanced_dir}/")
