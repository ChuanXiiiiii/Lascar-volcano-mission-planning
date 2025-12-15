# Algorithm Technical Documentation

## 1. Arc Scanning Algorithm

### Purpose
Quantify volcanic gas flux by flying perpendicular transects across the plume.

### Method
1. **Geometry**: Concentric circular arcs centered at volcano vent
2. **Orientation**: Perpendicular to prevailing wind direction
3. **Coverage**: Multiple arcs at varying distances (800m - 2800m from vent)

### Key Equations

**Arc Generation:**
```
θ_start = plume_direction - arc_width/2
θ_end = plume_direction + arc_width/2
points = linspace(θ_start, θ_end, num_points)

For each arc radius r:
  lon = vent_lon + r * cos(θ) / 111320
  lat = vent_lat + r * sin(θ) / 111320
```

**Flux Calculation:**
```
Φ = ∫ C(s) · U_perp · ds

Where:
  C(s) = concentration along arc
  U_perp = wind speed perpendicular to arc
  ds = differential arc length
```

### Parameters

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| Flight Altitude | 4500m AMSL | Above plume top, below aircraft ceiling |
| Number of Arcs | 5 | Trade-off: coverage vs. flight time |
| Arc Spacing | 500m | Matches plume dispersion gradient |
| Points per Arc | 7 | Sufficient spatial resolution |
| Terrain Clearance | 300m | Safety margin for turbulence |

### Plume Zone Classification

Three zones based on distance from plume centerline:

1. **Core Zone** (≤500m): High SO₂ concentration
2. **Transition Zone** (500-1500m): Mixed gases, gradient region  
3. **Edge Zone** (>1500m): CO₂ dominant, diluted

### Output Metrics

- **Total waypoints**: 36
- **Flight distance**: ~45 km
- **Estimated time**: 50 minutes
- **Coverage quality**: Good (61% transition zone sampling)

---

## 2. Layered Spiral Algorithm

### Purpose
Build 3D concentration tomography by sampling at multiple altitudes.

### Method
1. **Vertical Stratification**: 5 discrete altitude layers
2. **Spiral Pattern**: Expanding radius at each layer
3. **Step-Stare**: Complete one revolution before ascending

### Key Equations

**Layer Heights:**
```
h_i = h_min + (i-1) * (h_max - h_min) / (n_layers - 1)

For i = 1, 2, ..., n_layers
```

**Spiral Coordinates:**
```
For each layer i:
  For angle θ in [0, 2π]:
    r(θ) = r_max * (1 - exp(-k*θ))  # Exponential expansion
    
    lon = vent_lon + r(θ) * cos(θ) / 111320
    lat = vent_lat + r(θ) * sin(θ) / 111320
    alt = h_i
```

**Wind Drift Correction:**
```
center_offset = wind_velocity * time_to_altitude
spiral_center = vent_position + center_offset
```

### Parameters

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| Minimum Altitude | 4200m | Above local terrain |
| Maximum Altitude | 5500m | Above plume top |
| Number of Layers | 5 | Balance vertical resolution vs. time |
| Points per Layer | 12 | Full 360° coverage (30° spacing) |
| Max Spiral Radius | 3000m | Encompasses full plume width |

### Altitude Layer Design

```
Layer 1:  4200m  (Base - near vent emission)
Layer 2:  4525m  (Lower plume body)
Layer 3:  4850m  (Mid plume - mixing zone)
Layer 4:  5175m  (Upper plume - dilution)
Layer 5:  5500m  (Above plume - background)
```

### Output Metrics

- **Total waypoints**: 72 (12 per layer × 5 layers + transitions)
- **Flight distance**: ~60 km
- **Estimated time**: 2.5 hours
- **Coverage**: 3D volumetric, 40% higher than arc scanning

---

## 3. Terrain Integration

### Data Source
SRTM (Shuttle Radar Topography Mission) 1 arc-second resolution (~30m)

### Processing
```python
terrain_data = gdal.Open('output_SRTMGL1.tif')
elevation = terrain_data.ReadAsArray()

# Get elevation at any lat/lon
row = int((lat - bounds[2]) / resolution)
col = int((lon - bounds[0]) / resolution)
elev = elevation[row, col]
```

### Safety Constraints
```
minimum_flight_altitude = max(
    terrain_elevation + 300m,  # Clearance
    plume_base_altitude        # Scientific requirement
)
```

### Collision Avoidance
- Pre-flight: Check all waypoints against terrain
- Runtime: Abort if GPS drift detected toward terrain
- Contingency: Immediate climb to safe altitude

---

## 4. Wind Field Model

### Horizontal Wind
Simplified Andean westerly model:
```
U_wind = 15 m/s  (west to east, 270°)
Plume direction = 90° (eastward drift)
```

### Vertical Wind Profile
Power law approximation:
```
U(z) = U_ref * (z / z_ref)^α

Where:
  U_ref = 10 m/s at z_ref = 4000m
  α = 0.15 (typical for mountainous terrain)
```

### Path Adaptation
- Arc scanning: Rotate arc center to remain perpendicular
- Layered spiral: Offset spiral center downwind at higher altitudes

---

## 5. Performance Comparison

| Aspect | Arc Scanning | Layered Spiral |
|--------|--------------|----------------|
| **Coverage Dimension** | 2D (horizontal) | 3D (volumetric) |
| **Scientific Goal** | Flux quantification | Process understanding |
| **Waypoint Count** | 36 | 72 |
| **Flight Duration** | Short (~50 min) | Long (~2.5 hrs) |
| **Energy Efficiency** | High | Moderate |
| **Data Richness** | Moderate | High |
| **Risk Exposure** | Low (remote from vent) | Higher (overfly vent) |
| **Best Use Case** | Daily monitoring | Detailed campaign |

---

## 6. Validation & Testing

### Simulation Environment
- Python-based geometric path planning
- SRTM terrain collision detection
- Simplified plume dispersion model

### Key Tests
1. ✓ Terrain clearance maintained at all waypoints
2. ✓ Wind adaptation keeps paths within plume
3. ✓ Energy budget within battery limits
4. ✓ ArduPilot waypoint file format validated

### Known Limitations
- Wind model is steady-state (no turbulence)
- Plume is modeled as Gaussian (not real-time)
- No dynamic obstacle avoidance (assumes clear airspace)

---

## 7. Future Enhancements

1. **Real-time wind sensing**: Update path based on onboard anemometer
2. **Dynamic plume tracking**: Use gas sensor feedback to adjust coverage
3. **Multi-UAV coordination**: Simultaneous arc + spiral sampling
4. **Machine learning**: Optimize waypoint placement from past missions

---

**Document Version:** 1.0  
**Last Updated:** December 2025  
**Author:** Ziyan Lei, University of Bristol
