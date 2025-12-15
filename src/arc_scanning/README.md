# 弧形扫描路径规划器（Arc Scanning Mission Planner）

## 📋 概述
弧形扫描方法通过**多条横向弧线**对火山羽流进行快速横截面采样，适合：
- 快速羽流评估
- 电池容量有限的场景
- 重点关注水平分布

## 🚀 快速运行
```bash
# 纯算法模式（无 VTOL 优化）
python src/arc_scanning/arc_scanning_planner.py

# 或者在项目根目录：
cd lascar-volcano-mission-planning
python src/arc_scanning/arc_scanning_planner.py
```

## 📊 输出文件
输出到 `figures/` 文件夹（自动创建）：
- `arc_scanning_3d_visualization.png` - 3D 飞行路径与真实地形 + 羽流覆盖
- `arc_scanning_wind_field.png` - 风场环境与大气参数分布

## 🎯 任务特点
- **航点数**：36（纯模式）/ 59（VTOL 优化后）
- **飞行高度**：4,500 m AMSL（单层）
- **飞行距离**：~45 km
- **预计时间**：~32-698 分钟（取决于模式）
- **弧数**：5 条（距离火山口 800-2800m）
- **弧宽**：3,000 m

## 🔧 关键参数
```python
LASCAR_LAT = -23.3700    # 火山口纬度
LASCAR_LON = -67.7300    # 火山口经度
LASCAR_ALT = 5592        # 火山口高度（m）
TARGET_ALTITUDE = 4500   # 飞行高度（m）
PLUME_BEARING = 90       # 羽流方向（东向）
```

## 📦 依赖安装
```bash
# 基础依赖
pip install numpy matplotlib

# 地形数据支持（强烈推荐）
pip install tifffile>=2025.0 imagecodecs>=2025.0 rasterio>=1.3
```

## 🌋 地形数据
使用真实 SRTM GeoTIFF 地形文件：
- 位置：`data/output_SRTMGL1.tif`（项目相对路径）
- 格式：LZW 压缩 GeoTIFF
- 覆盖：Lascar 火山周边 ~20km²
- 分辨率：30m DEM

## 📈 羽流覆盖分析（基于真实地形）
- **核心区（SO₂）**：~3%
- **过渡区**：~60%
- **边缘区（CO₂）**：~37%
- **评估**：优秀覆盖 ✓

## 🔄 与 VTOL 优化的关系
参见 `examples/arc_scanning_with_vtol.py`：
- 导入此模块的 `generate_arc_scanning_waypoints()` 函数
- 额外添加 23 个悬停采样点
- 增加能耗计算与可视化
- 生成 4 面板对比分析图表（能耗、电池、时间、效率）
