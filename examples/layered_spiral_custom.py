# Example: Layered Spiral with Custom Parameters

This example shows how to customize the layered spiral algorithm.

```python
#!/usr/bin/env python3
"""
Layered spiral with custom altitude layers
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src', 'layered_spiral'))

# Import and modify parameters
import layered_spiral_planner as lsp

def main():
    print("=" * 70)
    print("Custom Layered Spiral Example")
    print("=" * 70)
    
    # Customize parameters
    lsp.NUM_LAYERS = 3  # Reduce to 3 layers for faster mission
    lsp.POINTS_PER_LAYER = 8  # Reduce sampling density
    
    print(f"\nParameters:")
    print(f"  Layers: {lsp.NUM_LAYERS}")
    print(f"  Points per layer: {lsp.POINTS_PER_LAYER}")
    print(f"  Altitude range: {lsp.MIN_ALTITUDE}m - {lsp.MAX_ALTITUDE}m")
    
    # Generate waypoints
    waypoints = lsp.generate_layered_spiral_waypoints()
    
    print(f"\n[OK] Generated {len(waypoints)} total waypoints")
    
    # Count by layer
    for layer in range(1, lsp.NUM_LAYERS + 1):
        layer_wps = [wp for wp in waypoints if wp.get('layer') == layer]
        print(f"  Layer {layer}: {len(layer_wps)} waypoints")
    
    # Visualize
    lsp.visualize_layered_spiral_3d(waypoints)
    lsp.visualize_altitude_profile(waypoints)
    
    print("\n[OK] Complete! Check for PNG files.")

if __name__ == "__main__":
    main()
```

## Run this example:

```bash
cd examples
python layered_spiral_custom.py
```

## Key Customization Points:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `NUM_LAYERS` | 5 | Number of altitude layers |
| `MIN_ALTITUDE` | 4200 | Bottom layer (m AMSL) |
| `MAX_ALTITUDE` | 5500 | Top layer (m AMSL) |
| `POINTS_PER_LAYER` | 12 | Sampling density per layer |
| `SPIRAL_RADIUS_MAX` | 3000 | Maximum spiral extent (m) |

## Output:

- Fewer waypoints = shorter mission
- Maintains terrain clearance
- Exports compatible mission file
