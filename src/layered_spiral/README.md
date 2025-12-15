# 分层螺旋路径规划器（Layered Spiral Planner）

## 📋 概述
分层螺旋方法通过**多高度层级**对火山羽流进行 3D 体积采样，适合：
- 完整的三维羽流表征
- 高精度浓度层析成像
- 详细的气体分层分析

## 🚀 快速运行
```bash
# 纯算法模式（无 VTOL 优化）
python src/layered_spiral/layered_spiral_planner.py

# 或者在项目根目录：
cd lascar-volcano-mission-planning
python src/layered_spiral/layered_spiral_planner.py
```

## 📊 输出文件
输出到 `figures/` 文件夹（自动创建）：
- `layered_spiral_3d.png` - 3D 多层螺旋路径与真实地形
- `altitude_profile.png` - 高度分布与层级剖面图
- `layered_spiral_mission.txt` - ArduPilot 兼容航点文件

## 🎯 任务特点
- **航点数**：72（纯模式）/ 125（VTOL 优化后）
- **飞行高度**：5 层，4,200-5,500m AMSL
- **飞行距离**：~65 km
- **预计时间**：~107-2191 分钟（取决于模式）
- **螺旋半径**：最大 3,000m
- **垂直覆盖**：1,300m（多高度 3D 采样）

## 🔧 关键参数
```python
LASCAR_LAT = -23.3700    # 火山口纬度
LASCAR_LON = -67.7300    # 火山口经度
MIN_ALTITUDE = 4200      # 最低层（m AMSL）
MAX_ALTITUDE = 5500      # 最高层（m AMSL）
NUM_LAYERS = 5           # 高度层数
POINTS_PER_LAYER = 12    # 每层采样点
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

## 📈 性能指标（基于真实地形）
| 指标 | 数值 |
|------|------|
| 总航点数 | 72 |
| 高度层数 | 5 |
| 每层采样点 | 12 |
| 飞行距离 | ~65 km |
| 预计时间 | ~107 分钟 |
| 垂直覆盖 | 1,300 m (4200-5500m) |
| 水平覆盖 | 3,000 m 半径 |

## 🔄 与 VTOL 优化的关系
参见 `examples/layered_spiral_with_vtol.py`：
- 导入此模块的 `generate_layered_spiral_waypoints()` 函数
- 额外添加 53 个 GPS 稳定化采样点（层间）
- 增加能耗计算与可视化
- 生成 4 面板对比分析图表（能耗、电池、时间、效率）
cd layered_mission_planning
python layered_spiral_planner.py
```

### 2. 查看对比分析
```bash
python comparison_analysis.py
```

### 3. 自定义参数
编辑 `config.ini` 文件修改：
- 高度范围
- 螺旋半径
- 采样密度
- 安全参数

## 🎯 关键优势

### vs 弧形扫描
1. **3D覆盖** - 完整的垂直结构数据
2. **路径连续** - 螺旋无间断，数据更完整
3. **科研价值** - 适合详细的羽流建模
4. **多传感器** - 支持同时采集多种数据

### 技术创新
- **自适应中心偏移** - 螺旋中心随高度跟随羽流
- **地形实时查询** - 每个航点都验证安全高度
- **能耗优化设计** - 层间垂直过渡减少能耗

## 📈 应用场景

### 最适合
✅ 火山羽流3D建模  
✅ 科研数据采集  
✅ 垂直结构分析  
✅ 时间序列对比  
✅ 多传感器协同  

### 不太适合
❌ 电池严重受限  
❌ 仅需快速评估  
❌ 单纯水平分布  

## 🔮 未来扩展

- [ ] 实时风场补偿
- [ ] 多机协同（不同层并行）
- [ ] 机器学习路径优化
- [ ] 动态调整螺旋密度
- [ ] 目标跟踪模式

## 📝 文件说明

### layered_spiral_planner.py
主程序，包含：
- `generate_layered_spiral_waypoints()` - 核心算法
- `load_terrain_data()` - 地形加载
- `visualize_layered_spiral_3d()` - 3D可视化
- `visualize_altitude_profile()` - 剖面图
- `export_mission_waypoints()` - 航点导出

### comparison_analysis.py
对比工具，生成 6 个维度对比图：
1. 航点数对比
2. 飞行时间对比
3. 覆盖模式对比
4. 垂直覆盖对比
5. 性能评分对比
6. 资源需求对比

### config.ini
配置文件，可修改所有参数而无需改代码

## 💾 输出文件详解

### layered_spiral_3d.png
- 左图：3D透视图，彩色分层显示
- 右图：俯视图，螺旋路径 + 地形等高线

### altitude_profile.png
- 上图：飞行高度随距离变化
- 下图：螺旋半径展开模式

### layered_spiral_mission.txt
ArduPilot 格式航点文件：
```
QGC WPL 110
0	1	3	22	0	0	0	0	-23.3886000	-67.7189000	4100.0	1
1	0	3	16	0	0	0	0	-23.3886000	-67.7189000	4200.0	1
...
```

## 🎓 学习资源

- **README.md** - 详细使用文档
- **代码注释** - 每个函数都有详细说明
- **配置文件** - 参数说明和推荐值

## 🤝 致谢

- SRTM 地形数据：NASA/USGS
- 可视化库：Matplotlib
- 地形处理：tifffile + imagecodecs

---

**创建日期**: 2025-12-10  
**版本**: v1.0  
**状态**: ✅ 已测试，可用于生产
