from PIL import Image

sheet = Image.open('assets/img/enhanced/enhanced_sheet.png')
w, h = sheet.size
print(f"Sheet: {w}x{h}")

# Split into parts of 12 crops each (2 rows of 6)
# Each cell is 480px
cell = 480
cols = 6

# Part 1: crops 1-12 (rows 0-1)
# Part 2: crops 13-24 (rows 2-3)
# Part 3: crops 25-36 (rows 4-5)
# Part 4: crops 37-48 (rows 6-7)
# Part 5: crops 49-58 (rows 8-9, partial)

parts = [
    ('ep1', (0, 0, cols*cell, 2*cell)),        # 1-12
    ('ep2', (0, 2*cell, cols*cell, 4*cell)),    # 13-24
    ('ep3', (0, 4*cell, cols*cell, 6*cell)),    # 25-36
    ('ep4', (0, 6*cell, cols*cell, 8*cell)),    # 37-48
    ('ep5', (0, 8*cell, cols*cell, 10*cell)),   # 49-58 (with extra empty space)
]

for name, box in parts:
    crop = sheet.crop(box)
    crop.save(f'assets/img/enhanced/{name}.png')
    print(f"Saved {name}: {crop.size}")
