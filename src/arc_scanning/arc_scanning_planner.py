#!/usr/bin/env python3
"""
Arc Scanning Mission Planner for Lascar Volcano
弧形扫描路径规划器 - 纯几何规划

功能：
- 生成多弧横截面采样路径（5条弧，距离火山口800-2800m）
- 3D飞行路径可视化（地形叠加）
- 风场环境可视化（安第斯西风模型）
- 羽流分区分析（Riddell分类：核心/过渡/边缘）

特点：
- 单一飞行高度（4500m AMSL）
- 快速横截面扫描
- 36个采样航点
- 地形感知避障（300m净空）

输出：
- arc_scanning_3d_visualization.png：3D路径与羽流覆盖
- arc_scanning_wind_field.png：风场与大气参数

注意：VTOL 优化请使用 examples/arc_scanning_with_vtol.py 脚本
"""

import math
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import cm
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.patches import FancyArrowPatch, Circle
from mpl_toolkits.mplot3d import proj3d
import os
import sys

# 输出目录（当前脚本所在目录）
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../figures')

try:
    from osgeo import gdal
    GDAL_AVAILABLE = True
    USE_RASTERIO = False
except ImportError:
    try:
        import rasterio
        GDAL_AVAILABLE = False
        USE_RASTERIO = True
        print("[INFO] Using rasterio to read GeoTIFF data")
    except ImportError:
        GDAL_AVAILABLE = False
        USE_RASTERIO = False
        print("[INFO] Using tifffile fallback for GeoTIFF data (no GDAL/rasterio)")

# === Lascar Volcano Parameters ===
LASCAR_LAT = -23.3700
LASCAR_LON = -67.7300
LASCAR_ALT = 5592
TARGET_ALTITUDE = 4500
PLUME_BEARING = 90  # Plume direction (East, following westerlies)
SCAN_WIDTH = 3000
TRANSECT_DIST_START = 500
TRANSECT_DIST_END = 3000
TRANSECT_SPACING = 500
HOME_LAT = -23.3886
HOME_LON = -67.7189

# Terrain file
TERRAIN_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../data/output_SRTMGL1.tif')


class Arrow3D(FancyArrowPatch):
    """3D Arrow"""
    def __init__(self, xs, ys, zs, *args, **kwargs):
        FancyArrowPatch.__init__(self, (0, 0), (0, 0), *args, **kwargs)
        self._verts3d = xs, ys, zs

    def do_3d_projection(self, renderer=None):
        xs3d, ys3d, zs3d = self._verts3d
        xs, ys, zs = proj3d.proj_transform(xs3d, ys3d, zs3d, self.axes.M)
        self.set_positions((xs[0], ys[0]), (xs[1], ys[1]))
        return np.min(zs)


def generate_mission_waypoints():
    """Generate mission waypoints with terrain-aware path planning"""
    
    def get_location_metres(origin, dNorth, dEast):
        """Calculate offset position"""
        earth_radius = 6378137.0
        dLat = dNorth / earth_radius
        dLon = dEast / (earth_radius * math.cos(math.pi * origin['lat'] / 180))
        
        newlat = origin['lat'] + (dLat * 180 / math.pi)
        newlon = origin['lon'] + (dLon * 180 / math.pi)
        return {'lat': newlat, 'lon': newlon}
    
    # Load terrain to get elevation at waypoints
    terrain_data = load_terrain_data()
    
    def get_terrain_elevation(lat, lon):
        """Get terrain elevation at given coordinates"""
        if not terrain_data:
            return LASCAR_ALT - 500  # Conservative fallback
        
        try:
            bounds = terrain_data['bounds']
            elevation = terrain_data['elevation']
            
            # Convert lat/lon to array indices
            lon_frac = (lon - bounds[0]) / (bounds[1] - bounds[0])
            lat_frac = (lat - bounds[2]) / (bounds[3] - bounds[2])
            
            col = int(lon_frac * (elevation.shape[1] - 1))
            row = int((1 - lat_frac) * (elevation.shape[0] - 1))  # Flip for image coordinates
            
            if 0 <= row < elevation.shape[0] and 0 <= col < elevation.shape[1]:
                return float(elevation[row, col])
        except:
            pass
        
        return LASCAR_ALT - 500
    
    # Home base
    home = {'lat': HOME_LAT, 'lon': HOME_LON}
    vent = {'lat': LASCAR_LAT, 'lon': LASCAR_LON}
    waypoints = []

    # Takeoff and climb from home
    home_elev = get_terrain_elevation(home['lat'], home['lon'])
    min_clearance = 300  # Minimum clearance above terrain
    climb_alt = max(TARGET_ALTITUDE, home_elev + min_clearance)
    takeoff_wp = {'lat': HOME_LAT, 'lon': HOME_LON, 'alt': home_elev + 20}
    climb_wp = {'lat': HOME_LAT, 'lon': HOME_LON, 'alt': climb_alt}
    waypoints.extend([takeoff_wp, climb_wp])

    # Approach waypoint - short transition upwind of volcano
    approach_bearing = (PLUME_BEARING + 180) % 360  # Opposite of plume
    approach_dist = 800  # Short distance for smooth transition
    rad = math.radians(approach_bearing)
    approach_wp = get_location_metres(vent, approach_dist * math.cos(rad), 
                                     approach_dist * math.sin(rad))
    approach_wp['alt'] = climb_alt
    waypoints.append(approach_wp)
    
    # Arc sampling pattern - follows plume downwind
    num_arcs = 5
    distances = np.linspace(800, 3000, num_arcs)
    
    for i, distance in enumerate(distances):
        # Arc radius increases with distance (wider sampling)
        arc_width = min(3000, 1500 + distance * 0.5)
        
        # Number of points per arc
        num_points = 5 if i < 2 else 7  # More points for distant arcs
        
        # Generate arc points perpendicular to plume direction
        rad_bearing = math.radians(PLUME_BEARING)
        center_north = distance * math.cos(rad_bearing)
        center_east = distance * math.sin(rad_bearing)
        
        # Perpendicular direction
        perp_bearing = rad_bearing + math.pi / 2
        
        # Create arc from -width/2 to +width/2
        for j in range(num_points):
            # Offset from center (-1 to +1)
            offset_frac = (j / (num_points - 1)) * 2 - 1
            offset = offset_frac * arc_width / 2
            
            # Add slight curve (parabolic shape for better coverage)
            curve_offset = -abs(offset_frac) * 200  # Pull back edges slightly
            
            wp_north = center_north + curve_offset * math.cos(rad_bearing) + offset * math.cos(perp_bearing)
            wp_east = center_east + curve_offset * math.sin(rad_bearing) + offset * math.sin(perp_bearing)
            
            wp = get_location_metres(vent, wp_north, wp_east)
            
            # Terrain-aware altitude adjustment
            terrain_elev = get_terrain_elevation(wp['lat'], wp['lon'])
            wp['alt'] = max(TARGET_ALTITUDE, terrain_elev + min_clearance)
            
            waypoints.append(wp)

    # Return leg to home: from last waypoint directly to home, maintain safe altitude
    last_wp = waypoints[-1]
    return_alt = max(last_wp['alt'], home_elev + min_clearance)
    
    # Direct return to home at safe altitude
    home_arrival = {'lat': HOME_LAT, 'lon': HOME_LON, 'alt': return_alt}
    landing_wp = {'lat': HOME_LAT, 'lon': HOME_LON, 'alt': home_elev + 5}
    waypoints.extend([home_arrival, landing_wp])
    
    return waypoints


def load_terrain_data():
    """Load terrain data from SRTM GeoTIFF"""
    
    # Try tifffile as a lightweight fallback when GDAL/rasterio are missing
    if not USE_RASTERIO and not GDAL_AVAILABLE:
        try:
            import tifffile
            try:
                import imagecodecs  # Ensures LZW/DEFLATE decoding is available
            except Exception:
                print("[WARNING] tifffile fallback needs `imagecodecs` for compressed GeoTIFF; install with `pip install imagecodecs`")

            with tifffile.TiffFile(TERRAIN_FILE) as tif:
                elevation = tif.asarray()
                tags = tif.pages[0].tags
                scale_tag = tags.get('ModelPixelScaleTag')
                tie_tag = tags.get('ModelTiepointTag')
                if scale_tag and tie_tag:
                    scale = scale_tag.value
                    tie = tie_tag.value
                    min_lon = tie[3]
                    max_lat = tie[4]
                    pixel_width = scale[0]
                    pixel_height = scale[1]
                    cols = elevation.shape[1]
                    rows = elevation.shape[0]
                    max_lon = min_lon + cols * pixel_width
                    min_lat = max_lat - rows * pixel_height
                    return {
                        'elevation': elevation,
                        'bounds': (min_lon, max_lon, min_lat, max_lat),
                        'transform': None
                    }
        except Exception as e:
            print(f"[WARNING] Unable to load terrain with tifffile: {e}")
            return None

    # Try rasterio first (more reliable on macOS)
    if USE_RASTERIO:
        try:
            import rasterio
            with rasterio.open(TERRAIN_FILE) as dataset:
                elevation = dataset.read(1)
                bounds = dataset.bounds
                
                return {
                    'elevation': elevation,
                    'bounds': (bounds.left, bounds.right, bounds.bottom, bounds.top),
                    'transform': dataset.transform
                }
        except Exception as e:
            print(f"[WARNING] Unable to load terrain with rasterio: {e}")
            return None
    
    # Fallback to GDAL
    if GDAL_AVAILABLE:
        try:
            from osgeo import gdal
            dataset = gdal.Open(TERRAIN_FILE)
            if dataset is None:
                return None
            
            band = dataset.GetRasterBand(1)
            elevation = band.ReadAsArray()
            geotransform = dataset.GetGeoTransform()
            
            # Extract region
            min_lon = geotransform[0]
            max_lat = geotransform[3]
            pixel_width = geotransform[1]
            pixel_height = geotransform[5]
            
            cols = dataset.RasterXSize
            rows = dataset.RasterYSize
            
            max_lon = min_lon + cols * pixel_width
            min_lat = max_lat + rows * pixel_height
            
            return {
                'elevation': elevation,
                'bounds': (min_lon, max_lon, min_lat, max_lat),
                'geotransform': geotransform
            }
        except Exception as e:
            print(f"[WARNING] Unable to load terrain with GDAL: {e}")
            return None
    
    return None


def create_synthetic_terrain(bounds, resolution=100):
    """创建合成地形（当GDAL不可用时）"""
    min_lon, max_lon, min_lat, max_lat = bounds
    
    lons = np.linspace(min_lon, max_lon, resolution)
    lats = np.linspace(min_lat, max_lat, resolution)
    LON, LAT = np.meshgrid(lons, lats)
    
    # 简化的火山锥模型
    dist_to_vent = np.sqrt((LON - LASCAR_LON)**2 + (LAT - LASCAR_LAT)**2)
    dist_to_vent_km = dist_to_vent * 111  # 度转公里
    
    # 高斯型火山锥
    elevation = LASCAR_ALT * np.exp(-(dist_to_vent_km**2) / 0.5)
    elevation += 3000  # 基础高度
    
    return LON, LAT, elevation


def simulate_plume_structure(waypoints):
    """模拟羽流结构（基于Riddell模型）"""
    
    plume_zones = []
    
    for wp in waypoints:
        # 计算距火山口的距离
        dlat = wp['lat'] - LASCAR_LAT
        dlon = wp['lon'] - LASCAR_LON
        distance = math.sqrt(dlat**2 + dlon**2) * 111000  # 米
        
        # 计算横向偏移
        bearing_to_wp = math.degrees(math.atan2(dlon, dlat))
        cross_wind_offset = abs((bearing_to_wp - PLUME_BEARING + 180) % 360 - 180)
        
        # 羽流分类
        if cross_wind_offset < 15 and distance < 1000:
            zone = 'core'  # 核心：高温SO2
            color = 'red'
            marker = 'o'
        elif cross_wind_offset < 30:
            zone = 'transition'  # 过渡区
            color = 'orange'
            marker = 's'
        else:
            zone = 'edge'  # 边缘：低温CO2
            color = 'blue'
            marker = '^'
        
        plume_zones.append({
            'wp': wp,
            'zone': zone,
            'color': color,
            'marker': marker,
            'distance': distance,
            'offset': cross_wind_offset
        })
    
    return plume_zones


def visualize_mission_3d():
    """3D mission visualization"""
    
    print("[Generating 3D mission visualization...]")
    
    # Generate waypoints
    waypoints = generate_mission_waypoints()
    print(f"  • Waypoint count: {len(waypoints)}")
    
    # Plume analysis
    plume_zones = simulate_plume_structure(waypoints)
    
    # Create figure
    fig = plt.figure(figsize=(18, 12))
    
    # === 3D view ===
    ax1 = fig.add_subplot(221, projection='3d')
    
    # Load or create terrain
    terrain_data = load_terrain_data()
    
    if terrain_data:
        print("  • Using real SRTM terrain")
        elevation = terrain_data['elevation']
        bounds = terrain_data['bounds']
        
        # 降采样
        stride = max(1, elevation.shape[0] // 100)
        elev_down = elevation[::stride, ::stride]
        
        lons = np.linspace(bounds[0], bounds[1], elev_down.shape[1])
        lats = np.linspace(bounds[2], bounds[3], elev_down.shape[0])
        LON, LAT = np.meshgrid(lons, lats)
        
        ax1.plot_surface(LON, LAT, elev_down, cmap='terrain', 
                        alpha=0.6, antialiased=True, zorder=1)
    else:
        print("  • Using synthetic terrain model")
        bounds = (LASCAR_LON - 0.1, LASCAR_LON + 0.1,
                 LASCAR_LAT - 0.1, LASCAR_LAT + 0.1)
        LON, LAT, elevation = create_synthetic_terrain(bounds)
        
        ax1.plot_surface(LON, LAT, elevation, cmap='terrain', 
                        alpha=0.6, antialiased=True, zorder=1)
    
    # Draw flight path (colored by plume zone) - render above terrain
    for i, zone in enumerate(plume_zones):
        wp = zone['wp']
        # Scatter waypoints with highest z-order
        ax1.scatter([wp['lon']], [wp['lat']], [wp['alt']], 
                   c=zone['color'], marker=zone['marker'], 
                   s=60, edgecolors='black', linewidth=0.5, alpha=0.95, zorder=100)
        
        # Connect waypoints with lines
        if i > 0:
            prev_wp = plume_zones[i-1]['wp']
            ax1.plot([prev_wp['lon'], wp['lon']], 
                    [prev_wp['lat'], wp['lat']],
                    [prev_wp['alt'], wp['alt']],
                    'b-', linewidth=2, alpha=0.8, zorder=99)
    
    # Volcano vent - render on top
    ax1.scatter([LASCAR_LON], [LASCAR_LAT], [LASCAR_ALT], 
               c='black', marker='^', s=200, label='Lascar Vent',
               edgecolors='red', linewidth=2, zorder=101)
    
    # 羽流方向箭头
    plume_len = 0.03
    plume_end_lat = LASCAR_LAT + plume_len * math.cos(math.radians(PLUME_BEARING))
    plume_end_lon = LASCAR_LON + plume_len * math.sin(math.radians(PLUME_BEARING))
    
    arrow = Arrow3D([LASCAR_LON, plume_end_lon], 
                   [LASCAR_LAT, plume_end_lat],
                   [LASCAR_ALT, LASCAR_ALT + 500],
                   mutation_scale=20, lw=3, arrowstyle='-|>', 
                   color='gray', alpha=0.7)
    ax1.add_artist(arrow)
    
    ax1.set_xlabel('Longitude (°)', fontsize=10)
    ax1.set_ylabel('Latitude (°)', fontsize=10)
    ax1.set_zlabel('Altitude (m AMSL)', fontsize=10)
    ax1.set_title('Lascar Volcano 3D Flight Path', fontsize=12, fontweight='bold')
    ax1.view_init(elev=25, azim=45)
    
    # === 俯视图（羽流分区） ===
    ax2 = fig.add_subplot(222)
    
    # 地形等高线
    if terrain_data or True:
        if not terrain_data:
            LON, LAT, elevation = create_synthetic_terrain(bounds, 50)
        
        contour = ax2.contourf(LON, LAT, elevation, levels=15, 
                              cmap='terrain', alpha=0.3)
        ax2.contour(LON, LAT, elevation, levels=10, colors='black', 
                   linewidths=0.5, alpha=0.2)
    
    # 羽流区域分类
    core_wps = [z for z in plume_zones if z['zone'] == 'core']
    trans_wps = [z for z in plume_zones if z['zone'] == 'transition']
    edge_wps = [z for z in plume_zones if z['zone'] == 'edge']
    
    if core_wps:
        lons = [z['wp']['lon'] for z in core_wps]
        lats = [z['wp']['lat'] for z in core_wps]
        ax2.scatter(lons, lats, c='red', s=40, marker='o', 
                   label=f'Core Zone (SO₂) - {len(core_wps)} points', 
                   edgecolors='darkred', linewidth=0.8, zorder=5, alpha=0.9)
    
    if trans_wps:
        lons = [z['wp']['lon'] for z in trans_wps]
        lats = [z['wp']['lat'] for z in trans_wps]
        ax2.scatter(lons, lats, c='orange', s=40, marker='s', 
                   label=f'Transition Zone - {len(trans_wps)} points', 
                   edgecolors='darkorange', linewidth=0.8, zorder=5, alpha=0.9)
    
    if edge_wps:
        lons = [z['wp']['lon'] for z in edge_wps]
        lats = [z['wp']['lat'] for z in edge_wps]
        ax2.scatter(lons, lats, c='blue', s=40, marker='^', 
                   label=f'Edge Zone (CO₂) - {len(edge_wps)} points', 
                   edgecolors='darkblue', linewidth=0.8, zorder=5, alpha=0.9)
    
    # Flight path line
    path_lons = [wp['lon'] for wp in waypoints]
    path_lats = [wp['lat'] for wp in waypoints]
    ax2.plot(path_lons, path_lats, 'b-', linewidth=1.2, alpha=0.4, zorder=3)
    
    # Volcano vent
    ax2.plot(LASCAR_LON, LASCAR_LAT, 'k^', markersize=12, 
            label='Lascar Vent', zorder=10, markeredgewidth=1.2, 
            markeredgecolor='red')
    
    # Plume direction arrow
    ax2.arrow(LASCAR_LON, LASCAR_LAT, 
             plume_end_lon - LASCAR_LON, plume_end_lat - LASCAR_LAT,
             head_width=0.002, head_length=0.003, fc='gray', ec='gray',
             linewidth=2, alpha=0.5, label='Plume Direction', zorder=4)
    
    ax2.set_xlabel('Longitude (°)')
    ax2.set_ylabel('Latitude (°)')
    ax2.set_title('Plume Sampling Coverage - Top View', fontsize=12, fontweight='bold')
    ax2.legend(loc='upper right', fontsize=9)
    ax2.grid(True, alpha=0.3)
    ax2.axis('equal')
    
    # === 剖面图（高度变化） ===
    ax3 = fig.add_subplot(223)
    
    # 计算每个航点的累计距离
    cumulative_dist = [0]
    for i in range(1, len(waypoints)):
        wp1 = waypoints[i-1]
        wp2 = waypoints[i]
        dlat = (wp2['lat'] - wp1['lat']) * 111000
        dlon = (wp2['lon'] - wp1['lon']) * 111000 * math.cos(math.radians(LASCAR_LAT))
        dist = math.sqrt(dlat**2 + dlon**2)
        cumulative_dist.append(cumulative_dist[-1] + dist)
    
    altitudes = [wp['alt'] for wp in waypoints]
    
    ax3.plot(cumulative_dist, altitudes, 'b-', linewidth=1.5, marker='o', 
            markersize=3, label='Flight Altitude', alpha=0.8)
    ax3.axhline(y=TARGET_ALTITUDE, color='g', linestyle='--', 
               linewidth=1.5, label=f'Target Altitude {TARGET_ALTITUDE}m', alpha=0.7)
    ax3.axhline(y=LASCAR_ALT, color='r', linestyle='--', 
               linewidth=1.5, label=f'Vent Altitude {LASCAR_ALT}m', alpha=0.7)
    
    # 安全裕度
    ax3.fill_between(cumulative_dist, LASCAR_ALT, TARGET_ALTITUDE, 
                     alpha=0.2, color='green', label='Safety Margin')
    
    ax3.set_xlabel('Cumulative Flight Distance (m)')
    ax3.set_ylabel('Altitude (m AMSL)')
    ax3.set_title('Flight Altitude Profile', fontsize=12, fontweight='bold')
    ax3.legend()
    ax3.grid(True, alpha=0.3)
    
    # === 统计信息 ===
    ax4 = fig.add_subplot(224)
    ax4.axis('off')
    
    # 计算统计
    total_dist = cumulative_dist[-1]
    core_count = len(core_wps)
    trans_count = len(trans_wps)
    edge_count = len(edge_wps)
    edge_ratio = edge_count / len(waypoints) * 100
    
    # Flight time estimation (assuming average speed 15m/s)
    avg_speed = 15  # m/s
    flight_time = total_dist / avg_speed / 60  # minutes
    
    stats_text = f"""
    ╔═══════════════════════════════════════════════════╗
    ║      Lascar Volcano Mission Statistics           ║
    ╠═══════════════════════════════════════════════════╣
    ║                                                   ║
    ║  [*] Volcano Parameters                           ║
    ║      Location: {LASCAR_LAT:.4f}, {LASCAR_LON:.4f}                  ║
    ║      Elevation: {LASCAR_ALT} m AMSL                           ║
    ║      Plume Direction: {PLUME_BEARING} deg                         ║
    ║                                                   ║
    ║  [>] Mission Parameters                           ║
    ║      Total Waypoints: {len(waypoints)}                                ║
    ║      Flight Distance: {total_dist:.0f} m                          ║
    ║      Estimated Time: {flight_time:.1f} minutes                    ║
    ║      Flight Altitude: {TARGET_ALTITUDE} m AMSL                    ║
    ║      Safety Margin: {TARGET_ALTITUDE - LASCAR_ALT} m below summit                  ║
    ║                                                   ║
    ║  [~] Plume Coverage                               ║
    ║      Core Zone (SO2):  {core_count:2d} pts ({core_count/len(waypoints)*100:4.1f}%)               ║
    ║      Transition Zone:  {trans_count:2d} pts ({trans_count/len(waypoints)*100:4.1f}%)             ║
    ║      Edge Zone (CO2):  {edge_count:2d} pts ({edge_ratio:4.1f}%)                ║
    ║                                                   ║
    ║  [=] Assessment                                   ║
    """
    
    if edge_ratio >= 40:
        stats_text += "║      Edge Coverage: Excellent [+]                  ║\n"
    elif edge_ratio >= 25:
        stats_text += "║      Edge Coverage: Good [+]                       ║\n"
    else:
        stats_text += "║      Edge Coverage: Insufficient [-]               ║\n"
    
    stats_text += "║                                                   ║\n"
    stats_text += "╚═══════════════════════════════════════════════════╝"
    
    ax4.text(0.05, 0.5, stats_text, fontsize=9, 
            fontfamily='monospace', verticalalignment='center',
            bbox=dict(boxstyle='round,pad=0.8', facecolor='wheat', 
                     alpha=0.8, edgecolor='gray', linewidth=1.5))
    
    plt.tight_layout()
    
    # 保存
    output_file = os.path.join(OUTPUT_DIR, 'arc_scanning_3d_visualization.png')
    plt.savefig(output_file, dpi=200, bbox_inches='tight')
    print(f"  [OK] Saved: {output_file}")
    
    plt.show()


def visualize_wind_field():
    """Visualize atmospheric environment for flight planning"""
    
    print("\n[Generating wind field visualization...]")
    
    fig = plt.figure(figsize=(16, 10))
    
    # === 左上：水平风场 + 航线叠加 ===
    ax1 = fig.add_subplot(221)
    
    # 创建网格
    x = np.linspace(-4000, 4000, 40)
    y = np.linspace(-4000, 4000, 40)
    X, Y = np.meshgrid(x, y)
    
    # 安第斯西风（从西向东）
    base_speed = 8  # m/s
    wind_dir = 0  # 东向 (0°=东, U=+8 表示向东风)
    U = base_speed * np.cos(np.radians(wind_dir)) * np.ones_like(X)
    V = base_speed * np.sin(np.radians(wind_dir)) * np.ones_like(X)
    
    # 距离火山口
    R = np.sqrt(X**2 + Y**2)
    
    # 风速场（用颜色编码）
    wind_speed = np.sqrt(U**2 + V**2)
    contourf = ax1.contourf(X, Y, wind_speed, levels=15, cmap='Blues', alpha=0.5)
    plt.colorbar(contourf, ax=ax1, label='Wind Speed (m/s)', shrink=0.8)
    
    # 风场矢量（稀疏显示）
    skip = 3
    ax1.quiver(X[::skip, ::skip], Y[::skip, ::skip], 
              U[::skip, ::skip], V[::skip, ::skip],
              alpha=0.7, color='darkblue', width=0.003, scale=100)
    
    # 叠加采样航线
    waypoints = generate_mission_waypoints()
    path_x = [(wp['lon'] - LASCAR_LON) * 111000 * np.cos(np.radians(LASCAR_LAT)) for wp in waypoints]
    path_y = [(wp['lat'] - LASCAR_LAT) * 111000 for wp in waypoints]
    ax1.plot(path_x, path_y, 'r-', linewidth=2, alpha=0.8, label='Flight Path', zorder=10)
    ax1.scatter(path_x[2:-2], path_y[2:-2], c='red', s=20, zorder=11, alpha=0.8)
    
    # 火山口
    ax1.plot(0, 0, 'k^', markersize=15, label='Lascar Vent', zorder=12, 
            markeredgewidth=2, markeredgecolor='red')
    
    # 羽流扩散区域（椭圆）
    from matplotlib.patches import Ellipse
    plume_ellipse = Ellipse((1500, 0), width=3000, height=1200, 
                           angle=0, edgecolor='orange', facecolor='yellow',
                           alpha=0.2, linewidth=2, linestyle='--', 
                           label='Plume Dispersion Zone', zorder=5)
    ax1.add_patch(plume_ellipse)
    
    ax1.set_xlabel('East-West Distance (m)', fontsize=11)
    ax1.set_ylabel('North-South Distance (m)', fontsize=11)
    ax1.set_title('Horizontal Wind Field\n(Andean Westerlies + Flight Path)', 
                 fontsize=12, fontweight='bold')
    ax1.legend(loc='upper left', fontsize=9)
    ax1.grid(True, alpha=0.3, linestyle=':')
    ax1.axis('equal')
    ax1.set_xlim(-4000, 4000)
    ax1.set_ylim(-4000, 4000)
    
    # === 右上：垂直风速剖面（东西向切面） ===
    ax2 = fig.add_subplot(222)
    
    z = np.linspace(3000, 8000, 40)
    x_section = np.linspace(-4000, 4000, 40)
    X_sec, Z_sec = np.meshgrid(x_section, z)
    
    # 水平风速随高度增加（对流层风切变）
    U_sec = base_speed * (1 + (Z_sec - LASCAR_ALT) / 1000 * 0.15)
    
    # 垂直风速（火山热上升气流）
    R_sec = np.abs(X_sec)
    W_sec = np.where((R_sec < 1000) & (X_sec > -500), 
                    3 * (1 - R_sec / 1000) * np.exp(-(Z_sec - LASCAR_ALT) / 1000), 0)
    
    # 风速场背景
    total_wind = np.sqrt(U_sec**2 + W_sec**2)
    contourf2 = ax2.contourf(X_sec, Z_sec, total_wind, levels=15, cmap='RdYlBu_r', alpha=0.6)
    plt.colorbar(contourf2, ax=ax2, label='Total Wind Speed (m/s)', shrink=0.8)
    
    # 风矢量
    skip_z = 3
    ax2.quiver(X_sec[::skip_z, ::skip_z], Z_sec[::skip_z, ::skip_z],
              U_sec[::skip_z, ::skip_z], W_sec[::skip_z, ::skip_z],
              alpha=0.7, color='black', width=0.003, scale=150)
    
    # 地形轮廓（使用真实SRTM数据，选择经过火山的南北向切片）
    terrain_data = load_terrain_data()
    if terrain_data:
        bounds = terrain_data['bounds']
        elevation = terrain_data['elevation']
        
        # 找到最接近火山经度的列索引
        lon_frac = (LASCAR_LON - bounds[0]) / (bounds[1] - bounds[0])
        vent_col_idx = int(lon_frac * (elevation.shape[1] - 1))
        
        # 提取该列（南北向剖面）
        terrain_profile = elevation[:, vent_col_idx]
        
        # 计算对应的纬度坐标并转换为相对火山口的距离（米）
        lat_coords = np.linspace(bounds[2], bounds[3], len(terrain_profile))
        terrain_y_m = (lat_coords - LASCAR_LAT) * 111000  # 转为南北距离（米）
        
        # 为了显示东西向剖面，将y坐标映射到x（假设对称）
        terrain_x_m = terrain_y_m  # 简化：用南北剖面代表东西剖面
        
        ax2.fill_between(terrain_x_m, 0, terrain_profile, color='saddlebrown', 
                        alpha=0.7, label='Terrain Profile (SRTM)', zorder=5)
    else:
        # 简化地形
        terrain_x = np.linspace(-4000, 4000, 100)
        terrain_z = 1500 * np.exp(-(terrain_x**2) / (1500**2)) + 4000
        ax2.fill_between(terrain_x, 0, terrain_z, color='saddlebrown', alpha=0.7, zorder=5)
    
    # 飞行航线高度
    ax2.plot(path_x, [wp['alt'] for wp in waypoints], 'r-', 
            linewidth=2.5, label='Flight Altitude', zorder=10)
    ax2.scatter(path_x[2:-2], [wp['alt'] for wp in waypoints[2:-2]], 
               c='red', s=30, zorder=11, edgecolors='darkred', linewidth=0.5)
    
    # 参考线
    ax2.axhline(y=TARGET_ALTITUDE, color='green', linestyle='--', 
               linewidth=1.5, label=f'Target Alt {TARGET_ALTITUDE}m', alpha=0.7)
    ax2.axhline(y=LASCAR_ALT, color='orange', linestyle='--', 
               linewidth=1.5, label=f'Vent Alt {LASCAR_ALT}m', alpha=0.7)
    
    ax2.set_xlabel('East-West Distance (m)', fontsize=11)
    ax2.set_ylabel('Altitude (m AMSL)', fontsize=11)
    ax2.set_title('Vertical Wind Profile\n(Cross-section with Flight Path)', 
                 fontsize=12, fontweight='bold')
    ax2.legend(loc='upper right', fontsize=9)
    ax2.grid(True, alpha=0.3, linestyle=':')
    ax2.set_xlim(-4000, 4000)
    ax2.set_ylim(0, 8000)
    
    # === 左下：风速随高度变化曲线 ===
    ax3 = fig.add_subplot(223)
    
    altitudes = np.linspace(3000, 8000, 50)
    wind_speeds_h = base_speed * (1 + (altitudes - LASCAR_ALT) / 1000 * 0.15)
    
    ax3.plot(wind_speeds_h, altitudes, 'b-', linewidth=2.5, label='Horizontal Wind (Westerlies)')
    ax3.fill_betweenx(altitudes, 0, wind_speeds_h, alpha=0.2, color='blue')
    
    # 垂直上升气流（火山口正上方）
    updraft = 3 * np.exp(-(altitudes - LASCAR_ALT) / 800)
    ax3.plot(updraft, altitudes, 'r--', linewidth=2.5, label='Vertical Updraft (at Vent)')
    
    # 飞行高度标记
    ax3.axhline(y=TARGET_ALTITUDE, color='green', linestyle=':', linewidth=2, alpha=0.7)
    ax3.axhline(y=LASCAR_ALT, color='orange', linestyle=':', linewidth=2, alpha=0.7)
    ax3.text(9.5, TARGET_ALTITUDE + 100, f'Flight Alt\n{TARGET_ALTITUDE}m', 
            fontsize=9, ha='right', color='green', weight='bold')
    ax3.text(9.5, LASCAR_ALT - 200, f'Vent\n{LASCAR_ALT}m', 
            fontsize=9, ha='right', color='orange', weight='bold')
    
    ax3.set_xlabel('Wind Speed (m/s)', fontsize=11)
    ax3.set_ylabel('Altitude (m AMSL)', fontsize=11)
    ax3.set_title('Wind Speed vs Altitude\n(Atmospheric Profile)', 
                 fontsize=12, fontweight='bold')
    ax3.legend(loc='upper left', fontsize=9)
    ax3.grid(True, alpha=0.3, linestyle=':')
    ax3.set_xlim(0, 10)
    ax3.set_ylim(3000, 8000)
    
    # === 右下：环境参数说明 ===
    ax4 = fig.add_subplot(224)
    ax4.axis('off')
    
    info_text = f"""
    ╔═══════════════════════════════════════════════════╗
    ║     Atmospheric Environment Parameters            ║
    ╠═══════════════════════════════════════════════════╣
    ║                                                   ║
    ║  [I] Location: Lascar Volcano, Andes              ║
    ║      Coordinates: {LASCAR_LAT:.4f}°S, {abs(LASCAR_LON):.4f}°W      ║
    ║      Summit Elevation: {LASCAR_ALT} m AMSL                    ║
    ║                                                   ║
    ║  [II] Wind Conditions (Westerlies)                ║
    ║      Direction: West -> East (0°)                 ║
    ║      Surface Wind: {base_speed} m/s (~{int(base_speed*3.6)} km/h)                     ║
    ║      Wind Shear: +15% per 1000m altitude          ║
    ║      Plume Drift: Eastward dispersion             ║
    ║                                                   ║
    ║  [III] Thermal Dynamics                           ║
    ║      Updraft Peak: ~3 m/s (near vent)             ║
    ║      Updraft Zone: 0-1000m from vent              ║
    ║      Decay Height: ~800m above summit             ║
    ║                                                   ║
    ║  [IV] Flight Considerations                       ║
    ║      Target Altitude: {TARGET_ALTITUDE} m (safe clearance)         ║
    ║      Safety Margin: {TARGET_ALTITUDE - LASCAR_ALT} m below summit                  ║
    ║      Wind at Flight Level: ~{base_speed * (1 + (TARGET_ALTITUDE - LASCAR_ALT) / 1000 * 0.15):.1f} m/s                        ║
    ║      Turbulence: Moderate (lee side of volcano)   ║
    ║                                                   ║
    ║  [V] Plume Sampling Strategy                      ║
    ║      - Upwind approach (from West)                ║
    ║      - Arc pattern follows eastward drift         ║
    ║      - Multiple altitude layers planned           ║
    ║      - Thermal updraft utilized for efficiency    ║
    ║                                                   ║
    ╚═══════════════════════════════════════════════════╝
    
    Notes:
    - Westerlies dominate Andean altiplano weather
    - Volcanic plume transported eastward by prevailing winds
    - Morning flights preferred (stable conditions)
    - Updraft zone: energy-efficient sampling opportunity
    """
    
    ax4.text(0.05, 0.98, info_text, fontsize=9, 
            fontfamily='monospace', verticalalignment='top',
            transform=ax4.transAxes,
            bbox=dict(boxstyle='round,pad=0.8', facecolor='lightyellow', 
                     alpha=0.8, edgecolor='gray', linewidth=1.5))
    
    plt.tight_layout()
    
    output_file = os.path.join(OUTPUT_DIR, 'arc_scanning_wind_field.png')
    plt.savefig(output_file, dpi=200, bbox_inches='tight')
    print(f"  [OK] Saved: {output_file}")
    
    plt.show()


def main():
    """Main function"""
    
    print("Arc Scanning Mission Planner - Lascar Volcano")
    print("="*60 + "\n")
    
    # Generate 3D mission visualization
    visualize_mission_3d()
    
    # Generate wind field visualization
    visualize_wind_field()
    
    print("\n[COMPLETE] Visualization Complete!")
    print("\nGenerated Files:")
    print("  • arc_scanning_3d_visualization.png")
    print("  • arc_scanning_wind_field.png")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
