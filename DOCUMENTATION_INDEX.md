# 📚 文档导航指南

欢迎！这是拉斯卡尔火山无人机路径规划项目。为了帮助您快速上手，本指南将引导您找到需要的文档。

---

## 🎯 按需求查找文档

### "我是新用户，不知道从哪开始"
→ 首先阅读：📄 [README.md](./README.md)  
→ 然后查看：📄 [QUICK_REFERENCE.md](./QUICK_REFERENCE.md)  
→ 快速验证：运行 `python examples/verify_installation.py`

**预计时间**：5-10 分钟

---

### "我想立即运行代码"
→ 按照：📄 [docs/QUICKSTART.md](./docs/QUICKSTART.md)  
→ 参考：📄 [QUICK_REFERENCE.md](./QUICK_REFERENCE.md) 中的"常见命令"

**预计时间**：2-3 分钟

---

### "我想理解项目架构"
→ 阅读：📄 [ARCHITECTURE_REFACTORING.md](./ARCHITECTURE_REFACTORING.md)  
→ 查看：📄 [PROJECT_COMPLETION_REPORT.md](./PROJECT_COMPLETION_REPORT.md)

**预计时间**：15-20 分钟

---

### "我想深入了解算法原理"
→ 参考：📄 [docs/TECHNICAL.md](./docs/TECHNICAL.md)  
→ 查看：📄 [PROJECT_SUMMARY.md](./PROJECT_SUMMARY.md)

**预计时间**：20-30 分钟

---

### "我想集成这个项目到我的系统"
→ 查看：📄 [ARCHITECTURE_REFACTORING.md](./ARCHITECTURE_REFACTORING.md) 中的"架构图"  
→ 参考：📄 [examples/](./examples/) 中的脚本示例  
→ 阅读：📄 [src/arc_scanning/README.md](./src/arc_scanning/README.md) 和 [src/layered_spiral/README.md](./src/layered_spiral/README.md)

**预计时间**：30-45 分钟

---

### "我想了解最近的改动"
→ 查看：📄 [CHANGELOG.md](./CHANGELOG.md)  
→ 阅读：📄 [REFACTORING_SUMMARY.md](./REFACTORING_SUMMARY.md)

**预计时间**：5-10 分钟

---

### "我想验证完成情况"
→ 检查：📄 [COMPLETION_CHECKLIST.md](./COMPLETION_CHECKLIST.md)

**预计时间**：10 分钟

---

## 📖 文档速览表

| 文档名称 | 适用对象 | 内容 | 页数 |
|---------|---------|------|------|
| **README.md** | 所有人 | 项目概览、特性、快速开始 | 4 |
| **QUICK_REFERENCE.md** | 新用户 | 快速参考卡片、常见命令 | 6 |
| **ARCHITECTURE_REFACTORING.md** | 开发者 | 详细架构设计、代码流程 | 8 |
| **PROJECT_COMPLETION_REPORT.md** | 项目方 | 完成总结、改进说明 | 8 |
| **REFACTORING_SUMMARY.md** | 技术主管 | 问题分析、解决方案、指标 | 6 |
| **COMPLETION_CHECKLIST.md** | QA/审查 | 完成清单、代码审查 | 10 |
| **docs/QUICKSTART.md** | 快速入门者 | 5分钟快速开始 | 3 |
| **docs/TECHNICAL.md** | 研究人员 | 科学背景、算法原理 | 8 |
| **PROJECT_SUMMARY.md** | 学术人员 | 项目总结、背景信息 | 6 |
| **CHANGELOG.md** | 维护者 | 版本变更历史 | 5 |
| **FILE_INVENTORY.md** | 系统管理员 | 完整文件清单 | 10 |

---

## 🗂️ 项目目录结构

```
lascar-volcano-mission-planning/
│
├── 📄 README.md                    ← 开始这里
├── 📄 QUICK_REFERENCE.md           ← 然后看这个
│
├── 📁 docs/                        文档目录
│   ├── QUICKSTART.md               5分钟快速开始
│   ├── TECHNICAL.md                算法和科学背景
│   ├── README.md                   项目说明
│   └── ...
│
├── 📁 src/                         源代码目录
│   ├── arc_scanning/               弧形扫描算法
│   │   ├── arc_scanning_planner.py
│   │   └── README.md
│   ├── layered_spiral/             分层螺旋算法
│   │   ├── layered_spiral_planner.py
│   │   └── README.md
│   └── utils/                      工具模块
│       ├── vtol_optimization.py    ← VTOL优化器
│       └── mission_utils.py
│
├── 📁 examples/                    使用示例
│   ├── arc_scanning_example.py
│   ├── arc_scanning_with_vtol.py   ← ✨ 新增：Arc+VTOL
│   ├── layered_spiral_custom.py
│   ├── layered_spiral_with_vtol.py ← ✨ 新增：Spiral+VTOL
│   └── vtol_algorithm_comparison.py
│
├── 📁 data/                        数据目录
│   └── output_SRTMGL1.tif         SRTM地形数据
│
├── 📁 figures/                     输出图表目录
│
├── 📄 ARCHITECTURE_REFACTORING.md  架构说明
├── 📄 REFACTORING_SUMMARY.md       重构总结
├── 📄 COMPLETION_CHECKLIST.md      完成清单
├── 📄 PROJECT_COMPLETION_REPORT.md 完成报告
├── 📄 PROJECT_SUMMARY.md           项目总结
├── 📄 CHANGELOG.md                 更新日志
├── 📄 FILE_INVENTORY.md            文件清单
│
├── requirements.txt                依赖列表
├── LICENSE                         MIT许可证
└── .gitignore                      Git忽略规则
```

---

## 🚀 三种常见场景

### 场景 1️⃣：学生做作业

**目标**：快速理解算法  
**步骤**：
1. 阅读 README.md （5分钟）
2. 运行 `python src/arc_scanning/arc_scanning_planner.py` （2分钟）
3. 观看生成的图表
4. 阅读 docs/TECHNICAL.md 理解原理（15分钟）

**时间**：25分钟

---

### 场景 2️⃣：研究人员进行实验

**目标**：获取能耗数据进行科学分析  
**步骤**：
1. 阅读 QUICK_REFERENCE.md （5分钟）
2. 运行 `python examples/arc_scanning_with_vtol.py` 和 `layered_spiral_with_vtol.py`
3. 收集能耗数据表和对比图
4. 运行 `python examples/vtol_algorithm_comparison.py` （2分钟）

**时间**：10分钟 + 执行时间

---

### 场景 3️⃣：工程师集成到生产系统

**目标**：理解代码架构并扩展功能  
**步骤**：
1. 阅读 ARCHITECTURE_REFACTORING.md （20分钟）
2. 查看 examples/ 中的脚本实现 （15分钟）
3. 参考 src/ 中的模块文档 （15分钟）
4. 设计新功能或算法 （根据需要）

**时间**：50分钟 + 开发时间

---

## 📚 按主题分类

### 🎓 学习资源
- [docs/TECHNICAL.md](./docs/TECHNICAL.md) - 算法原理
- [docs/QUICKSTART.md](./docs/QUICKSTART.md) - 快速开始
- [README.md](./README.md) - 项目概览

### 🏗️ 架构和设计
- [ARCHITECTURE_REFACTORING.md](./ARCHITECTURE_REFACTORING.md) - 系统架构
- [PROJECT_COMPLETION_REPORT.md](./PROJECT_COMPLETION_REPORT.md) - 设计决策
- [REFACTORING_SUMMARY.md](./REFACTORING_SUMMARY.md) - 改进说明

### 🔧 使用指南
- [QUICK_REFERENCE.md](./QUICK_REFERENCE.md) - 快速参考
- [examples/](./examples/) - 代码示例
- [src/*/README.md](./src/) - 模块文档

### ✅ 验证和质量
- [COMPLETION_CHECKLIST.md](./COMPLETION_CHECKLIST.md) - 完成清单
- [CHANGELOG.md](./CHANGELOG.md) - 版本历史
- [PROJECT_SUMMARY.md](./PROJECT_SUMMARY.md) - 项目总结

---

## 💡 常见问题（FAQ）

### Q: 我应该运行哪个脚本？
**A**: 这取决于你的需求：
- 纯算法 → `python src/arc_scanning/arc_scanning_planner.py`
- VTOL优化 → `python examples/arc_scanning_with_vtol.py`
- 对比分析 → `python examples/vtol_algorithm_comparison.py`

详见：[QUICK_REFERENCE.md](./QUICK_REFERENCE.md) 的"我想...该运行哪个脚本"

---

### Q: 如何集成这个项目？
**A**: 参考 [ARCHITECTURE_REFACTORING.md](./ARCHITECTURE_REFACTORING.md) 中的"文件关系图"和"使用建议"

---

### Q: 代码质量如何？
**A**: 查看 [COMPLETION_CHECKLIST.md](./COMPLETION_CHECKLIST.md) 中的"代码指标"和"代码审查检查点"

---

### Q: 最近有什么改动？
**A**: 查看 [CHANGELOG.md](./CHANGELOG.md) 或 [REFACTORING_SUMMARY.md](./REFACTORING_SUMMARY.md)

---

### Q: 文件都做什么用的？
**A**: 查看 [FILE_INVENTORY.md](./FILE_INVENTORY.md) 获取完整清单

---

## 📱 移动端友好

所有文档都支持 Markdown 格式，可在以下平台阅读：
- GitHub 网页版
- Markdown 编辑器
- VS Code 预览
- 本地浏览器（下载转换 HTML）

---

## 🆘 需要帮助？

1. **快速问题** → 查看 [QUICK_REFERENCE.md](./QUICK_REFERENCE.md)
2. **技术问题** → 查看 [docs/TECHNICAL.md](./docs/TECHNICAL.md)
3. **架构问题** → 查看 [ARCHITECTURE_REFACTORING.md](./ARCHITECTURE_REFACTORING.md)
4. **集成问题** → 查看 [examples/](./examples/) 中的示例代码
5. **Bug报告** → 检查 [COMPLETION_CHECKLIST.md](./COMPLETION_CHECKLIST.md) 中的"代码审查"

---

## 🎯 建议阅读顺序

### 对于不同角色

**👨‍💻 开发者**
```
README.md 
  ↓
QUICK_REFERENCE.md
  ↓
ARCHITECTURE_REFACTORING.md
  ↓
src/ 中的源代码
```

**🧪 研究人员**
```
README.md
  ↓
docs/QUICKSTART.md
  ↓
docs/TECHNICAL.md
  ↓
examples/ 中的脚本
```

**📊 项目经理**
```
README.md
  ↓
PROJECT_COMPLETION_REPORT.md
  ↓
COMPLETION_CHECKLIST.md
  ↓
REFACTORING_SUMMARY.md
```

**🎓 学生**
```
README.md
  ↓
QUICK_REFERENCE.md
  ↓
docs/TECHNICAL.md
  ↓
运行示例代码
```

---

## 📞 联系方式

- 🐙 GitHub Issues - 报告 Bug 或功能请求
- 📧 Email - 技术支持
- 📚 Wiki - 社区知识库

---

## 📊 文档统计

- 📄 总文档数：13+
- 📝 总页数：~80+ 页
- 📚 总字数：~50,000+ 字
- 🔗 总链接数：100+

---

## ✨ 特色

- ✅ **多层次** - 从快速参考到深度设计
- ✅ **面向需求** - 不同角色找到所需信息
- ✅ **示例丰富** - 代码示例随处可见
- ✅ **最新维护** - 与代码同步更新

---

## 🎉 现在就开始！

👉 **新用户**：从 [README.md](./README.md) 开始  
👉 **快速上手**：查看 [QUICK_REFERENCE.md](./QUICK_REFERENCE.md)  
👉 **深入学习**：阅读 [ARCHITECTURE_REFACTORING.md](./ARCHITECTURE_REFACTORING.md)  

---

*最后更新*：2025年1月  
*文档版本*：v1.0  
*维护者*：VTOL Path Planning Team
