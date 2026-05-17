## Context

玩家需要在《异环》(NTE) 游戏中定位数千个资源标记点。数据已从 nteguide.com 提取：
- 1 张 8192×8192 WebP 底图（海瑟劳全地图）
- 5 个区域的标记 JSON（共约 4807 个标记）
- 150 个标记图标 WebP 文件
- map-core.json 定义了 18 种标记类型及其颜色、标签

项目目标是构建一个单文件 HTML 交互式地图，可离线使用。

## Goals / Non-Goals

**Goals:**
- 单文件 `index.html`，所有 CSS/JS 内联或通过 CDN 引入
- 基于 Leaflet.js 实现地图交互（缩放、平移、点击）
- 支持 5 个区域切换和全部区域显示
- 18 种标记类型的筛选面板（带颜色标识和计数）
- 收集进度追踪（localStorage 持久化）
- 标记搜索功能
- 简易路线规划
- 深色主题 UI

**Non-Goals:**
- 不做后端服务，纯前端
- 不做用户登录/云端同步
- 不做标记数据编辑功能
- 不支持移动端触摸手势优化（基础可用即可）

## Decisions

### 1. 地图引擎：Leaflet.js
- **选择 Leaflet** 而非 Mapbox/Google Maps：开源免费、轻量、CDN 可用、原站已用 Leaflet 格式数据
- 底图使用 `L.imageOverlay` 而非瓦片切片——单张 8192×8192 图片足够，避免切片复杂度
- CRS 使用 `L.CRS.Simple`（像素坐标系），bounds 设为 `[[0,0],[8192,8192]]`

### 2. 数据加载策略
- 页面加载时 fetch 所有 5 个区域 JSON + map-core.json
- 合并为统一的标记数组，每条记录包含 `region` 字段
- 图标使用 `L.icon` 指向本地 `../assets/icons/` 路径
- **备选方案**：内联 base64 图标——但 150 个图标会增大 HTML 体积，选择外部引用

### 3. 标记渲染
- 使用 `L.marker` + `L.markerClusterGroup`（Leaflet.markercluster 插件）避免大量标记时卡顿
- 聚类阈值：zoom < 3 时聚类，zoom ≥ 3 时展开
- **备选方案**：Canvas 渲染——性能更好但失去交互性，暂不采用

### 4. 进度持久化
- 使用 localStorage 存储已收集标记 ID 集合（`Set` → JSON 数组）
- key: `nte-collected-markers`
- **备选方案**：IndexedDB——对本场景过度，localStorage 完全够用

### 5. 样式方案
- 使用 Tailwind CSS CDN（utility-first，快速构建 UI）
- 深色主题：`bg-gray-900 text-gray-100`
- 左侧筛选面板 + 右侧全屏地图的经典布局

## Risks / Trade-offs

- **[性能] 大量标记导致卡顿** → 使用 markercluster 分组渲染，按需加载区域
- **[兼容] WebP 图片不支持旧浏览器** → 现代浏览器均支持 WebP，接受此限制
- **[数据] JSON 路径硬编码** → 使用相对路径 `../assets/`，假设目录结构不变
- **[体积] 单文件 HTML 可能较大** → CSS/JS 用 CDN，图片外部引用，HTML 本身保持轻量

## Open Questions

- 是否需要中文地名/标记名的 tooltip 翻译？（当前 JSON 中有中英文字段）
- 是否需要导出路线为图片/文本？
