from PIL import Image, ImageDraw, ImageFont
import json

# Load original image
img = Image.open('assets/img/家具.jpg').copy()
draw = ImageDraw.Draw(img)

# Load detected locations
with open('assets/img/crops2/locations.json') as f:
    locations = json.load(f)

# Draw numbered markers at each detected position
w, h = img.size
for i, loc in enumerate(locations):
    px_x = int(loc['x_percent'] / 100 * w)
    px_y = int(loc['y_percent'] / 100 * h)
    
    # Draw red circle with white border
    r = 25
    draw.ellipse([px_x-r, px_y-r, px_x+r, px_y+r], fill='red', outline='white', width=3)
    
    # Draw number
    num = str(i + 1)
    if len(num) == 1:
        draw.text((px_x - 6, px_y - 8), num, fill='white')
    else:
        draw.text((px_x - 12, px_y - 8), num, fill='white')

# Save the annotated map
img.save('assets/img/annotated_full.png', quality=95)
print(f"Saved annotated map: {img.size}")
print(f"Total markers: {len(locations)}")

# Also save a zoomed version of the top area (where most markers are)
# Top half of the map
top = img.crop((0, 0, w, h//2))
top.save('assets/img/annotated_top.png', quality=95)

# Bottom half
bot = img.crop((0, h//2, w, h))
bot.save('assets/img/annotated_bottom.png', quality=95)

print("Saved top and bottom halves")
