## Why

《异环》(NTE) 是一款开放世界游戏，玩家需要在庞大的地图上寻找传送点、宝箱、收集品、任务点等数千个标记。现有的第三方地图网站（如 nteguide.com）需要联网访问，加载速度受限于网络条件。我们需要一个可离线使用的、高性能的交互式地图网页，支持标记筛选、进度追踪和路线规划，方便玩家在游戏中高效探索。

## What Changes

- 创建一个基于 Leaflet.js 的单文件交互式地图网页（`index.html`）
- 使用已提取的游戏底图（8192×8192 webp）和 5 个区域的标记 JSON 数据
- 支持所有 18 种标记类型的分类筛选与图标显示
- 实现收集进度追踪（本地 localStorage 持久化）
- 支持区域切换（新赫兰德、桥间地、未闽浦、米格尔区、幻域）
- 支持标记搜索和路线规划功能
- 深色主题 UI，符合游戏风格
- **BREAKING**: 全新项目，无既有代码影响

## Capabilities

### New Capabilities

- `interactive-map`: Leaflet 地图核心——底图加载、缩放平移、区域切换
- `marker-display`: 标记点渲染——按类型分组、图标加载、聚类显示
- `marker-filter`: 标记筛选——按类型/子类型过滤、搜索定位
- `progress-tracker`: 收集进度——标记已收集状态、进度统计、localStorage 持久化
- `route-planning`: 路线规划——选中标记生成路线、路线管理

### Modified Capabilities

（无，全新项目）

## Impact

- **依赖**: Leaflet.js（CDN）、WebP 图片格式（现代浏览器支持）
- **数据源**: `../assets/` 目录下的地图底图和 JSON 标记数据
- **部署**: 纯静态文件，可直接用浏览器打开或部署到任意 HTTP 服务器
- **兼容性**: 现代浏览器（Chrome/Firefox/Edge/Safari 最新版本）
