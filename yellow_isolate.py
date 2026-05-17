from PIL import Image, ImageEnhance, ImageOps
import json, os, numpy as np

img = Image.open('assets/img/家具.jpg')
arr = np.array(img)
w, h = img.size

with open('assets/img/crops2/locations.json') as f:
    locations = json.load(f)

print(f"Creating yellow-isolated crops for {len(locations)} locations...")

yellow_dir = 'assets/img/yellow_iso'
os.makedirs(yellow_dir, exist_ok=True)

for i, loc in enumerate(locations):
    px_x = int(loc['x_percent'] / 100 * w)
    px_y = int(loc['y_percent'] / 100 * h)
    
    pad = 70
    x1 = max(0, px_x - pad)
    y1 = max(0, px_y - pad)
    x2 = min(w, px_x + pad)
    y2 = min(h, px_y + pad)
    
    crop_arr = arr[y1:y2, x1:x2]
    
    # Create yellow mask: high R, medium-high G, low B
    yellow_mask = (crop_arr[:,:,0] > 180) & (crop_arr[:,:,1] > 130) & \
                  (crop_arr[:,:,2] < 100) & \
                  (crop_arr[:,:,0].astype(int) - crop_arr[:,:,2].astype(int) > 60)
    
    # Create output: white text on black background
    out = np.zeros((crop_arr.shape[0], crop_arr.shape[1]), dtype=np.uint8)
    out[yellow_mask] = 255
    
    result = Image.fromarray(out)
    
    # Scale up 4x
    result = result.resize((result.width * 4, result.height * 4), Image.NEAREST)
    
    # Add label
    from PIL import ImageDraw
    draw = ImageDraw.Draw(result)
    draw.rectangle([0, 0, 50, 28], fill='red')
    draw.text((5, 4), str(i+1), fill='white')
    
    result.save(f'{yellow_dir}/{i+1:03d}.png')

# Create contact sheet
crops_list = []
for i in range(len(locations)):
    crop = Image.open(f'{yellow_dir}/{i+1:03d}.png')
    crops_list.append(crop)

cols = 6
cell_w = crops_list[0].size[0]  # should be 560
cell_h = crops_list[0].size[1]  # should be 560
rows_count = (len(crops_list) + cols - 1) // cols
sheet = Image.new('L', (cols * cell_w, rows_count * cell_h), 0)

for i, crop in enumerate(crops_list):
    col = i % cols
    row = i // cols
    sheet.paste(crop, (col * cell_w, row * cell_h))

sheet.save(f'{yellow_dir}/yellow_sheet.png')

# Split into parts
part_size = 2  # 2 rows = 12 crops per part
for p in range(rows_count // part_size + 1):
    y_start = p * part_size * cell_h
    y_end = min((p + 1) * part_size * cell_h, sheet.size[1])
    if y_start >= y_end:
        break
    part = sheet.crop((0, y_start, sheet.size[0], y_end))
    part.save(f'{yellow_dir}/yp{p+1}.png')
    print(f"Saved yp{p+1}: {part.size} (crops {p*part_size*cols+1}-{min((p+1)*part_size*cols, len(locations))})")

print(f"Done! Sheet: {sheet.size}")
