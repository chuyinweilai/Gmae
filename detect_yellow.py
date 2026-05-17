import json
from PIL import Image
import numpy as np
import os

img = Image.open('assets/img/家具.jpg')
arr = np.array(img)
print(f"Image shape: {arr.shape}")
h, w = arr.shape[:2]

# Yellow text detection: R > 180, G > 140, B < 100
yellow_mask = (arr[:,:,0] > 180) & (arr[:,:,1] > 140) & (arr[:,:,2] < 100) & \
              (arr[:,:,0] > arr[:,:,2] + 50)

yellow_count = int(yellow_mask.sum())
print(f"Yellow pixels: {yellow_count}")

# Grid-based clustering
grid_size = 120
grid_h = h // grid_size + 1
grid_w = w // grid_size + 1
grid = np.zeros((grid_h, grid_w), dtype=int)

# Vectorized grid assignment
ys, xs = np.where(yellow_mask)
gys = ys // grid_size
gxs = xs // grid_size
for gy, gx in zip(gys, gxs):
    grid[gy, gx] += 1

# Find cells with yellow text
threshold = 10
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

print(f"\nFound {len(text_cells)} cells with yellow text")

# Merge nearby cells (within 3 grid cells)
clusters = []
used = set()

for i, cell in enumerate(text_cells):
    if i in used:
        continue
    cluster = [cell]
    used.add(i)
    # BFS to find connected cells
    queue = [cell]
    while queue:
        current = queue.pop(0)
        for j, other in enumerate(text_cells):
            if j in used:
                continue
            if abs(current['gx'] - other['gx']) <= 3 and abs(current['gy'] - other['gy']) <= 1:
                cluster.append(other)
                used.add(j)
                queue.append(other)
    clusters.append(cluster)

print(f"Merged into {len(clusters)} clusters")

# Calculate center of each cluster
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

print(f"\nDetected {len(results)} text location clusters:")
for i, r in enumerate(results):
    print(f"  [{i+1:2d}] x={r['x_percent']:5.1f}% y={r['y_percent']:5.1f}% px={r['pixel_count']}")

# Save crops for each detected text location
crops_dir = 'assets/img/crops'
os.makedirs(crops_dir, exist_ok=True)

for i, r in enumerate(results):
    px_x = int(r['x_percent'] / 100 * w)
    px_y = int(r['y_percent'] / 100 * h)
    crop_size = 100
    x1 = max(0, px_x - crop_size)
    y1 = max(0, px_y - crop_size)
    x2 = min(w, px_x + crop_size)
    y2 = min(h, px_y + crop_size)
    crop = img.crop((x1, y1, x2, y2))
    crop.save(f'{crops_dir}/crop_{i:03d}.png')

print(f"\nSaved {len(results)} crops to {crops_dir}")

# Also save as JSON for later use
with open(f'{crops_dir}/locations.json', 'w') as f:
    json.dump(results, f, indent=2, ensure_ascii=False)
