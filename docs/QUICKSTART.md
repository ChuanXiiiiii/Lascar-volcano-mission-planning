# Quick Start Guide

## Installation

```bash
# Navigate to project directory
cd lascar-volcano-mission-planning

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Run Arc Scanning

```bash
cd src/arc_scanning
python arc_scanning_planner.py
```

Expected output:
- Console: Coverage analysis with zone classification
- Files: 3 PNG visualizations in current directory

## Run Layered Spiral

```bash
cd src/layered_spiral
python layered_spiral_planner.py
```

Expected output:
- Console: Layer-by-layer statistics
- Files: 3 PNG visualizations + mission.txt waypoint file

## Viewing Results

All generated figures are saved to:
- `src/arc_scanning/*.png`
- `src/layered_spiral/*.png`
- Can also be found in `figures/` directory

## Customization

Edit parameters at top of each planner file:

**arc_scanning_planner.py:**
```python
FLIGHT_ALT = 4500        # Altitude (m)
NUM_ARCS = 5             # Number of arcs
ARC_SPACING = 500        # Arc spacing (m)
```

**layered_spiral_planner.py:**
```python
NUM_LAYERS = 5           # Altitude layers
MIN_ALTITUDE = 4200      # Bottom (m)
MAX_ALTITUDE = 5500      # Top (m)
```

## Troubleshooting

**GDAL not found:**
```bash
# macOS
brew install gdal
pip install gdal

# Ubuntu
sudo apt-get install gdal-bin python3-gdal
```

**Missing terrain data:**
- Ensure `data/output_SRTMGL1.tif` exists
- Update path in planner if moved

## Next Steps

1. Review generated figures
2. Compare arc vs spiral coverage
3. Export waypoints for flight controller
4. Customize parameters for your mission
