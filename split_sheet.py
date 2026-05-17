from PIL import Image
import os

# Split contact sheet into smaller parts for vision analysis
sheet = Image.open('assets/img/crops3/contact_sheet.png')
w, h = sheet.size
print(f"Contact sheet: {w}x{h}")

# Split into 3 parts (rows of 6 crops each)
# Each row is 300px tall, 6 cols = 1800px wide
# Part 1: crops 1-18 (3 rows)
# Part 2: crops 19-36 (3 rows)  
# Part 3: crops 37-54 (3 rows)
# Part 4: crops 55-58 (1 row)

parts = [
    ('part1', (0, 0, 1800, 900)),     # crops 1-18
    ('part2', (0, 900, 1800, 1800)),   # crops 19-36
    ('part3', (0, 1800, 1800, 2700)),  # crops 37-54
    ('part4', (0, 2700, 1800, 3000)),  # crops 55-58
]

for name, box in parts:
    crop = sheet.crop(box)
    crop.save(f'assets/img/crops3/{name}.png')
    print(f"Saved {name}: {crop.size}")
