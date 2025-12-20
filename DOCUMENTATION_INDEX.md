# Documentation Index

**Lascar Volcano UAV Mission Planning**  
*Complete navigation guide to all documentation resources*

---

## Quick Navigation

### For First-Time Users
1. **[README.md](README.md)** - Start here for project overview and setup
2. **[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** - Fast lookup for common tasks
3. **[Quick Start Guide](docs/QUICKSTART.md)** - Step-by-step installation

### For Developers
1. **[Technical Documentation](docs/TECHNICAL.md)** - Algorithm details and scientific background
2. **[API Reference](#module-documentation)** - Code structure and functions
3. **[Examples](#examples-documentation)** - Working code samples

### For Researchers
1. **[Algorithm Comparison](#algorithm-documentation)** - Arc Scanning vs Layered Spiral
2. **[VTOL Optimization](#vtol-optimization)** - Energy efficiency analysis
3. **[Scientific Background](docs/TECHNICAL.md)** - Volcanic gas sampling methodology

---

## Core Documentation

### Main Documentation Files

| Document | Description | Target Audience | Complexity |
|----------|-------------|-----------------|------------|
| **[README.md](README.md)** | Project overview, features, and installation guide | Everyone | Beginner |
| **[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** | Code architecture, command reference, troubleshooting | Developers | Intermediate |
| **[docs/QUICKSTART.md](docs/QUICKSTART.md)** | Installation and first-run guide | New Users | Beginner |
| **[docs/TECHNICAL.md](docs/TECHNICAL.md)** | Algorithm details, math equations, scientific background | Researchers | Advanced |

---

## Module Documentation

### Algorithm Modules

#### Arc Scanning
- **Location**: `src/arc_scanning/`
- **README**: [src/arc_scanning/README.md](src/arc_scanning/README.md)
- **Main Script**: [arc_scanning_planner.py](src/arc_scanning/arc_scanning_planner.py)
- **Purpose**: Fast horizontal transects for flux quantification
- **Key Features**: 
  - 36 waypoints across 5 concentric arcs
  - Single altitude layer (4500m)
  - ~50 minute flight time
  - Optimized for SO₂ flux measurements

#### Layered Spiral
- **Location**: `src/layered_spiral/`
- **README**: [src/layered_spiral/README.md](src/layered_spiral/README.md)
- **Main Script**: [layered_spiral_planner.py](src/layered_spiral/layered_spiral_planner.py)
- **Purpose**: 3D volumetric sampling for concentration tomography
- **Key Features**: 
  - 72 waypoints across 5 altitude layers
  - Multi-layer coverage (4200-5500m)
  - ~2.5 hour flight time
  - Comprehensive vertical profiling

### Utility Modules

#### Mission Utilities
- **Location**: `src/utils/mission_utils.py`
- **Functions**:
  - `haversine_distance()` - Calculate distances between GPS coordinates
  - `calculate_bearing()` - Compute flight bearings
  - `estimate_flight_time()` - Mission duration estimation
  - `check_terrain_clearance()` - Verify safe altitudes

#### VTOL Optimization
- **Location**: `src/utils/vtol_optimization.py`
- **Purpose**: Energy-efficient path optimization for fixed-wing VTOL aircraft
- **Key Classes**:
  - `FlightMode` - Enum for HOVER/CLIMB/CRUISE/DESCENT
  - `VTOLConfig` - Aircraft performance parameters
  - `Waypoint3D` - Enhanced waypoint with flight mode
  - `VTOLPathOptimizer` - Main optimization engine
- **Features**:
  - Hover sampling point insertion
  - GPS stabilization management
  - Energy budget calculation
  - Mode transition optimization

---

## Examples Documentation

### Usage Examples

| Example | Purpose | Output | Complexity |
|---------|---------|--------|------------|
| **[arc_scanning_example.py](examples/arc_scanning_example.py)** | Basic arc scanning usage | 3D visualization | Beginner |
| **[layered_spiral_custom.py](examples/layered_spiral_custom.py)** | Custom parameter configuration | Custom mission profile | Intermediate |
| **[arc_scanning_with_vtol.py](examples/arc_scanning_with_vtol.py)** | Arc scanning + VTOL optimization | Energy analysis (4-panel) | Advanced |
| **[layered_spiral_with_vtol.py](examples/layered_spiral_with_vtol.py)** | Layered spiral + VTOL optimization | Energy analysis (4-panel) | Advanced |
| **[vtol_algorithm_comparison.py](examples/vtol_algorithm_comparison.py)** | Compare both algorithms | 7-metric comparison chart | Advanced |

### Example Output Files

Generated visualizations are saved to `figures/`:
- `arc_scanning_3d_visualization.png` - 3D flight path with terrain
- `arc_scanning_wind_field.png` - Wind environment analysis
- `layered_spiral_3d.png` - Multi-layer spiral visualization
- `altitude_profile.png` - Vertical profile chart
- `arc_scanning_vtol_energy_analysis.png` - VTOL energy metrics
- `layered_spiral_vtol_energy_analysis.png` - Multi-layer energy analysis

---

## Configuration Files

| File | Purpose | Format |
|------|---------|--------|
| **[requirements.txt](requirements.txt)** | Python dependencies | pip format |
| **[.gitignore](.gitignore)** | Version control exclusions | Git format |
| **[LICENSE](LICENSE)** | MIT License | Plain text |

---

## Code Structure Reference

### Directory Tree
```
lascar-volcano-mission-planning/
├── README.md                          # Main documentation
├── QUICK_REFERENCE.md                 # Quick lookup guide
├── DOCUMENTATION_INDEX.md             # This file
├── requirements.txt                   # Dependencies
├── verify_installation.py             # Installation checker
├── quick_test.sh                      # Quick test script
│
├── src/                               # Source code
│   ├── arc_scanning/                  # Arc scanning module
│   │   ├── README.md                  # Arc scanning docs
│   │   └── arc_scanning_planner.py    # Main algorithm
│   ├── layered_spiral/                # Layered spiral module
│   │   ├── README.md                  # Layered spiral docs
│   │   └── layered_spiral_planner.py  # Main algorithm
│   └── utils/                         # Shared utilities
│       ├── mission_utils.py           # Mission calculations
│       └── vtol_optimization.py       # VTOL optimization
│
├── examples/                          # Usage examples
│   ├── arc_scanning_example.py        # Basic arc example
│   ├── arc_scanning_with_vtol.py      # Arc + VTOL
│   ├── layered_spiral_custom.py       # Custom spiral
│   ├── layered_spiral_with_vtol.py    # Spiral + VTOL
│   └── vtol_algorithm_comparison.py   # Algorithm comparison
│
├── docs/                              # Additional documentation
│   ├── QUICKSTART.md                  # Quick start guide
│   └── TECHNICAL.md                   # Technical details
│
├── data/                              # Terrain data
│   └── output_SRTMGL1.tif             # SRTM GeoTIFF
│
└── figures/                           # Generated outputs
    └── (Generated PNG files)
```

---

## Quick Start Commands

### Installation
```bash
# Clone repository
git clone https://github.com/ChuanXiiiiii/Lascar-volcano-mission-planning.git
cd Lascar-volcano-mission-planning

# Install dependencies
pip install -r requirements.txt

# Verify installation
python verify_installation.py
```

### Run Algorithms

#### Pure Algorithm Mode (No VTOL)
```bash
# Arc Scanning
python src/arc_scanning/arc_scanning_planner.py

# Layered Spiral
python src/layered_spiral/layered_spiral_planner.py
```

#### VTOL Optimization Mode
```bash
# Arc Scanning with VTOL
python examples/arc_scanning_with_vtol.py

# Layered Spiral with VTOL
python examples/layered_spiral_with_vtol.py

# Compare Both Algorithms
python examples/vtol_algorithm_comparison.py
```

---

## Algorithm Documentation

### Arc Scanning Algorithm

**Scientific Basis**: Horizontal transects across volcanic plume  
**Best For**: Flux quantification, rapid assessment  
**Documentation**: [src/arc_scanning/README.md](src/arc_scanning/README.md)

#### Key Parameters
```python
FLIGHT_ALT = 4500        # Fixed altitude (m AMSL)
NUM_ARCS = 5             # Number of concentric arcs
ARC_SPACING = 500        # Spacing between arcs (m)
POINTS_PER_ARC = 7       # Sampling density
PLUME_BEARING = 90       # East-facing plume
```

#### Mission Metrics
- **Waypoints**: 36 (pure) → 59 (VTOL optimized)
- **Flight Time**: ~50 minutes
- **Distance**: ~45 km
- **Coverage**: Horizontal cross-sections
- **Energy**: 21.3 Wh → 753.4 Wh (with VTOL)

### Layered Spiral Algorithm

**Scientific Basis**: 3D volumetric sampling for tomography  
**Best For**: Detailed concentration mapping, vertical profiling  
**Documentation**: [src/layered_spiral/README.md](src/layered_spiral/README.md)

#### Key Parameters
```python
MIN_ALTITUDE = 4200      # Bottom layer (m AMSL)
MAX_ALTITUDE = 5500      # Top layer (m AMSL)
NUM_LAYERS = 5           # Altitude layers
POINTS_PER_LAYER = 12    # Samples per layer
SPIRAL_RADIUS_MAX = 3000 # Maximum radius (m)
```

#### Mission Metrics
- **Waypoints**: 72 (pure) → 125 (VTOL optimized)
- **Flight Time**: ~2.5 hours
- **Distance**: ~65 km
- **Coverage**: 3D volumetric (5 layers)
- **Energy**: 71.1 Wh → 2360.9 Wh (with VTOL)

### Algorithm Comparison

| Metric | Arc Scanning | Layered Spiral |
|--------|--------------|----------------|
| **Waypoints** | 36 | 72 |
| **Flight Time** | ~50 min | ~2.5 hrs |
| **Altitude Layers** | 1 (4500m) | 5 (4200-5500m) |
| **Coverage Type** | Horizontal | 3D Volumetric |
| **Energy** | Low | Moderate |
| **Best For** | Flux calculations | Tomography |
| **Data Type** | Cross-sectional | Full 3D field |

---

## VTOL Optimization

### Overview
The VTOL optimization module adapts pure path planning algorithms for fixed-wing VTOL (Vertical Takeoff and Landing) aircraft, adding:
- Hover sampling points for precise measurements
- GPS stabilization periods between layers
- Energy budget calculations
- Flight mode management (HOVER/CLIMB/CRUISE/DESCENT)

### Documentation
- **Main Module**: [src/utils/vtol_optimization.py](src/utils/vtol_optimization.py)
- **Arc Example**: [examples/arc_scanning_with_vtol.py](examples/arc_scanning_with_vtol.py)
- **Spiral Example**: [examples/layered_spiral_with_vtol.py](examples/layered_spiral_with_vtol.py)

### Key Features

#### Energy Analysis (4-Panel Output)
1. **Energy Metrics Comparison** - Bar chart comparing original vs VTOL
2. **Battery Energy Allocation** - Stacked bar showing energy distribution
3. **Mission Time Breakdown** - Table with total/hover/cruise times
4. **Efficiency Metrics** - Hover time, average power, energy margin

#### Performance Parameters
```python
cruise_speed = 15.0         # m/s
hover_power = 65.0          # Watts
cruise_power = 40.0         # Watts
mode_switch_time = 3.0      # seconds
gps_stabilize_time = 2.0    # seconds
```

### Optimization Results

#### Arc Scanning + VTOL
- Waypoints: 36 → 59 (+23 hover points)
- Energy: 21.3 Wh → 753.4 Wh
- Added: Precision sampling in high-concentration zones

#### Layered Spiral + VTOL
- Waypoints: 72 → 125 (+53 GPS stabilization points)
- Energy: 71.1 Wh → 2360.9 Wh
- Added: Inter-layer stabilization, mode transitions

---

## Testing & Verification

### Quick Tests
```bash
# Run quick test suite
./quick_test.sh

# Verify installation
python verify_installation.py
```

### Expected Outputs
```
✓ Arc Scanning: 36 waypoints
✓ Layered Spiral: 72 waypoints
✓ VTOL Optimizer: Ready
✓ All modules loaded successfully
```

---

## Troubleshooting Guide

### Common Issues

#### Import Errors
```python
ModuleNotFoundError: numpy
```
**Solution**: Install dependencies
```bash
pip install -r requirements.txt
```

#### Missing Terrain Data
```python
FileNotFoundError: output_SRTMGL1.tif
```
**Solution**: Ensure terrain file exists in `data/` directory

#### GDAL/Rasterio Issues
```python
GDAL error: Unable to open file
```
**Solution**: Use alternative GeoTIFF backend
```bash
pip install tifffile imagecodecs rasterio
```

### Getting Help
- Check **[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** for common commands
- Review **[examples/](examples/)** for working code
- Ensure all dependencies are installed

---

## Additional Resources

### Scientific Background
- **Volcanic Gas Monitoring**: See [docs/TECHNICAL.md](docs/TECHNICAL.md)
- **Mission Parameters**: Lascar Volcano, Chile (23.37°S, 67.73°W)
- **Elevation**: 5592m AMSL summit
- **Prevailing Wind**: West to East (270° → 90°)

### Data Sources
- **Terrain Data**: SRTM GeoTIFF (30m resolution)
- **Location**: `data/output_SRTMGL1.tif`
- **Format**: LZW-compressed GeoTIFF
- **Coverage**: ~20 km² around Lascar Volcano

### Dependencies
```
Python 3.8+
numpy >= 1.21.0
matplotlib >= 3.5.0
tifffile >= 2025.0
imagecodecs >= 2025.0
rasterio >= 1.3.0 (optional)
```

---

## Reading Order Recommendations

### For New Users
1. [README.md](README.md) - Project overview
2. [docs/QUICKSTART.md](docs/QUICKSTART.md) - Installation guide
3. [examples/arc_scanning_example.py](examples/arc_scanning_example.py) - First example
4. [QUICK_REFERENCE.md](QUICK_REFERENCE.md) - Command reference

### For Developers
1. [README.md](README.md) - Architecture overview
2. [QUICK_REFERENCE.md](QUICK_REFERENCE.md) - Code structure
3. [src/arc_scanning/README.md](src/arc_scanning/README.md) - Algorithm details
4. [src/utils/vtol_optimization.py](src/utils/vtol_optimization.py) - API reference

### For Researchers
1. [docs/TECHNICAL.md](docs/TECHNICAL.md) - Scientific background
2. [src/arc_scanning/README.md](src/arc_scanning/README.md) - Arc scanning theory
3. [src/layered_spiral/README.md](src/layered_spiral/README.md) - Spiral sampling theory
4. [examples/vtol_algorithm_comparison.py](examples/vtol_algorithm_comparison.py) - Performance comparison

---

## Contact & Support

**Project Lead**: Ziyan Lei  
**Institution**: University of Bristol, School of Engineering Mathematics and Technology  
**Course**: Aerial Robotics (AENGM0073)

### Repository
- **GitHub**: [ChuanXiiiiii/Lascar-volcano-mission-planning](https://github.com/ChuanXiiiiii/Lascar-volcano-mission-planning)
- **License**: MIT License (see [LICENSE](LICENSE))

---

## Citation

If you use this work in your research, please cite:

```bibtex
@software{lascar_mission_planning_2025,
  author = {Lei, Ziyan},
  title = {Autonomous UAV-Based Sampling and Monitoring Field Campaign Plan for Lascar Volcano, Chile},
  year = {2025},
  institution = {University of Bristol},
  url = {https://github.com/ChuanXiiiiii/Lascar-volcano-mission-planning}
}
```

---

## Version History

- **v1.0** (December 2025) - Initial release
  - Arc scanning algorithm
  - Layered spiral algorithm
  - VTOL optimization module
  - Full documentation suite

---

**Last Updated**: December 2025  
**Document Version**: 1.0  
**Status**: Complete and up-to-date

---

*This documentation index provides a comprehensive map of all documentation resources in the Lascar Volcano Mission Planning repository. For questions or suggestions, please open an issue on GitHub.*