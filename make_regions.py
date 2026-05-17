from PIL import Image
import json, os

img = Image.open('assets/img/家具.jpg')
w, h = img.size

with open('assets/img/crops2/locations.json') as f:
    locations = json.load(f)

# Group locations into regions for batch analysis
# Top region: y < 33%
# Middle region: 33% < y < 66%
# Bottom region: y > 66%

regions = {
    'top': [],
    'mid': [],
    'bot': []
}

for i, loc in enumerate(locations):
    if loc['y_percent'] < 33:
        regions['top'].append((i, loc))
    elif loc['y_percent'] < 66:
        regions['mid'].append((i, loc))
    else:
        regions['bot'].append((i, loc))

print(f"Top: {len(regions['top'])} markers")
print(f"Mid: {len(regions['mid'])} markers")
print(f"Bot: {len(regions['bot'])} markers")

# Create zoomed sections for each region
for region_name, items in regions.items():
    if not items:
        continue
    
    # Find bounding box
    min_x = min(loc['x_percent'] for _, loc in items) - 5
    max_x = max(loc['x_percent'] for _, loc in items) + 5
    min_y = min(loc['y_percent'] for _, loc in items) - 5
    max_y = max(loc['y_percent'] for _, loc in items) + 5
    
    # Convert to pixels
    px_x1 = int(min_x / 100 * w)
    px_y1 = int(min_y / 100 * h)
    px_x2 = int(max_x / 100 * w)
    px_y2 = int(max_y / 100 * h)
    
    # Crop
    crop = img.crop((px_x1, px_y1, px_x2, px_y2))
    crop.save(f'assets/img/region_{region_name}.png')
    print(f"Saved region_{region_name}.png: {crop.size}")
    
    # Print marker info for this region
    for idx, loc in items:
        local_x = (loc['x_percent'] - min_x) / (max_x - min_x) * 100
        local_y = (loc['y_percent'] - min_y) / (max_y - min_y) * 100
        print(f"  [{idx+1:2d}] x={loc['x_percent']:5.1f}% y={loc['y_percent']:5.1}% (local: {local_x:.0f}%, {local_y:.0f}%)")
