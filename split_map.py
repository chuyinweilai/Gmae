from PIL import Image
import os

img = Image.open('assets/img/家具.jpg')
w, h = img.size
print(f"Image: {w}x{h}")

# Split into 6 sections: 3 rows x 2 columns
sections = [
    ('top_left', (0, 0, w//2, h//3)),
    ('top_right', (w//2, 0, w, h//3)),
    ('mid_left', (0, h//3, w//2, 2*h//3)),
    ('mid_right', (w//2, h//3, w, 2*h//3)),
    ('bot_left', (0, 2*h//3, w//2, h)),
    ('bot_right', (w//2, 2*h//3, w, h)),
]

out_dir = 'assets/img/sections'
os.makedirs(out_dir, exist_ok=True)

for name, box in sections:
    crop = img.crop(box)
    crop.save(f'{out_dir}/{name}.png')
    print(f"Saved {name}: {box} -> {crop.size}")

print("Done splitting map into 6 sections")
