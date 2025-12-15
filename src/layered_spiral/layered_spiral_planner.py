#!/usr/bin/env python3
"""
Layered Spiral Mission Planner for Volcano Monitoring
分层螺旋路径规划器 - 纯几何规划

特点：
- 多高度层系统采样
- 螺旋路径完整覆盖
- 地形感知避障
- 3D羽流采样优化

注意：VTOL 优化请使用 examples/layered_spiral_with_vtol.py 脚本
"""

import math
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import cm
from mpl_toolkits.mplot3d import Axes3D
import os
import sys

# === 火山参数 ===
LASCAR_LAT = -23.3700
LASCAR_LON = -67.7300
LASCAR_ALT = 5592  # m AMSL
HOME_LAT = -23.3886
HOME_LON = -67.7189

# === 分层螺旋参数 ===
MIN_ALTITUDE = 4200  # 最低飞行高度（m）
MAX_ALTITUDE = 5500  # 最高飞行高度（m）
NUM_LAYERS = 5       # 高度层数
SPIRAL_RADIUS_MAX = 3000  # 螺旋最大半径（m）
POINTS_PER_LAYER = 12     # 每层采样点数

# 地形文件
TERRAIN_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../data/output_SRTMGL1.tif')


def load_terrain_data():
    """加载地形数据"""
    try:
        import tifffile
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
                    'bounds': (min_lon, max_lon, min_lat, max_lat)
                }
    except Exception as e:
        print(f"[WARNING] 无法加载地形数据: {e}")
    return None


def get_terrain_elevation(lat, lon, terrain_data):
    """获取指定位置的地形高程"""
    if not terrain_data:
        return LASCAR_ALT - 1000  # 保守估计
    
    try:
        bounds = terrain_data['bounds']
        elevation = terrain_data['elevation']
        
        lon_frac = (lon - bounds[0]) / (bounds[1] - bounds[0])
        lat_frac = (lat - bounds[2]) / (bounds[3] - bounds[2])
        
        col = int(lon_frac * (elevation.shape[1] - 1))
        row = int((1 - lat_frac) * (elevation.shape[0] - 1))
        
        if 0 <= row < elevation.shape[0] and 0 <= col < elevation.shape[1]:
            return float(elevation[row, col])
    except:
        pass
    
    return LASCAR_ALT - 1000


def get_location_metres(origin, dNorth, dEast):
    """根据相对位移计算经纬度"""
    earth_radius = 6378137.0
    dLat = dNorth / earth_radius
    dLon = dEast / (earth_radius * math.cos(math.pi * origin['lat'] / 180))
    
    newlat = origin['lat'] + (dLat * 180 / math.pi)
    newlon = origin['lon'] + (dLon * 180 / math.pi)
    return {'lat': newlat, 'lon': newlon}


def generate_layered_spiral_waypoints():
    """
    生成分层螺旋路径航点
    
    策略：
    1. 从地面站起飞并爬升
    2. 逐层上升，每层执行螺旋扫描
    3. 螺旋从内向外扩展（火山口 -> 外围）
    4. 完成所有层后返航降落
    """
    
    print("\n[Generating layered spiral path...]")
    
    terrain_data = load_terrain_data()
    home = {'lat': HOME_LAT, 'lon': HOME_LON}
    vent = {'lat': LASCAR_LAT, 'lon': LASCAR_LON}
    waypoints = []
    
    # === 1. 起飞和初始爬升 ===
    home_elev = get_terrain_elevation(HOME_LAT, HOME_LON, terrain_data)
    min_clearance = 300  # 最小地面净空
    
    takeoff_alt = home_elev + 20
    climb_alt = MIN_ALTITUDE
    
    waypoints.append({
        'lat': HOME_LAT, 
        'lon': HOME_LON, 
        'alt': takeoff_alt,
        'type': 'takeoff',
        'layer': 0
    })
    
    waypoints.append({
        'lat': HOME_LAT, 
        'lon': HOME_LON, 
        'alt': climb_alt,
        'type': 'climb',
        'layer': 0
    })
    
    # === 2. 飞往火山口上空 ===
    waypoints.append({
        'lat': LASCAR_LAT,
        'lon': LASCAR_LON,
        'alt': climb_alt,
        'type': 'approach',
        'layer': 0
    })
    
    # === 3. 分层螺旋采样 ===
    altitudes = np.linspace(MIN_ALTITUDE, MAX_ALTITUDE, NUM_LAYERS)
    
    for layer_idx, target_alt in enumerate(altitudes, start=1):
        print(f"  • 第 {layer_idx} 层: {target_alt:.0f}m")
        
        # 爬升到当前层高度
        waypoints.append({
            'lat': LASCAR_LAT,
            'lon': LASCAR_LON,
            'alt': target_alt,
            'type': 'layer_climb',
            'layer': layer_idx
        })
        
        # 螺旋扫描（从内向外）
        for i in range(POINTS_PER_LAYER):
            # 极坐标：角度和半径
            angle = (i / POINTS_PER_LAYER) * 2 * math.pi * 2  # 两圈螺旋
            radius_frac = (i / POINTS_PER_LAYER)  # 0 -> 1
            radius = SPIRAL_RADIUS_MAX * radius_frac
            
            # 转换为笛卡尔坐标（考虑羽流方向，向东偏移）
            plume_bearing = 90  # 东向
            base_angle = math.radians(plume_bearing)
            
            # 螺旋中心偏移（跟随羽流）
            center_offset = 500 * (layer_idx / NUM_LAYERS)  # 高层偏移更远
            center_north = center_offset * math.cos(base_angle)
            center_east = center_offset * math.sin(base_angle)
            
            # 螺旋点位置
            wp_north = center_north + radius * math.cos(angle)
            wp_east = center_east + radius * math.sin(angle)
            
            wp = get_location_metres(vent, wp_north, wp_east)
            
            # 地形感知高度调整
            terrain_elev = get_terrain_elevation(wp['lat'], wp['lon'], terrain_data)
            safe_alt = max(target_alt, terrain_elev + min_clearance)
            
            wp['alt'] = safe_alt
            wp['type'] = 'spiral_sample'
            wp['layer'] = layer_idx
            wp['radius'] = radius
            wp['angle'] = math.degrees(angle)
            
            waypoints.append(wp)
    
    # === 4. 返航 ===
    # 从最后位置返回火山口上空
    waypoints.append({
        'lat': LASCAR_LAT,
        'lon': LASCAR_LON,
        'alt': MAX_ALTITUDE,
        'type': 'return_to_vent',
        'layer': 0
    })
    
    # 返回地面站
    waypoints.append({
        'lat': HOME_LAT,
        'lon': HOME_LON,
        'alt': MAX_ALTITUDE,
        'type': 'return_home',
        'layer': 0
    })
    
    # 下降
    waypoints.append({
        'lat': HOME_LAT,
        'lon': HOME_LON,
        'alt': home_elev + 50,
        'type': 'descent',
        'layer': 0
    })
    
    # 降落
    waypoints.append({
        'lat': HOME_LAT,
        'lon': HOME_LON,
        'alt': home_elev + 5,
        'type': 'landing',
        'layer': 0
    })
    
    print(f"  [OK] 共生成 {len(waypoints)} 个航点")
    print(f"  [OK] 高度层数: {NUM_LAYERS}")
    print(f"  [OK] 每层采样点: {POINTS_PER_LAYER}")
    
    return waypoints


def analyze_coverage(waypoints):
    """分析路径覆盖情况"""
    
    sampling_wps = [wp for wp in waypoints if wp['type'] == 'spiral_sample']
    
    layers = {}
    for wp in sampling_wps:
        layer = wp['layer']
        if layer not in layers:
            layers[layer] = []
        layers[layer].append(wp)
    
    print("\n[COVERAGE ANALYSIS]:")
    for layer_num in sorted(layers.keys()):
        wps = layers[layer_num]
        avg_alt = np.mean([wp['alt'] for wp in wps])
        max_radius = max([wp['radius'] for wp in wps])
        print(f"  • 第 {layer_num} 层: {len(wps)} 点, 平均高度 {avg_alt:.0f}m, 最大半径 {max_radius:.0f}m")
    
    return layers


def visualize_layered_spiral_3d(waypoints):
    """3D 可视化分层螺旋路径"""
    
    print("\n[Generating 3D visualization...]")
    
    fig = plt.figure(figsize=(24, 6))
    
    # === 左侧：3D视图 ===
    ax1 = fig.add_subplot(121, projection='3d')
    
    # 加载地形
    terrain_data = load_terrain_data()
    elev_down = None
    LON, LAT = None, None
    
    if terrain_data:
        elevation = terrain_data['elevation']
        bounds = terrain_data['bounds']
        
        stride = max(1, elevation.shape[0] // 80)
        elev_down = elevation[::stride, ::stride]
        
        lons = np.linspace(bounds[0], bounds[1], elev_down.shape[1])
        lats = np.linspace(bounds[2], bounds[3], elev_down.shape[0])
        LON, LAT = np.meshgrid(lons, lats)
        
        ax1.plot_surface(LON, LAT, elev_down, cmap='terrain', 
                        alpha=0.5, antialiased=True, zorder=1)
    
    # 绘制分层路径（不同颜色）
    colors = plt.cm.viridis(np.linspace(0, 1, NUM_LAYERS))
    
    for layer_num in range(1, NUM_LAYERS + 1):
        layer_wps = [wp for wp in waypoints if wp.get('layer') == layer_num and wp['type'] == 'spiral_sample']
        
        if layer_wps:
            lons = [wp['lon'] for wp in layer_wps]
            lats = [wp['lat'] for wp in layer_wps]
            alts = [wp['alt'] for wp in layer_wps]
            
            # 绘制路径线
            ax1.plot(lons, lats, alts, 
                    color=colors[layer_num-1], linewidth=2, 
                    alpha=0.8, label=f'Layer {layer_num}', zorder=100)
            
            # 绘制采样点
            ax1.scatter(lons, lats, alts, 
                       c=[colors[layer_num-1]], s=30, 
                       edgecolors='black', linewidth=0.5, 
                       alpha=0.9, zorder=101)
    
    # 火山口
    ax1.scatter([LASCAR_LON], [LASCAR_LAT], [LASCAR_ALT], 
               c='red', marker='^', s=300, 
               edgecolors='darkred', linewidth=2, 
               label='Lascar Vent', zorder=102)
    
    # 地面站
    home_elev = get_terrain_elevation(HOME_LAT, HOME_LON, terrain_data) if terrain_data else 4000
    ax1.scatter([HOME_LON], [HOME_LAT], [home_elev], 
               c='blue', marker='s', s=140, 
               edgecolors='darkblue', linewidth=2, 
               label='Ground Station', zorder=102)
    
    ax1.set_xlabel('Longitude (°)', fontsize=11)
    ax1.set_ylabel('Latitude (°)', fontsize=11)
    ax1.set_zlabel('Altitude (m AMSL)', fontsize=11)
    ax1.set_title('Layered Spiral Path - 3D View', fontsize=13, fontweight='bold')
    ax1.legend(loc='upper left', fontsize=8.5, framealpha=0.9, labelspacing=0.8)
    ax1.view_init(elev=30, azim=45)
    
    # === 右侧：俯视图 ===
    ax2 = fig.add_subplot(122)
    
    # 地形等高线（使用降采样后的数据）
    if terrain_data:
        contour = ax2.contourf(LON, LAT, elev_down, levels=20, 
                              cmap='terrain', alpha=0.4)
        plt.colorbar(contour, ax=ax2, label='Elevation (m)', shrink=0.8)
    
    # 分层路径（俯视）
    for layer_num in range(1, NUM_LAYERS + 1):
        layer_wps = [wp for wp in waypoints if wp.get('layer') == layer_num and wp['type'] == 'spiral_sample']
        
        if layer_wps:
            lons = [wp['lon'] for wp in layer_wps]
            lats = [wp['lat'] for wp in layer_wps]
            
            ax2.plot(lons, lats, 
                    color=colors[layer_num-1], linewidth=2, 
                    alpha=0.7, label=f'Layer {layer_num} ({layer_wps[0]["alt"]:.0f}m)', 
                    zorder=10)
            
            ax2.scatter(lons[::2], lats[::2], 
                       c=[colors[layer_num-1]], s=25, 
                       alpha=0.8, zorder=11)
    
    # 火山口和地面站
    ax2.plot(LASCAR_LON, LASCAR_LAT, 'r^', markersize=15, 
            markeredgewidth=2, markeredgecolor='darkred',
            label='Lascar Vent', zorder=20)
    
    ax2.plot(HOME_LON, HOME_LAT, 'bs', markersize=10, 
            markeredgewidth=2, markeredgecolor='darkblue',
            label='Ground Station', zorder=20)
    
    ax2.set_xlabel('Longitude (°)', fontsize=11)
    ax2.set_ylabel('Latitude (°)', fontsize=11)
    ax2.set_title('Layered Spiral Path - Top View', fontsize=13, fontweight='bold')
    ax2.legend(loc='upper left', fontsize=8, framealpha=0.9, labelspacing=0.6, ncol=2)
    ax2.grid(True, alpha=0.3)
    ax2.set_ylim(-23.40, -23.34)
    ax2.axis('equal')
    
    plt.subplots_adjust(left=0.05, right=0.95, top=0.95, bottom=0.1, wspace=0.15)
    
    output_file = os.path.join(os.path.dirname(__file__), '../../figures/layered_spiral_3d.png')
    plt.savefig(output_file, dpi=200, bbox_inches='tight', pad_inches=0.2)
    print(f"  [OK] 保存: {output_file}")
    
    plt.show()


def visualize_altitude_profile(waypoints):
    """可视化高度剖面"""
    
    print("\n[Generating altitude profile...]")
    
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))
    
    # === 上图：累计距离 vs 高度 ===
    cumulative_dist = [0]
    for i in range(1, len(waypoints)):
        wp1 = waypoints[i-1]
        wp2 = waypoints[i]
        dlat = (wp2['lat'] - wp1['lat']) * 111000
        dlon = (wp2['lon'] - wp1['lon']) * 111000 * math.cos(math.radians(LASCAR_LAT))
        dalt = wp2['alt'] - wp1['alt']
        dist = math.sqrt(dlat**2 + dlon**2 + dalt**2)
        cumulative_dist.append(cumulative_dist[-1] + dist)
    
    alts = [wp['alt'] for wp in waypoints]
    
    # 按类型着色
    colors_map = {
        'takeoff': 'green',
        'climb': 'lightgreen',
        'approach': 'blue',
        'layer_climb': 'cyan',
        'spiral_sample': 'orange',
        'return_to_vent': 'purple',
        'return_home': 'red',
        'descent': 'pink',
        'landing': 'darkgreen'
    }
    
    for i in range(len(waypoints) - 1):
        wp_type = waypoints[i].get('type', 'unknown')
        color = colors_map.get(wp_type, 'gray')
        ax1.plot(cumulative_dist[i:i+2], alts[i:i+2], 
                color=color, linewidth=2, alpha=0.8)
    
    # 标注层
    for layer_num in range(1, NUM_LAYERS + 1):
        layer_wps_indices = [i for i, wp in enumerate(waypoints) 
                            if wp.get('layer') == layer_num and wp['type'] == 'spiral_sample']
        if layer_wps_indices:
            first_idx = layer_wps_indices[0]
            ax1.axhline(y=alts[first_idx], color='gray', linestyle='--', 
                       linewidth=1, alpha=0.5)
            ax1.text(cumulative_dist[first_idx], alts[first_idx] + 50, 
                    f'L{layer_num}', fontsize=9, ha='left', color='darkblue')
    
    ax1.set_xlabel('Cumulative Distance (m)', fontsize=11)
    ax1.set_ylabel('Altitude (m AMSL)', fontsize=11)
    ax1.set_title('Flight Altitude Profile - Layered Spiral Mission', 
                 fontsize=12, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    
    # === 下图：每层的螺旋半径展开 ===
    for layer_num in range(1, NUM_LAYERS + 1):
        layer_wps = [wp for wp in waypoints if wp.get('layer') == layer_num 
                    and wp['type'] == 'spiral_sample']
        
        if layer_wps:
            radii = [wp['radius'] for wp in layer_wps]
            angles = [wp['angle'] for wp in layer_wps]
            
            ax2.plot(angles, radii, marker='o', linewidth=2, 
                    markersize=4, label=f'Layer {layer_num}', alpha=0.8)
    
    ax2.set_xlabel('Spiral Angle (degrees)', fontsize=11)
    ax2.set_ylabel('Radius from Vent (m)', fontsize=11)
    ax2.set_title('Spiral Expansion Pattern by Layer', fontsize=12, fontweight='bold')
    ax2.legend(loc='upper left', fontsize=8.5, framealpha=0.9, labelspacing=0.7)
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    output_file = os.path.join(os.path.dirname(__file__), '../../figures/altitude_profile.png')
    plt.savefig(output_file, dpi=200, bbox_inches='tight')
    print(f"  [OK] 保存: {output_file}")
    
    plt.show()


def export_mission_waypoints(waypoints, filename='layered_spiral_mission.txt'):
    """导出航点到文件（ArduPilot格式）"""
    
    output_path = os.path.join(os.path.dirname(__file__), f'../../figures/{filename}')
    
    with open(output_path, 'w') as f:
        f.write("QGC WPL 110\n")  # QGroundControl waypoint file header
        
        for i, wp in enumerate(waypoints):
            # 格式：序号 当前 坐标系 命令 参数1-4 纬度 经度 高度 自动继续
            # 命令：16=WAYPOINT, 22=TAKEOFF, 21=LAND
            
            if wp['type'] == 'takeoff':
                cmd = 22  # MAV_CMD_NAV_TAKEOFF
            elif wp['type'] == 'landing':
                cmd = 21  # MAV_CMD_NAV_LAND
            else:
                cmd = 16  # MAV_CMD_NAV_WAYPOINT
            
            current = 1 if i == 0 else 0
            autocontinue = 1
            
            line = f"{i}\t{current}\t3\t{cmd}\t0\t0\t0\t0\t{wp['lat']:.7f}\t{wp['lon']:.7f}\t{wp['alt']:.1f}\t{autocontinue}\n"
            f.write(line)
    
    print(f"\n[SAVED] 航点文件已导出: {output_path}")
    print(f"  • 总航点数: {len(waypoints)}")
    print(f"  • 格式: ArduPilot/QGroundControl 兼容")


def main():
    """主函数"""
    
    print("=" * 70)
    print("[Layered Spiral Path Planner - Lascar Volcano]")
    print("=" * 70)
    
    # 生成航点
    waypoints = generate_layered_spiral_waypoints()
    
    # 分析覆盖
    layers = analyze_coverage(waypoints)
    
    # 3D可视化
    visualize_layered_spiral_3d(waypoints)
    
    # 高度剖面
    visualize_altitude_profile(waypoints)
    
    # 导出航点
    export_mission_waypoints(waypoints)
    
    print("\n" + "=" * 70)
    print("[COMPLETE] 分层螺旋任务规划完成！")
    print("=" * 70)


if __name__ == "__main__":
    main()

