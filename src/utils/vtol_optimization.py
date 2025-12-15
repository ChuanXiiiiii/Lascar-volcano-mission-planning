#!/usr/bin/env python3
"""
VTOL Fixed-Wing Optimization Module
垂直起降固定翼无人机的路径规划优化模块

针对固定翼垂起型（Fixed-Wing VTOL）的特性优化：
- 悬停采样点精准定位
- 模式切换时间计算
- 能耗评估（悬停 vs 巡航）
- 自适应飞行高度控制
- GPS稳定化停靠点

平台特性：
- 悬停功耗：50-80W（竖直推进）
- 巡航功耗：30-50W（前向飞行）
- 模式切换时间：2-5秒
- 最小悬停时间：3秒（GPS稳定）
- 最大转弯半径：20m（悬停模式）
"""

import math
import numpy as np
from dataclasses import dataclass
from typing import List, Tuple, Dict
from enum import Enum


class FlightMode(Enum):
    """飞行模式"""
    HOVER = "HOVER"           # 悬停（竖直起降）
    CLIMB = "CLIMB"           # 爬升（竖直或倾斜）
    CRUISE = "CRUISE"         # 巡航（前向高速飞行）
    DESCENT = "DESCENT"       # 下降（竖直或倾斜）


@dataclass
class VTOLConfig:
    """VTOL固定翼垂起型配置参数"""
    
    # 性能参数
    cruise_speed: float = 15.0          # 巡航速度 (m/s)
    hover_speed: float = 0.5            # 悬停速度 (m/s)
    climb_speed: float = 2.0            # 爬升速度 (m/s)
    descent_speed: float = 1.5          # 下降速度 (m/s)
    max_hover_time: float = 300.0       # 最大悬停时间 (s) = 5分钟
    
    # 能耗参数 (Watts)
    hover_power: float = 65.0           # 悬停功耗
    cruise_power: float = 40.0          # 巡航功耗
    climb_power: float = 55.0           # 爬升功耗
    descent_power: float = 35.0         # 下降功耗
    
    # 时间参数 (seconds)
    mode_switch_time: float = 3.0       # 模式切换延迟
    gps_stabilize_time: float = 2.0     # GPS稳定化时间
    
    # 动力学参数
    max_turn_radius_hover: float = 20.0 # 悬停时最大转弯半径 (m)
    max_turn_radius_cruise: float = 50.0 # 巡航时最大转弯半径 (m)
    
    # 采样参数
    min_hover_time_sample: float = 10.0 # 最小采样悬停时间 (s)
    max_gps_drift: float = 2.0          # GPS漂移容限 (m)


@dataclass
class Waypoint3D:
    """3D航点定义"""
    lat: float                          # 纬度
    lon: float                          # 经度
    alt: float                          # 高度 (m AMSL)
    mode: FlightMode = FlightMode.CRUISE # 飞行模式
    hover_time: float = 0.0             # 悬停时间 (s)
    gps_stabilize: bool = False         # 是否需要GPS稳定化
    
    def to_mavlink(self) -> Tuple[float, float, float]:
        """转换为MAVLink格式"""
        return (self.lat, self.lon, self.alt)


class VTOLPathOptimizer:
    """VTOL路径优化器"""
    
    def __init__(self, config: VTOLConfig = None):
        self.config = config or VTOLConfig()
    
    def calculate_transition_point(self, start_wp: Waypoint3D, 
                                   end_wp: Waypoint3D) -> List[Waypoint3D]:
        """
        计算悬停模式到巡航模式的过渡航点
        在高浓度区域自动插入悬停采样点
        """
        transition_wps = []
        
        # 1. 当前高度悬停（采样）
        transition_wps.append(Waypoint3D(
            lat=start_wp.lat, lon=start_wp.lon, alt=start_wp.alt,
            mode=FlightMode.HOVER,
            hover_time=self.config.min_hover_time_sample,
            gps_stabilize=True
        ))
        
        # 2. 如果需要改变高度，添加过渡航点
        if abs(end_wp.alt - start_wp.alt) > 50:
            mid_lat = (start_wp.lat + end_wp.lat) / 2
            mid_lon = (start_wp.lon + end_wp.lon) / 2
            mid_alt = (start_wp.alt + end_wp.alt) / 2
            
            # 爬升/下降过渡
            transition_wps.append(Waypoint3D(
                lat=mid_lat, lon=mid_lon, alt=mid_alt,
                mode=FlightMode.CLIMB if end_wp.alt > start_wp.alt else FlightMode.DESCENT,
                hover_time=self.config.gps_stabilize_time,
                gps_stabilize=True
            ))
        
        # 3. 到达目标航点
        transition_wps.append(Waypoint3D(
            lat=end_wp.lat, lon=end_wp.lon, alt=end_wp.alt,
            mode=FlightMode.CRUISE
        ))
        
        return transition_wps
    
    def add_hover_sampling_points(self, waypoints: List[Waypoint3D], 
                                   plume_center: Tuple[float, float],
                                   high_concentration_radius: float = 500.0) -> List[Waypoint3D]:
        """
        在高浓度区域自动添加悬停采样点
        
        Args:
            waypoints: 原始航点列表
            plume_center: 羽流中心坐标 (lat, lon)
            high_concentration_radius: 高浓度区半径 (m)
        
        Returns:
            增强后的航点列表（包含悬停采样点）
        """
        enhanced_wps = []
        
        for wp in waypoints:
            enhanced_wps.append(wp)
            
            # 检查是否在高浓度区域内
            distance = self.haversine_distance(
                wp.lat, wp.lon,
                plume_center['lat'], plume_center['lon']
            )
            
            if distance < high_concentration_radius and wp.hover_time == 0:
                # 在高浓度点添加悬停采样
                wp_hover = Waypoint3D(
                    lat=wp.lat, lon=wp.lon, alt=wp.alt,
                    mode=FlightMode.HOVER,
                    hover_time=self.config.min_hover_time_sample,
                    gps_stabilize=True
                )
                enhanced_wps.append(wp_hover)
        
        return enhanced_wps
    
    def add_gps_stabilization(self, waypoints: List[Waypoint3D], 
                              height_change_threshold: float = 50.0) -> List[Waypoint3D]:
        """
        在高度变化点添加GPS稳定化停靠
        
        防止层间切换时的GPS漂移
        """
        enhanced_wps = []
        
        for i, wp in enumerate(waypoints):
            enhanced_wps.append(wp)
            
            # 检查与下一个航点的高度差
            if i < len(waypoints) - 1:
                next_wp = waypoints[i + 1]
                height_diff = abs(next_wp.alt - wp.alt)
                
                if height_diff > height_change_threshold:
                    # 在层间添加GPS稳定化点
                    wp_stabilize = Waypoint3D(
                        lat=wp.lat, lon=wp.lon, alt=next_wp.alt,
                        mode=FlightMode.HOVER,
                        hover_time=self.config.gps_stabilize_time,
                        gps_stabilize=True
                    )
                    enhanced_wps.append(wp_stabilize)
        
        return enhanced_wps
    
    def calculate_energy_budget(self, waypoints: List[Waypoint3D], 
                                battery_capacity: float = 5000.0) -> Dict[str, float]:
        """
        计算任务能耗预算
        
        Args:
            waypoints: 航点列表
            battery_capacity: 电池容量 (Wh)
        
        Returns:
            能耗统计字典
        """
        total_energy = 0.0
        hover_time = 0.0
        cruise_distance = 0.0
        total_time = 0.0
        
        for i, wp in enumerate(waypoints):
            if wp.hover_time > 0:
                hover_time += wp.hover_time
                total_energy += wp.hover_time * self.config.hover_power / 3600.0
            
            if i < len(waypoints) - 1:
                next_wp = waypoints[i + 1]
                distance = self.haversine_distance(
                    wp.lat, wp.lon,
                    next_wp.lat, next_wp.lon
                )
                
                # 计算飞行时间和能耗
                if wp.mode == FlightMode.CRUISE:
                    flight_time = distance / self.config.cruise_speed
                    energy = flight_time * self.config.cruise_power / 3600.0
                    cruise_distance += distance
                elif wp.mode == FlightMode.CLIMB:
                    height_diff = next_wp.alt - wp.alt
                    flight_time = height_diff / self.config.climb_speed
                    energy = flight_time * self.config.climb_power / 3600.0
                else:
                    flight_time = distance / self.config.hover_speed
                    energy = flight_time * self.config.hover_power / 3600.0
                
                total_energy += energy
                total_time += flight_time
        
        # 加上GPS稳定化的能耗
        gps_stabilize_count = sum(1 for wp in waypoints if wp.gps_stabilize)
        total_energy += gps_stabilize_count * self.config.gps_stabilize_time * self.config.hover_power / 3600.0
        total_time += gps_stabilize_count * self.config.gps_stabilize_time
        
        endurance = battery_capacity / (total_energy / max(total_time, 1) * 3600) if total_time > 0 else 0
        
        return {
            'total_energy_wh': total_energy,
            'hover_time_s': hover_time,
            'cruise_distance_m': cruise_distance,
            'total_time_s': total_time,
            'average_power_w': (total_energy * 3600) / max(total_time, 1),
            'remaining_energy_wh': battery_capacity - total_energy,
            'endurance_minutes': endurance,
            'energy_margin_percent': ((battery_capacity - total_energy) / battery_capacity * 100) if battery_capacity > 0 else 0
        }
    
    def optimize_arc_scanning_for_vtol(self, arc_waypoints: List[Waypoint3D],
                                       plume_center: Tuple[float, float],
                                       add_hover_sampling: bool = True) -> List[Waypoint3D]:
        """
        优化弧形扫描算法以适应VTOL特性
        
        1. 在关键采样点添加悬停以提高数据质量
        2. 添加GPS稳定化点
        3. 优化航点间的过渡时间
        """
        optimized_wps = arc_waypoints.copy()
        
        # 添加悬停采样
        if add_hover_sampling:
            optimized_wps = self.add_hover_sampling_points(
                optimized_wps,
                plume_center,
                high_concentration_radius=500.0
            )
        
        # 添加GPS稳定化
        optimized_wps = self.add_gps_stabilization(optimized_wps)
        
        return optimized_wps
    
    def optimize_layered_spiral_for_vtol(self, spiral_waypoints: List[Waypoint3D],
                                         add_gps_stabilization: bool = True) -> List[Waypoint3D]:
        """
        优化分层螺旋算法以适应VTOL特性
        
        1. 在层间添加GPS稳定化点
        2. 优化高度切换时的过渡
        3. 计算各层的悬停采样时间
        """
        optimized_wps = spiral_waypoints.copy()
        
        # 添加GPS稳定化
        if add_gps_stabilization:
            optimized_wps = self.add_gps_stabilization(
                optimized_wps,
                height_change_threshold=50.0
            )
        
        return optimized_wps
    
    @staticmethod
    def haversine_distance(lat1: float, lon1: float, 
                          lat2: float, lon2: float) -> float:
        """计算两点间的大圆距离 (m)"""
        R = 6371000  # 地球半径 (m)
        
        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        delta_phi = math.radians(lat2 - lat1)
        delta_lambda = math.radians(lon2 - lon1)
        
        a = math.sin(delta_phi/2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        return R * c
    
    def generate_energy_report(self, waypoints: List[Waypoint3D],
                               algorithm_name: str = "Unknown",
                               battery_capacity: float = 5000.0) -> str:
        """生成能耗分析报告"""
        energy = self.calculate_energy_budget(waypoints, battery_capacity)
        
        report = f"""
{'='*60}
VTOL ENERGY ANALYSIS REPORT
{'='*60}
Algorithm: {algorithm_name}
Battery Capacity: {battery_capacity} Wh

MISSION STATISTICS:
  Total Waypoints: {len(waypoints)}
  Total Flight Time: {energy['total_time_s']/60:.2f} minutes
  Hover Time: {energy['hover_time_s']:.1f} seconds
  Cruise Distance: {energy['cruise_distance_m']/1000:.2f} km
  Average Power: {energy['average_power_w']:.1f} W

ENERGY CONSUMPTION:
  Total Energy Used: {energy['total_energy_wh']:.2f} Wh
  Remaining Energy: {energy['remaining_energy_wh']:.2f} Wh
  Energy Margin: {energy['energy_margin_percent']:.1f}%
  Estimated Endurance: {energy['endurance_minutes']:.1f} minutes

VERDICT:
  {"[OK] Mission Feasible" if energy['energy_margin_percent'] > 20 else "[WARNING] Energy Critical"}
{'='*60}
"""
        return report


def compare_algorithms_energy(arc_wps: List[Waypoint3D],
                              spiral_wps: List[Waypoint3D],
                              battery_capacity: float = 5000.0) -> None:
    """对比两种算法的能耗特性"""
    optimizer = VTOLPathOptimizer()
    
    print("\n" + "="*70)
    print("VTOL ALGORITHM ENERGY COMPARISON - ARC vs SPIRAL")
    print("="*70)
    
    arc_energy = optimizer.calculate_energy_budget(arc_wps, battery_capacity)
    spiral_energy = optimizer.calculate_energy_budget(spiral_wps, battery_capacity)
    
    print(f"\n{'Metric':<30} {'Arc Scanning':<20} {'Layered Spiral':<20}")
    print("-"*70)
    print(f"{'Total Energy (Wh)':<30} {arc_energy['total_energy_wh']:<20.2f} {spiral_energy['total_energy_wh']:<20.2f}")
    print(f"{'Flight Time (min)':<30} {arc_energy['total_time_s']/60:<20.2f} {spiral_energy['total_time_s']/60:<20.2f}")
    print(f"{'Hover Time (s)':<30} {arc_energy['hover_time_s']:<20.1f} {spiral_energy['hover_time_s']:<20.1f}")
    print(f"{'Cruise Distance (km)':<30} {arc_energy['cruise_distance_m']/1000:<20.2f} {spiral_energy['cruise_distance_m']/1000:<20.2f}")
    print(f"{'Energy Margin (%)':<30} {arc_energy['energy_margin_percent']:<20.1f} {spiral_energy['energy_margin_percent']:<20.1f}")
    print(f"{'Endurance (min)':<30} {arc_energy['endurance_minutes']:<20.2f} {spiral_energy['endurance_minutes']:<20.2f}")
    
    print("\n" + "="*70)
    print("RECOMMENDATION:")
    if arc_energy['energy_margin_percent'] > spiral_energy['energy_margin_percent']:
        print(f"[OK] Arc Scanning is {arc_energy['energy_margin_percent'] - spiral_energy['energy_margin_percent']:.1f}% more energy efficient")
    else:
        print(f"[OK] Layered Spiral is {spiral_energy['energy_margin_percent'] - arc_energy['energy_margin_percent']:.1f}% more energy efficient")
    print("="*70 + "\n")


if __name__ == "__main__":
    print("VTOL Optimization Module loaded successfully")
    print("Supported Flight Modes:", [m.value for m in FlightMode])
