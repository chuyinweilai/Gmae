# 异环互动地图 - 离线版

这是从 [nteguide.com](https://nteguide.com/zh/map/) 保存的《异环》游戏互动地图离线版本。

## 文件结构

```
wikiMap/
├── serve.py              # Python HTTP 服务器脚本
├── README.md             # 本说明文件
└── nteguide.com/         # 网站资源
    ├── zh/map/           # 地图页面
    ├── _next/            # Next.js 资源 (JS/CSS)
    ├── data/             # 地图数据
    │   ├── map-core.json
    │   └── map-markers-*.json
    └── images/           # 图片资源
        ├── maps/         # 地图底图
        └── map/icons/    # 标记图标
```

## 启动方法

### 方法 1: 使用 Python (推荐)

```bash
cd D:\Mods\MySelf\NTE\wikiMap
python serve.py
```

然后打开浏览器访问: http://localhost:8080/zh/map/

### 方法 2: 使用 Node.js

```bash
cd D:\Mods\MySelf\NTE\wikiMap
npx http-server nteguide.com -p 8080
```

### 方法 3: 使用 VS Code Live Server

1. 在 VS Code 中打开 `wikiMap` 文件夹
2. 右键点击 `nteguide.com/zh/map/index.html`
3. 选择 "Open with Live Server"

## 功能

- ✅ 完整的交互式地图
- ✅ 4807 个标记点 (传送、宝箱、怪物、任务等)
- ✅ 分类筛选
- ✅ 收集进度追踪
- ✅ 路线规划
- ✅ 搜索功能
- ✅ 区域筛选 (新赫兰德、桥间地、未闻浦、米格尔区、幻镇)

## 数据更新日期

2026年5月17日

## 注意事项

- 这是离线版本，部分功能（如登录、云端同步）不可用
- 进度数据保存在浏览器的 localStorage 中
- 如需更新数据，请重新从网站下载

## 原始网站

https://nteguide.com/zh/map/
