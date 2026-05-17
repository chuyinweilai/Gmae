from PIL import Image, ImageDraw, ImageFont
import json, os

img = Image.open('assets/img/家具.jpg')
w, h = img.size

# Load detected locations
with open('assets/img/crops2/locations.json') as f:
    locations = json.load(f)

print(f"Total locations: {len(locations)}")

# Create larger, clearer crops for each location
crops_dir = 'assets/img/crops3'
os.makedirs(crops_dir, exist_ok=True)

# Also create a combined contact sheet for efficient analysis
rows = []
for i, loc in enumerate(locations):
    px_x = int(loc['x_percent'] / 100 * w)
    px_y = int(loc['y_percent'] / 100 * h)
    
    # Larger crop area: 200x200 pixels centered on the text
    crop_size = 150
    x1 = max(0, px_x - crop_size)
    y1 = max(0, px_y - crop_size)
    x2 = min(w, px_x + crop_size)
    y2 = min(h, px_y + crop_size)
    
    crop = img.crop((x1, y1, x2, y2))
    
    # Enlarge crop 2x for better readability
    crop = crop.resize((300, 300), Image.LANCZOS)
    
    # Add label
    draw = ImageDraw.Draw(crop)
    draw.rectangle([0, 0, 30, 20], fill='red')
    draw.text((2, 2), str(i+1), fill='white')
    
    crop.save(f'{crops_dir}/{i+1:03d}.png')
    rows.append(crop)

# Create contact sheet: 6 columns
cols = 6
sheet_w = cols * 300
sheet_h = ((len(rows) + cols - 1) // cols) * 300
sheet = Image.new('RGB', (sheet_w, sheet_h), (0, 0, 0))

for i, crop in enumerate(rows):
    col = i % cols
    row = i // cols
    sheet.paste(crop, (col * 300, row * 300))

sheet.save(f'{crops_dir}/contact_sheet.png')
print(f"Created contact sheet: {sheet_w}x{sheet_h} with {len(rows)} crops")
print(f"Saved individual crops to {crops_dir}/")
