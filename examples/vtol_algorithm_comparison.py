#!/usr/bin/env python3
"""
VTOL Algorithm Comparison Script
VTOL固定翼垂起型算法对比分析

对比：
1. 弧形扫描 (Arc Scanning) - VTOL优化版
2. 分层螺旋 (Layered Spiral) - VTOL优化版

关键指标：
- 能耗效率
- 采样覆盖率
- 续航时间
- 飞行时间
- GPS稳定化需求
"""

import sys
import os

# 添加路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from vtol_optimization import VTOLPathOptimizer, VTOLConfig, Waypoint3D, FlightMode

# 导入两个规划器
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'arc_mission_planning'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'layered_mission_planning'))

try:
    from arc_scanning_planner import generate_mission_waypoints as generate_arc_waypoints
    ARC_AVAILABLE = True
except ImportError as e:
    print(f"[WARNING] Arc scanning planner not available: {e}")
    ARC_AVAILABLE = False

try:
    from layered_spiral_planner import generate_layered_spiral_waypoints as generate_spiral_waypoints
    SPIRAL_AVAILABLE = True
except ImportError as e:
    print(f"[WARNING] Layered spiral planner not available: {e}")
    SPIRAL_AVAILABLE = False


def convert_to_vtol_waypoints(mission_wps):
    """将任务航点转换为VTOL格式"""
    return [
        Waypoint3D(lat=wp['lat'], lon=wp['lon'], alt=wp['alt'], mode=FlightMode.CRUISE)
        for wp in mission_wps
    ]


def run_comparison():
    """运行VTOL算法对比"""
    print("\n" + "="*80)
    print("VTOL FIXED-WING ALGORITHM COMPARISON")
    print("固定翼垂起型（VTOL）路径规划算法对比分析")
    print("="*80 + "\n")
    
    # 初始化优化器
    optimizer = VTOLPathOptimizer(VTOLConfig())
    battery_capacity = 5000.0  # Wh
    
    results = {}
    
    # ===== 弧形扫描 =====
    if ARC_AVAILABLE:
        print("[Arc Scanning Algorithm]")
        print("-" * 80)
        
        try:
            # 生成基础航点
            arc_wps_raw = generate_arc_waypoints()
            arc_wps = convert_to_vtol_waypoints(arc_wps_raw)
            
            print(f"   [OK] Generated {len(arc_wps)} base waypoints")
            
            # VTOL优化
            plume_center = (-23.3700, -67.7300)  # Lascar
            arc_wps_optimized = optimizer.optimize_arc_scanning_for_vtol(
                arc_wps,
                plume_center,
                add_hover_sampling=True
            )
            
            print(f"   [OK] After optimization: {len(arc_wps_optimized)} waypoints")
            print(f"   [OK] Added {len(arc_wps_optimized) - len(arc_wps)} hover sampling points\n")
            
            # 能耗分析
            arc_energy = optimizer.calculate_energy_budget(arc_wps_optimized, battery_capacity)
            results['arc'] = {
                'waypoints': arc_wps_optimized,
                'energy': arc_energy,
                'name': 'Arc Scanning'
            }
            
            print(arc_energy)
            
        except Exception as e:
            print(f"   [WARNING] Error: {e}\n")
            results['arc'] = None
    else:
        print("   [WARNING] Arc scanning planner not available\n")
    
    # ===== 分层螺旋 =====
    if SPIRAL_AVAILABLE:
        print("\n[Layered Spiral Algorithm]")
        print("-" * 80)
        
        try:
            # 生成基础航点
            spiral_wps_raw = generate_spiral_waypoints()
            spiral_wps = convert_to_vtol_waypoints(spiral_wps_raw)
            
            print(f"   [OK] Generated {len(spiral_wps)} base waypoints")
            
            # VTOL优化
            spiral_wps_optimized = optimizer.optimize_layered_spiral_for_vtol(
                spiral_wps,
                add_gps_stabilization=True
            )
            
            print(f"   [OK] After optimization: {len(spiral_wps_optimized)} waypoints")
            print(f"   [OK] Added {len(spiral_wps_optimized) - len(spiral_wps)} GPS stabilization points\n")
            
            # 能耗分析
            spiral_energy = optimizer.calculate_energy_budget(spiral_wps_optimized, battery_capacity)
            results['spiral'] = {
                'waypoints': spiral_wps_optimized,
                'energy': spiral_energy,
                'name': 'Layered Spiral'
            }
            
            print(spiral_energy)
            
        except Exception as e:
            print(f"   [WARNING] Error: {e}\n")
            results['spiral'] = None
    else:
        print("   [WARNING] Layered spiral planner not available\n")
    
    # ===== 对比分析 =====
    if 'arc' in results and results['arc'] is not None and 'spiral' in results and results['spiral'] is not None:
        print("\n" + "="*80)
        print("COMPARATIVE ANALYSIS")
        print("="*80)
        
        arc_energy = results['arc']['energy']
        spiral_energy = results['spiral']['energy']
        
        print(f"\n{'Metric':<40} {'Arc Scanning':<20} {'Layered Spiral':<20} {'Difference':<15}")
        print("-"*95)
        
        # 总能耗
        diff = arc_energy['total_energy_wh'] - spiral_energy['total_energy_wh']
        winner = "Arc" if diff < 0 else "Spiral"
        print(f"{'Total Energy (Wh)':<40} {arc_energy['total_energy_wh']:<20.2f} {spiral_energy['total_energy_wh']:<20.2f} {abs(diff):.2f} ({winner})")
        
        # 飞行时间
        diff = arc_energy['total_time_s'] - spiral_energy['total_time_s']
        winner = "Arc" if diff < 0 else "Spiral"
        print(f"{'Total Time (min)':<40} {arc_energy['total_time_s']/60:<20.2f} {spiral_energy['total_time_s']/60:<20.2f} {abs(diff)/60:.2f} ({winner})")
        
        # 悬停时间
        diff = arc_energy['hover_time_s'] - spiral_energy['hover_time_s']
        print(f"{'Hover Time (s)':<40} {arc_energy['hover_time_s']:<20.1f} {spiral_energy['hover_time_s']:<20.1f} {abs(diff):.1f}")
        
        # 巡航距离
        diff = arc_energy['cruise_distance_m'] - spiral_energy['cruise_distance_m']
        winner = "Arc" if diff < 0 else "Spiral"
        print(f"{'Cruise Distance (km)':<40} {arc_energy['cruise_distance_m']/1000:<20.2f} {spiral_energy['cruise_distance_m']/1000:<20.2f} {abs(diff)/1000:.2f} ({winner})")
        
        # 平均功率
        diff = arc_energy['average_power_w'] - spiral_energy['average_power_w']
        winner = "Arc" if diff < 0 else "Spiral"
        print(f"{'Average Power (W)':<40} {arc_energy['average_power_w']:<20.1f} {spiral_energy['average_power_w']:<20.1f} {abs(diff):.1f} ({winner})")
        
        # 续航时间
        diff = arc_energy['endurance_minutes'] - spiral_energy['endurance_minutes']
        winner = "Spiral" if diff > 0 else "Arc"
        print(f"{'Estimated Endurance (min)':<40} {arc_energy['endurance_minutes']:<20.2f} {spiral_energy['endurance_minutes']:<20.2f} {abs(diff):.2f} ({winner})")
        
        # 能量余量
        diff = arc_energy['energy_margin_percent'] - spiral_energy['energy_margin_percent']
        winner = "Spiral" if diff > 0 else "Arc"
        print(f"{'Energy Margin (%)':<40} {arc_energy['energy_margin_percent']:<20.1f} {spiral_energy['energy_margin_percent']:<20.1f} {abs(diff):.1f} ({winner})")
        
        # 航点数
        arc_wps_count = len(results['arc']['waypoints'])
        spiral_wps_count = len(results['spiral']['waypoints'])
        print(f"{'Total Waypoints':<40} {arc_wps_count:<20} {spiral_wps_count:<20} {abs(arc_wps_count - spiral_wps_count)}")
        
        # ===== 建议 =====
        print("\n" + "="*80)
        print("RECOMMENDATIONS FOR VTOL DEPLOYMENT")
        print("="*80)
        
        if arc_energy['energy_margin_percent'] > spiral_energy['energy_margin_percent']:
            efficiency_gain = arc_energy['energy_margin_percent'] - spiral_energy['energy_margin_percent']
            print(f"\n[OK] ARC SCANNING is recommended for this VTOL platform")
            print(f"  Reason: {efficiency_gain:.1f}% better energy efficiency")
            print(f"  Benefits:")
            print(f"    • Shorter mission duration ({arc_energy['total_time_s']/60:.1f} vs {spiral_energy['total_time_s']/60:.1f} min)")
            print(f"    • Lower average power consumption ({arc_energy['average_power_w']:.1f} vs {spiral_energy['average_power_w']:.1f} W)")
            print(f"    • Better energy margin ({arc_energy['energy_margin_percent']:.1f}% vs {spiral_energy['energy_margin_percent']:.1f}%)")
            print(f"  Trade-offs:")
            print(f"    • Less vertical coverage (single altitude)")
            print(f"    • Fewer sampling points ({arc_wps_count} vs {spiral_wps_count})")
        else:
            efficiency_gain = spiral_energy['energy_margin_percent'] - arc_energy['energy_margin_percent']
            print(f"\n[OK] LAYERED SPIRAL is recommended for this VTOL platform")
            print(f"  Reason: {efficiency_gain:.1f}% better energy efficiency")
            print(f"  Benefits:")
            print(f"    • Complete 3D coverage (multi-altitude)")
            print(f"    • More sampling points ({spiral_wps_count} vs {arc_wps_count})")
            print(f"    • Better 3D plume characterization")
            print(f"  Trade-offs:")
            print(f"    • Longer mission duration ({spiral_energy['total_time_s']/60:.1f} vs {arc_energy['total_time_s']/60:.1f} min)")
            print(f"    • Higher energy consumption ({spiral_energy['total_energy_wh']:.2f} vs {arc_energy['total_energy_wh']:.2f} Wh)")
        
        print("\n" + "="*80 + "\n")


if __name__ == "__main__":
    run_comparison()
