## ADDED Requirements

### Requirement: 标记点渲染
系统 SHALL 根据 JSON 数据在地图上渲染所有标记点，每个标记使用对应类型的图标。

#### Scenario: 标记点显示
- **WHEN** 地图加载完成
- **THEN** 所有标记点以对应图标显示在正确坐标位置

#### Scenario: 标记点点击弹窗
- **WHEN** 用户点击某个标记点
- **THEN** 弹出 Popup 显示标记名称、类型、子类型和区域信息

### Requirement: 标记聚类
系统 SHALL 使用 markercluster 插件对密集区域的标记进行聚类显示。

#### Scenario: 低缩放级别聚类
- **WHEN** 地图缩放级别 ≤ 2
- **THEN** 相邻标记合并为聚类圆圈，显示包含的标记数量

#### Scenario: 点击聚类展开
- **WHEN** 用户点击聚类圆圈
- **THEN** 地图放大并展开该聚类包含的所有标记点

### Requirement: 标记类型颜色标识
系统 SHALL 按照 map-core.json 定义的颜色为每种标记类型显示对应颜色的标识。

#### Scenario: 颜色一致
- **WHEN** 筛选面板显示标记类型列表
- **THEN** 每种类型旁显示其对应颜色的圆点（如传送=黄色 #eab308）

### Requirement: 标记 Tooltip
系统 SHALL 在鼠标悬停标记点时显示简要名称 tooltip。

#### Scenario: 鼠标悬停
- **WHEN** 鼠标悬停在标记点上
- **THEN** 显示该标记的中文名称作为 tooltip
