# 🎯 快速参考 - 代码架构说明

## 我想...该运行哪个脚本？

### 📍 "只想生成路径规划结果"
```bash
# Arc Scanning 路径
python src/arc_scanning/arc_scanning_planner.py
生成: arc_scanning_3d_visualization.png, arc_scanning_wind_field.png

# Layered Spiral 路径
python src/layered_spiral/layered_spiral_planner.py
生成: layered_spiral_3d.png, altitude_profile.png
```
✅ **纯净** - 无 VTOL 相关代码  
✅ **快速** - 算法优化，不计算悬停  
✅ **轻量** - 依赖最少

---

### 🚁 "需要 VTOL 固定翼垂起型优化"
```bash
# Arc Scanning + VTOL
python examples/arc_scanning_with_vtol.py
生成: arc_scanning_vtol_energy_analysis.png
输出: 
  - 航点数: 36 → 59 (+23个悬停采样点)
  - 能耗: 21.3 Wh → 753.4 Wh (基于真实地形)
  - 图表1: 能耗对比 (Original vs VTOL Optimized)
  - 图表2: 电池能量分配 (堆积柱状图)
  - 图表3: 时间分解表 (Total/Hover/Cruise时间对比)
  - 图表4: 效率指标 (悬停时间、平均功率、能量余量)

# Layered Spiral + VTOL
python examples/layered_spiral_with_vtol.py
生成: layered_spiral_vtol_energy_analysis.png
输出:
  - 航点数: 72 → 125 (+53个GPS稳定采样点)
  - 能耗: 71.1 Wh → 2360.9 Wh (基于真实地形)
  - 图表布局同上，5层高度多样化分析
```
✅ **完整** - 包括能耗计算  
✅ **优化** - VTOL 特性考虑  
✅ **可视** - 4面板对比分析（表格+柱状图）
✅ **实际** - 基于 SRTM 真实地形数据

---

### 🔄 "比较两种算法性能"
```bash
python examples/vtol_algorithm_comparison.py
生成: 7-metric comparison chart
对比:
  ✓ 航点数
  ✓ 飞行时间
  ✓ 飞行距离
  ✓ 能耗
  ✓ 平均功率
  ✓ 续航时间
  ✓ 采样精度
```
✅ **全面** - 7 项指标对比  
✅ **VTOL模式** - 真实约束条件  
✅ **数据驱动** - 科学决策依据

---

## 📊 核心模块速查表

| 模块 | 位置 | 职责 | 输入 | 输出 |
|-----|------|------|------|------|
| **Arc Scanning** | `src/arc_scanning/` | 弧形路径规划 | 火山坐标 | 36 个航点 (Dict) |
| **Layered Spiral** | `src/layered_spiral/` | 多层螺旋规划 | 高度范围 | 72 个航点 (Dict) |
| **VTOL Optimizer** | `src/utils/vtol_optimization.py` | 能耗优化 | Waypoint3D 列表 | 优化的 Waypoint3D 列表 |
| **Arc + VTOL** | `examples/arc_scanning_with_vtol.py` | 集成脚本 | 无 | 59 个航点 + 图表 |
| **Spiral + VTOL** | `examples/layered_spiral_with_vtol.py` | 集成脚本 | 无 | 125 个航点 + 图表 |
| **对比工具** | `examples/vtol_algorithm_comparison.py` | 性能对比 | 无 | 对比图表 |

---

## 🔧 代码流程图

```
┌─────────────────────────────────────────────────────────┐
│           User Input (Fire up a Python script)          │
└────────────────────┬────────────────────────────────────┘
                     │
        ┌────────────┴────────────┐
        │                         │
        ▼ (纯算法)                ▼ (VTOL优化)
┌──────────────────┐    ┌──────────────────┐
│Arc Scanning      │    │Arc Scanning +    │
│.py              │    │VTOL .py          │
│                 │    │                  │
│输入: 火山坐标    │    │输入: 火山坐标    │
│输出: 36个航点    │    │输出: 59个航点    │
└────────┬─────────┘    └────────┬─────────┘
         │                       │
         │ generate_...waypoints │ [optimize_arc...for_vtol]
         │ visualize...          │ [calculate_energy_budget]
         │                       │ [create_comparison_chart]
         ▼                       ▼
      [图表]              [3张图表+报告]

      Layered Spiral 类似...

                     ┌─────────────────┐
                     │VTOL Algorithm   │
                     │Comparison .py   │
                     │                 │
                     │所有指标对比      │
                     └─────────────────┘
```

---

## 💻 常见命令

```bash
# 完整项目初始化
git clone https://github.com/.../lascar-volcano-mission-planning.git
cd lascar-volcano-mission-planning
pip install -r requirements.txt

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# 【模式A】纯路径规划
cd src/arc_scanning && python arc_scanning_planner.py
cd ../layered_spiral && python layered_spiral_planner.py

# 【模式B】VTOL 优化版本
cd examples
python arc_scanning_with_vtol.py
python layered_spiral_with_vtol.py

# 【模式C】对比分析
cd examples
python vtol_algorithm_comparison.py

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# 自定义参数运行 (编辑源文件后)
python -c "from src.arc_scanning.arc_scanning_planner import *; \
           wps = generate_arc_scanning_waypoints(); \
           print(f'生成 {len(wps)} 个航点')"
```

---

## 📈 数据流向

### 纯算法模式
```
[火山参数] → [弧/螺旋算法] → [Dict航点] → [可视化] → [PNG图表]
```

### VTOL优化模式
```
[火山参数] 
    ↓
[弧/螺旋算法] 
    ↓
[Dict航点] 
    ↓
[转换为Waypoint3D] 
    ↓
[VTOL优化器] 
    ↓
[优化的Waypoint3D航点] 
    ↓
[能耗计算] + [可视化] 
    ↓
[PNG图表] + [能耗报告]
```

---

## 🎓 文件关系图

```
arc_scanning_planner.py (400行)
├─ generate_arc_scanning_waypoints()
├─ visualize_arc_scanning_3d()
└─ visualize_wind_field()

arc_scanning_with_vtol.py (250行)  ← 调用上面的函数
├─ 导入 arc_scanning_planner
├─ 导入 VTOLPathOptimizer
├─ 生成航点
├─ 优化航点
├─ 计算能耗
└─ 生成对比图表


layered_spiral_planner.py (300行)
├─ generate_layered_spiral_waypoints()
├─ visualize_layered_spiral_3d()
└─ export_mission_waypoints()

layered_spiral_with_vtol.py (250行)  ← 调用上面的函数
├─ 导入 layered_spiral_planner
├─ 导入 VTOLPathOptimizer
├─ [相同流程]
└─ [生成对比图表]


vtol_optimization.py (550行)  ← 核心优化模块
├─ VTOLConfig (配置)
├─ Waypoint3D (数据结构)
├─ FlightMode (枚举)
├─ VTOLPathOptimizer
│  ├─ optimize_arc_scanning_for_vtol()
│  ├─ optimize_layered_spiral_for_vtol()
│  ├─ calculate_energy_budget()
│  └─ generate_energy_report()
└─ [其他工具函数]


vtol_algorithm_comparison.py (200行)  ← 对比工具
├─ 导入 Arc + Spiral
├─ 导入 VTOLOptimizer
├─ 生成双方案
├─ 对比7项指标
└─ 绘制对比图
```

---

## ⚙️ VTOL 优化流程（详细）

```
输入: Dict格式航点 (列表)
      每项: {lat, lon, alt}

    ↓ step 1: 转换格式
    
Waypoint3D对象列表
      每项: {lat, lon, alt, mode, hover_time, gps_stabilize}

    ↓ step 2: 识别关键点
    
• 高浓度区 (自动添加悬停)
• 层间边界 (添加GPS稳定化)
• 模式转换点 (记录切换时间)

    ↓ step 3: 插入采样点
    
• Arc Scanning:  36 → 59 (+23个悬停点)
• Layered Spiral: 72 → 125 (+53个采样点)

    ↓ step 4: 计算能耗
    
对每个航点计算:
• 飞行时间 (距离/速度)
• 功率消耗 (模式特定)
• 累积能耗 (Wh)

    ↓ step 5: 输出报告
    
输出:
• 优化的Waypoint3D列表
• 能耗预算报告
  - 总能耗 (Wh)
  - 悬停时间 (秒)
  - 巡航时间 (秒)
  - 电池余量 (%)
  - 平均功率 (W)
  - 续航时间 (分)
```

---

## 🔍 快速诊断

### "我的脚本报错了"

| 错误信息 | 可能原因 | 解决方案 |
|--------|--------|--------|
| `ModuleNotFoundError: numpy` | 依赖未安装 | `pip install -r requirements.txt` |
| `FileNotFoundError: output_SRTMGL1.tif` | 地形数据缺失 | 检查 `data/` 目录 |
| `AttributeError: 'dict' object has no attribute 'lat'` | 数据类型不匹配 | 确认使用了正确的包装脚本 |
| `GDAL error` | GDAL 库问题 | 使用 `rasterio` 作为后备 |

### "图表没有生成"

1. 检查输出路径是否有写入权限
2. 确认 matplotlib 配置：`matplotlib.use('Agg')`
3. 查看控制台是否有 `✓ 保存:` 消息

---

## 📚 推荐阅读顺序

对于**新用户**：
1. README.md - 概览
2. 本文件 - 快速参考
3. ARCHITECTURE_REFACTORING.md - 详细设计

对于**开发者**：
1. ARCHITECTURE_REFACTORING.md - 架构设计
2. 源代码注释 - 实现细节
3. TECHNICAL.md (docs/) - 科学背景

对于**集成者**：
1. examples/arc_scanning_with_vtol.py - 参考实现
2. src/utils/vtol_optimization.py - API 文档
3. requirements.txt - 依赖列表

---

## ✅ 验证安装

```bash
# 快速测试脚本是否正常工作
cd lascar-volcano-mission-planning
python examples/verify_installation.py
```

**输出应包含**：
✓ Arc Scanning: 36 waypoints
✓ Layered Spiral: 72 waypoints
✓ VTOL Optimizer: Ready
✓ All modules loaded successfully

---

**最后更新**：2025年1月  
**维护者**：VTOL Path Planning Team  
**许可证**：MIT
