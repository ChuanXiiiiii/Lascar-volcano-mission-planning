# Lascar Volcano UAV Mission Planning

**Autonomous Path Planning Algorithms for Volcanic Gas Sampling**

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 📋 Overview

This repository contains autonomous path planning algorithms developed for volcanic gas sampling missions at Lascar Volcano, Chile. Two complementary strategies are implemented:

- **Arc Scanning**: Fast horizontal transects for flux quantification
- **Layered Spiral**: 3D volumetric sampling for concentration tomography

Both algorithms are terrain-aware, wind-adaptive, and validated using real SRTM elevation data. Optional VTOL (Vertical Takeoff and Landing) optimization module included for energy-efficient fixed-wing quadplane missions.

---

## 🎯 Key Features

- ✅ **Real Terrain Integration**: Uses SRTM GeoTIFF data for collision avoidance
- ✅ **Wind Field Modeling**: Adaptive path adjustment based on prevailing winds
- ✅ **Plume Coverage Analysis**: Classifies sampling points by zone (core/transition/edge)
- ✅ **Energy Budget Calculation**: Estimates flight time and battery consumption
- ✅ **VTOL Optimization** (Optional): Fixed-wing quadplane energy and mode management
- ✅ **3D Visualization**: Publication-ready figures for mission planning
- ✅ **ArduPilot Compatible**: Exports waypoint files for autopilot systems

---

## 📁 Repository Structure

```
lascar-volcano-mission-planning/
├── src/
│   ├── arc_scanning/           # Arc scanning algorithm
│   │   ├── arc_scanning_planner.py
│   │   └── README.md
│   ├── layered_spiral/         # Layered spiral algorithm
│   │   ├── layered_spiral_planner.py
│   │   └── README.md
│   └── utils/                  # Shared utilities
│       ├── mission_utils.py
│       └── vtol_optimization.py  # VTOL energy optimization
├── data/
│   └── output_SRTMGL1.tif     # SRTM terrain data
├── figures/                    # Generated visualizations
├── examples/                   # Usage examples
│   ├── arc_scanning_example.py
│   ├── layered_spiral_custom.py
│   └── vtol_algorithm_comparison.py  # Compare with VTOL
├── docs/                       # Documentation
├── requirements.txt            # Python dependencies
├── LICENSE                     # MIT License
└── README.md                   # This file
```

---

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/lascar-volcano-mission-planning.git
cd lascar-volcano-mission-planning

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# For terrain data support (GeoTIFF handling)
pip install tifffile imagecodecs rasterio
```

**Note:** GeoTIFF terrain data (`data/output_SRTMGL1.tif`) is automatically loaded from the `data/` folder using relative paths.

### 2. Run Arc Scanning

```bash
cd src/arc_scanning
python arc_scanning_planner.py
```

**Output:**
- `arc_scanning_3d_visualization.png` - 3D flight path + plume coverage
- `arc_scanning_wind_field.png` - Wind environment analysis
- `arc_scanning_terrain.png` - Terrain profile

### 3. Run Layered Spiral

```bash
cd src/layered_spiral
python layered_spiral_planner.py
```

**Output:**
- `layered_spiral_3d.png` - Multi-layer spiral path
- `altitude_profile.png` - Step-stare altitude progression
- `layered_spiral_mission.txt` - ArduPilot waypoint file

### 4. (Optional) Run with VTOL Optimization

For fixed-wing quadplane (VTOL) missions, use dedicated wrapper scripts:

```bash
# Arc Scanning + VTOL Optimization
cd examples
python arc_scanning_with_vtol.py

# Layered Spiral + VTOL Optimization
python layered_spiral_with_vtol.py
```

**Output (4-panel analysis):**
1. Energy Metrics Comparison (bar chart)
2. Battery Energy Allocation (stacked bar)
3. Mission Time Breakdown (table with Original/VTOL/Difference columns)
4. Efficiency Metrics (hover time, average power, energy margin)

Generated files:
- `arc_scanning_vtol_energy_analysis.png` - 2x2 energy analysis charts
- `layered_spiral_vtol_energy_analysis.png` - Multi-layer energy analysis
- Console: Detailed energy budget and optimization metrics

### 5. Compare Algorithms Under VTOL Constraints

```bash
cd examples
python vtol_algorithm_comparison.py
```

**Output:**
- 7-metric comparison: waypoints, time, distance, energy, power, endurance, precision
- Energy profiles for both algorithms with VTOL mode management

---

## 🏗️ Architecture Overview

The codebase follows a clean separation of concerns:

- **Pure Algorithms** (`src/arc_scanning/`, `src/layered_spiral/`)
  - Core path planning logic only
  - No platform-specific code
  - Reusable in different contexts

- **VTOL Optimization** (`src/utils/vtol_optimization.py`)
  - Standalone energy optimization module
  - Pluggable into any algorithm
  - Handles mode switching, hover sampling, GPS stabilization

- **Application Scripts** (`examples/`)
  - Combine algorithms with VTOL optimization
  - Generate specific mission types
  - Handle I/O and visualization

**Execution Modes:**

```
Pure Mode                          VTOL Mode
─────────────────────────────────────────────
arc_scanning_planner.py      →  arc_scanning_with_vtol.py
(36 waypoints, 4500m)            (59 waypoints, 4500m)
                                 + 23 hover sampling points
                                 + energy analysis

layered_spiral_planner.py    →  layered_spiral_with_vtol.py
(72 waypoints, 5 layers)         (125 waypoints, 5 layers)
                                 + GPS stabilization
                                 + energy analysis
```

For detailed architecture information, see `ARCHITECTURE_REFACTORING.md`.

---

## 📊 Algorithm Comparison

| Metric                  | Arc Scanning | Layered Spiral |
|-------------------------|--------------|----------------|
| **Waypoints**           | 36           | 72             |
| **Flight Time**         | ~50 min      | ~2.5 hrs       |
| **Altitude Layers**     | 1 (4500m)    | 5 (4200-5500m) |
| **Coverage Type**       | Horizontal   | 3D Volumetric  |
| **Energy Consumption**  | Low          | Moderate       |
| **Best For**            | Flux calc    | Tomography     |

---

## 🌋 Mission Parameters

**Target:** Lascar Volcano, Chile
- **Coordinates:** 23.37°S, 67.73°W
- **Summit Elevation:** 5592m AMSL
- **Prevailing Wind:** West to East (270° → 90°)

**Flight Constraints:**
- Minimum safe altitude: Terrain + 300m
- Maximum altitude: 5500m AMSL
- Nominal cruise speed: 15 m/s
- Battery capacity: 5000 Wh

---

## 📖 Scientific Background

This work supports volcanic gas monitoring research, particularly:
- SO₂ and CO₂ flux quantification
- Gas species separation analysis (Riddell et al., 2025)
- Plume dynamics characterization

The algorithms implement terrain-aware path planning with adaptive wind correction, enabling safe autonomous sampling in hazardous volcanic environments.

---

## 🛠️ Technical Details

### Dependencies

- Python 3.8+
- numpy >= 1.21.0
- matplotlib >= 3.5.0
- tifffile >= 2025.0 (for GeoTIFF reading)
- imagecodecs >= 2025.0 (for compressed TIFF support)
- rasterio >= 1.3.0 (optional, for GDAL backend)

See `requirements.txt` for complete list.

### Key Parameters

**Arc Scanning:**
```python
FLIGHT_ALT = 4500        # Fixed altitude (m AMSL)
NUM_ARCS = 5             # Number of concentric arcs
ARC_SPACING = 500        # Spacing between arcs (m)
POINTS_PER_ARC = 7       # Sampling density
```

**Layered Spiral:**
```python
MIN_ALTITUDE = 4200      # Bottom layer (m AMSL)
MAX_ALTITUDE = 5500      # Top layer (m AMSL)
NUM_LAYERS = 5           # Altitude layers
POINTS_PER_LAYER = 12    # Samples per layer
SPIRAL_RADIUS_MAX = 3000 # Maximum spiral extent (m)
```

---

## 📸 Example Outputs

### Arc Scanning
![Arc Scanning 3D](figures/arc_scanning_3d_visualization.png)

### Layered Spiral
![Layered Spiral 3D](figures/layered_spiral_3d.png)

### Campaign Overview
![Campaign Flowchart](figures/professional_campaign_flowchart.png)

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 📧 Contact

For questions or collaboration:
- **Project Lead:** Ziyan Lei
- **Institution:** University of Bristol, School of Civil, Aerospace and Design Engineering
- **Course:** Aerial Robotics (AENGM0073)

---

## 🙏 Acknowledgments

- SRTM elevation data: NASA Shuttle Radar Topography Mission
- Plume modeling: Based on Riddell et al. (2025) framework
- Volcanic context: Lascar Volcano monitoring campaigns

---

## 📚 Citations

If you use this work in your research, please cite:

```bibtex
@software{lascar_mission_planning_2025,
  author = {Lei, Ziyan},
  title = {Autonomous UAV Mission Planning for Lascar Volcano Gas Sampling},
  year = {2025},
  institution = {University of Bristol},
  url = {https://github.com/yourusername/lascar-volcano-mission-planning}
}
```

---

**Last Updated:** December 2025
