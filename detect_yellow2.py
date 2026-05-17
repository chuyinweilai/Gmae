import json
from PIL import Image
import numpy as np
import os

img = Image.open('assets/img/家具.jpg')
arr = np.array(img)
h, w = arr.shape[:2]
print(f"Image: {w}x{h}")

# More precise yellow text detection
# Game text is typically bright yellow/white on darker background
yellow_mask = (arr[:,:,0] > 200) & (arr[:,:,1] > 180) & (arr[:,:,2] < 120) & \
              (arr[:,:,0].astype(int) - arr[:,:,2].astype(int) > 80)

# Also try a broader yellow range
yellow_mask2 = (arr[:,:,0] > 160) & (arr[:,:,1] > 130) & (arr[:,:,2] < 80) & \
               (arr[:,:,0].astype(int) - arr[:,:,2].astype(int) > 60)

combined = yellow_mask | yellow_mask2
print(f"Yellow pixels (strict): {yellow_mask.sum()}")
print(f"Yellow pixels (broad): {combined.sum()}")

# Use smaller grid for better separation
grid_size = 80  # 90x90 grid
ys, xs = np.where(combined)
print(f"Total yellow pixels: {len(ys)}")

# Grid-based
grid_h_count = h // grid_size + 1
grid_w_count = w // grid_size + 1
grid = np.zeros((grid_h_count, grid_w_count), dtype=int)

for y_val, x_val in zip(ys, xs):
    gy, gx = y_val // grid_size, x_val // grid_size
    grid[gy, gx] += 1

# Print grid heatmap
print(f"\nGrid ({grid_w_count}x{grid_h_count}) with grid_size={grid_size}:")
print("Y-axis: top(y=0) to bottom(y=100%)")

# Find cells with text (threshold tuned)
threshold = 8
text_cells = []
for gy in range(grid.shape[0]):
    for gx in range(grid.shape[1]):
        if grid[gy, gx] > threshold:
            center_x = (gx * grid_size + grid_size // 2) / w * 100
            center_y = (gy * grid_size + grid_size // 2) / h * 100
            text_cells.append({
                'gx': int(gx), 'gy': int(gy),
                'pixels': int(grid[gy, gx]),
                'x_percent': round(center_x, 1),
                'y_percent': round(center_y, 1)
            })

print(f"\nFound {len(text_cells)} cells with text")

# Less aggressive merging: only merge cells within 2 grid cells of each other
clusters = []
used = set()

for i, cell in enumerate(text_cells):
    if i in used:
        continue
    cluster = [cell]
    used.add(i)
    queue = [cell]
    while queue:
        current = queue.pop(0)
        for j, other in enumerate(text_cells):
            if j in used:
                continue
            # Merge only if very close (within 2 cells horizontally, 1 vertically)
            if abs(current['gx'] - other['gx']) <= 2 and abs(current['gy'] - other['gy']) <= 1:
                cluster.append(other)
                used.add(j)
                queue.append(other)
    clusters.append(cluster)

print(f"Clusters after merge: {len(clusters)}")

# Calculate centers
results = []
for cluster in clusters:
    total_pixels = sum(c['pixels'] for c in cluster)
    avg_x = sum(c['x_percent'] * c['pixels'] for c in cluster) / total_pixels
    avg_y = sum(c['y_percent'] * c['pixels'] for c in cluster) / total_pixels
    results.append({
        'x_percent': round(avg_x, 1),
        'y_percent': round(avg_y, 1),
        'pixel_count': total_pixels,
        'cell_count': len(cluster)
    })

results.sort(key=lambda r: (r['y_percent'], r['x_percent']))

print(f"\n{len(results)} text locations:")
for i, r in enumerate(results):
    print(f"  [{i+1:2d}] x={r['x_percent']:5.1f}% y={r['y_percent']:5.1f}% px={r['pixel_count']:5d}")

# Save crops
crops_dir = 'assets/img/crops2'
os.makedirs(crops_dir, exist_ok=True)

for i, r in enumerate(results):
    px_x = int(r['x_percent'] / 100 * w)
    px_y = int(r['y_percent'] / 100 * h)
    crop_size = 80
    x1 = max(0, px_x - crop_size)
    y1 = max(0, px_y - crop_size)
    x2 = min(w, px_x + crop_size)
    y2 = min(h, px_y + crop_size)
    crop = img.crop((x1, y1, x2, y2))
    crop.save(f'{crops_dir}/crop_{i:03d}.png')

# Also save a full map with grid overlay for reference
overlay = img.copy()
from PIL import ImageDraw
draw = ImageDraw.Draw(overlay)
# Draw grid lines
for gx in range(0, w, grid_size):
    draw.line([(gx, 0), (gx, h)], fill=(0, 255, 0, 128), width=1)
for gy in range(0, h, grid_size):
    draw.line([(0, gy), (w, gy)], fill=(0, 255, 0, 128), width=1)

# Mark each cluster center with a red dot and number
for i, r in enumerate(results):
    px_x = int(r['x_percent'] / 100 * w)
    px_y = int(r['y_percent'] / 100 * h)
    draw.ellipse([px_x-10, px_y-10, px_x+10, px_y+10], fill='red')
    draw.text((px_x+12, px_y-8), str(i+1), fill='yellow')

overlay.save(f'{crops_dir}/annotated_map.png')
print(f"\nSaved annotated map and {len(results)} crops to {crops_dir}")

# Save JSON
with open(f'{crops_dir}/locations.json', 'w') as f:
    json.dump(results, f, indent=2, ensure_ascii=False)
