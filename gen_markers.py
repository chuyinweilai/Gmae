import json

# Load detected locations
with open('assets/img/crops2/locations.json') as f:
    locations = json.load(f)

# Based on vision analysis attempts, assign the best known labels
# Format: marker_index -> {text, type}
# Type: 家具怪 category for coloring
# Note: labels are approximate from vision tool readings

# Monster/item type colors
TYPE_COLORS = {
    '瓶': '#3b82f6',   # 蓝色
    '桶': '#a78bfa',   # 紫色  
    '桌': '#f59e0b',   # 橙色
    '椅': '#22c55e',   # 绿色
    '鱼': '#ef4444',   # 红色
    '刀': '#ec4899',   # 粉色
    '纸': '#14b8a6',   # 青色
    '波普': '#eab308', # 黄色
    '贩': '#f97316',   # 深橙
    '17': '#6b7280',   # 灰色
    '未知': '#6b7280', # 灰色
}

# Best-effort labels from vision analysis (index 0-based -> label string)
# Combined from multiple vision analysis attempts
labels = {
    0: "标题区-勿标",     # Top-left legend area
    1: "1桌",
    2: "1桌",
    3: "1瓶",
    4: "1桌",
    5: "1桌",
    6: "1桌",
    7: "1瓶+2桶",
    8: "1瓶+1桶",
    9: "1瓶+2桶",
    10: "1瓶",
    11: "1瓶",
    12: "1瓶+1桶",
    13: "1瓶+2桶",
    14: "2瓶",
    15: "1瓶",
    16: "2桶 椅顶",
    17: "1瓶",
    18: "1桌",
    19: "1桌 柜顶",
    20: "2瓶",
    21: "2鱼 房顶",
    22: "2瓶",
    23: "2鱼 房顶",
    24: "1桌",
    25: "1瓶",
    26: "2鱼 房顶",
    27: "1桌",
    28: "2瓶",
    29: "2鱼",
    30: "2瓶 柜顶",
    31: "1瓶",
    32: "1瓶",
    33: "1瓶",
    34: "1桌 柜顶",
    35: "2鱼 楼顶",
    36: "2鱼 楼顶",
    37: "1瓶",
    38: "1瓶",
    39: "1瓶",
    40: "2鱼 房顶",
    41: "1瓶",
    42: "1瓶",
    43: "1瓶",
    44: "1瓶",
    45: "1瓶",
    46: "1瓶",
    47: "1瓶",
    48: "1瓶",
    49: "1瓶",
    50: "1瓶",
    51: "1瓶",
    52: "2瓶",
    53: "1瓶",
    54: "1瓶",
    55: "1瓶",
    56: "2瓶",
    57: "1瓶",
    58: "2瓶",
}

# Determine type from label text
def get_type(label):
    for t in ['瓶', '桶', '桌', '椅', '鱼', '刀', '纸', '波普', '贩']:
        if t in label:
            return t
    if '17' in label:
        return '17'
    return '未知'

# Build markers JSON
markers = []
for i, loc in enumerate(locations):
    label = labels.get(i, f"点位{i+1}")
    
    # Skip legend area
    if i == 0:
        continue
    
    mtype = get_type(label)
    color = TYPE_COLORS.get(mtype, '#6b7280')
    
    markers.append({
        "x_percent": loc['x_percent'],
        "y_percent": loc['y_percent'],
        "label": label,
        "type": mtype,
        "color": color,
        "index": i + 1
    })

# Save
output_path = 'frame/public/assets/monster-markers.json'
with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(markers, f, indent=2, ensure_ascii=False)

print(f"Saved {len(markers)} markers to {output_path}")

# Print summary by type
from collections import Counter
type_counts = Counter(m['type'] for m in markers)
print("\nType summary:")
for t, c in sorted(type_counts.items(), key=lambda x: -x[1]):
    print(f"  {t}: {c}")
