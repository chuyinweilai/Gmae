from PIL import Image, ImageDraw, ImageFont
import json

# Load original image
img = Image.open('assets/img/家具.jpg').copy()
draw = ImageDraw.Draw(img)

# Load detected locations
with open('assets/img/crops2/locations.json') as f:
    locations = json.load(f)

w, h = img.size

# Draw numbered markers at each detected position
for i, loc in enumerate(locations):
    px_x = int(loc['x_percent'] / 100 * w)
    px_y = int(loc['y_percent'] / 100 * h)
    
    # Draw red circle with white border
    r = 20
    draw.ellipse([px_x-r, px_y-r, px_x+r, px_y+r], fill='red', outline='white', width=2)
    
    # Draw number
    num = str(i + 1)
    # Center the text
    tw = len(num) * 8
    draw.text((px_x - tw//2, px_y - 6), num, fill='white')

# Save the annotated map
img.save('assets/img/annotated_full.png', quality=95)
print(f"Saved annotated_full.png ({w}x{h})")

# Create 4 quadrants for easier viewing
for qi, (name, box) in enumerate([
    ('Q1', (0, 0, w//2, h//2)),
    ('Q2', (w//2, 0, w, h//2)),
    ('Q3', (0, h//2, w//2, h)),
    ('Q4', (w//2, h//2, w, h)),
]):
    crop = img.crop(box)
    crop.save(f'assets/img/annotated_{name}.png', quality=95)
    print(f"Saved annotated_{name}.png ({crop.size[0]}x{crop.size[1]})")
