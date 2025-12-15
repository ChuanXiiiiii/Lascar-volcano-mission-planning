# File Inventory

Complete list of files in the repository with descriptions.

## 📄 Root Files

| File | Purpose | Size |
|------|---------|------|
| `README.md` | Main project documentation | 6.2 KB |
| `LICENSE` | MIT License | 1.1 KB |
| `requirements.txt` | Python dependencies | 85 B |
| `CHANGELOG.md` | Version history | 1.3 KB |
| `PROJECT_SUMMARY.md` | Project overview | 3.8 KB |
| `.gitignore` | Git exclusions | ~500 B |
| `verify_installation.py` | Setup verification script | 3.3 KB |

## 📁 src/ - Source Code

### src/arc_scanning/
- `arc_scanning_planner.py` - Arc scanning algorithm (~1000 lines)
- `README.md` - Algorithm documentation

### src/layered_spiral/
- `layered_spiral_planner.py` - Layered spiral algorithm (~600 lines)
- `README.md` - Algorithm documentation

### src/utils/
- `mission_utils.py` - Shared utility functions (~200 lines)

### src/
- `__init__.py` - Package initialization

## 📊 data/ - Terrain Data

| File | Description | Size |
|------|-------------|------|
| `output_SRTMGL1.tif` | SRTM elevation GeoTIFF | ~30 MB |

## 🖼️ figures/ - Generated Outputs

### Arc Scanning Outputs
1. `arc_scanning_3d_visualization.png` - 3D path + plume coverage
2. `arc_scanning_wind_field.png` - Wind environment analysis  
3. `arc_scanning_terrain.png` - Terrain profile
4. `arc_scanning_vtol_energy_comparison.png` - Energy analysis

### Layered Spiral Outputs
5. `layered_spiral_3d.png` - Multi-layer 3D visualization
6. `altitude_profile.png` - Step-stare altitude progression
7. `method_comparison.png` - Algorithm comparison chart

### Campaign Planning
8. `professional_campaign_flowchart.png` - Mission workflow diagram

## 📚 docs/ - Documentation

| File | Content | Words |
|------|---------|-------|
| `QUICKSTART.md` | Installation guide | ~400 |
| `TECHNICAL.md` | Algorithm details | ~2000 |

## 💡 examples/ - Usage Examples

1. `arc_scanning_example.py` - Basic arc scanning usage
2. `layered_spiral_custom.py` - Custom parameter example

---

## File Count Summary

| Category | Count |
|----------|-------|
| Python Scripts | 5 |
| Markdown Docs | 6 |
| Configuration | 3 |
| Data Files | 1 |
| Figure Outputs | 8 |
| **TOTAL** | **23 files** |

## Size Summary

| Category | Size |
|----------|------|
| Source Code | ~15 KB |
| Documentation | ~15 KB |
| Data (GeoTIFF) | ~30 MB |
| Figures (PNG) | ~2.5 MB |
| **TOTAL** | **~32.5 MB** |

---

**Note:** File sizes are approximate. Actual sizes may vary slightly.

**Last Updated:** December 14, 2025
