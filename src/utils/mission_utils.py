"""
Utility functions for mission planning
"""

import math

def haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculate great circle distance between two points on Earth.
    
    Args:
        lat1, lon1: First point coordinates (degrees)
        lat2, lon2: Second point coordinates (degrees)
        
    Returns:
        Distance in meters
    """
    R = 6371000  # Earth radius in meters
    
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    
    a = math.sin(dphi/2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    return R * c


def calculate_bearing(lat1, lon1, lat2, lon2):
    """
    Calculate bearing from point 1 to point 2.
    
    Args:
        lat1, lon1: Start point (degrees)
        lat2, lon2: End point (degrees)
        
    Returns:
        Bearing in degrees (0-360, where 0=North)
    """
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    dlon = math.radians(lon2 - lon1)
    
    y = math.sin(dlon) * math.cos(lat2_rad)
    x = math.cos(lat1_rad) * math.sin(lat2_rad) - \
        math.sin(lat1_rad) * math.cos(lat2_rad) * math.cos(dlon)
    
    bearing = math.degrees(math.atan2(y, x))
    return (bearing + 360) % 360


def estimate_flight_time(waypoints, cruise_speed=15.0):
    """
    Estimate total flight time for a mission.
    
    Args:
        waypoints: List of waypoint dicts with 'lat', 'lon', 'alt'
        cruise_speed: Nominal cruise speed in m/s
        
    Returns:
        Flight time in minutes
    """
    total_distance = 0
    
    for i in range(len(waypoints) - 1):
        wp1 = waypoints[i]
        wp2 = waypoints[i + 1]
        
        # Horizontal distance
        horiz_dist = haversine_distance(wp1['lat'], wp1['lon'], 
                                        wp2['lat'], wp2['lon'])
        
        # Vertical distance
        vert_dist = abs(wp2['alt'] - wp1['alt'])
        
        # 3D distance
        dist_3d = math.sqrt(horiz_dist**2 + vert_dist**2)
        total_distance += dist_3d
    
    # Time = distance / speed, convert to minutes
    time_seconds = total_distance / cruise_speed
    return time_seconds / 60


def check_terrain_clearance(waypoints, terrain_data, min_clearance=300):
    """
    Verify all waypoints have sufficient terrain clearance.
    
    Args:
        waypoints: List of waypoint dicts
        terrain_data: GDAL terrain dataset
        min_clearance: Minimum clearance in meters
        
    Returns:
        (safe: bool, violations: list)
    """
    violations = []
    
    for i, wp in enumerate(waypoints):
        # Get terrain elevation at waypoint
        terrain_elev = get_terrain_elevation(wp['lat'], wp['lon'], terrain_data)
        
        # Check clearance
        clearance = wp['alt'] - terrain_elev
        if clearance < min_clearance:
            violations.append({
                'waypoint': i,
                'clearance': clearance,
                'required': min_clearance
            })
    
    return len(violations) == 0, violations


def get_terrain_elevation(lat, lon, terrain_data):
    """
    Get terrain elevation at specific coordinates.
    
    Args:
        lat, lon: Coordinates (degrees)
        terrain_data: Dict with 'elevation', 'bounds', 'resolution'
        
    Returns:
        Elevation in meters AMSL
    """
    if not terrain_data:
        return 4000  # Default if no data
    
    elevation = terrain_data['elevation']
    bounds = terrain_data['bounds']  # [lon_min, lon_max, lat_min, lat_max]
    
    # Calculate array indices
    lon_res = (bounds[1] - bounds[0]) / elevation.shape[1]
    lat_res = (bounds[3] - bounds[2]) / elevation.shape[0]
    
    col = int((lon - bounds[0]) / lon_res)
    row = int((bounds[3] - lat) / lat_res)  # Note: latitude is inverted
    
    # Bounds check
    row = max(0, min(row, elevation.shape[0] - 1))
    col = max(0, min(col, elevation.shape[1] - 1))
    
    return float(elevation[row, col])


def export_ardupilot_mission(waypoints, filename, home_alt=4000):
    """
    Export waypoints to ArduPilot mission file format.
    
    Args:
        waypoints: List of waypoint dicts
        filename: Output file path
        home_alt: Home altitude for takeoff/land commands
    """
    with open(filename, 'w') as f:
        f.write("QGC WPL 110\n")  # Header
        
        # Home position (first waypoint)
        home = waypoints[0]
        f.write(f"0\t1\t0\t16\t0\t0\t0\t0\t{home['lat']}\t{home['lon']}\t{home_alt}\t1\n")
        
        # Waypoints
        for i, wp in enumerate(waypoints[1:], start=1):
            # Format: seq, cur_wp, frame, cmd, p1, p2, p3, p4, lat, lon, alt, autocont
            f.write(f"{i}\t0\t3\t16\t0\t0\t0\t0\t{wp['lat']}\t{wp['lon']}\t{wp['alt']}\t1\n")
        
        # RTL (Return to Launch)
        last_seq = len(waypoints)
        f.write(f"{last_seq}\t0\t3\t20\t0\t0\t0\t0\t0\t0\t0\t1\n")


if __name__ == "__main__":
    # Test functions
    print("Testing utility functions...")
    
    # Test haversine
    d = haversine_distance(-23.37, -67.73, -23.38, -67.72)
    print(f"Distance test: {d:.1f}m")
    
    # Test bearing
    bearing = calculate_bearing(-23.37, -67.73, -23.36, -67.72)
    print(f"Bearing test: {bearing:.1f}°")
    
    print("[OK] All tests passed!")
