# Example: Basic Arc Scanning

This example demonstrates running arc scanning with default parameters.

```python
#!/usr/bin/env python3
"""
Simple example of arc scanning for Lascar Volcano
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src', 'arc_scanning'))

from arc_scanning_planner import *

def main():
    print("=" * 70)
    print("Arc Scanning Example - Lascar Volcano")
    print("=" * 70)
    
    # Generate arc scanning waypoints
    waypoints = generate_arc_scanning_waypoints()
    
    print(f"\n[OK] Generated {len(waypoints)} waypoints")
    
    # Visualize
    visualize_arc_scanning_3d(waypoints)
    
    print("\n[OK] Visualization complete!")
    print("Check current directory for PNG files.")

if __name__ == "__main__":
    main()
```

## Run this example:

```bash
cd examples
python arc_scanning_example.py
```

## Expected Output:

```
======================================================================
Arc Scanning Example - Lascar Volcano
======================================================================

[OK] Generated 36 waypoints

Coverage Analysis:
  • Core Zone: 2.8% (1 points)
  • Transition Zone: 61.1% (22 points)  
  • Edge Zone: 36.1% (13 points)

✓ Visualization complete!
Check current directory for PNG files.
```

## Output Files:

- `arc_scanning_3d_visualization.png` - 3D path with terrain
- `arc_scanning_wind_field.png` - Wind analysis
- `arc_scanning_terrain.png` - Terrain profile
