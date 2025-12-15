#!/usr/bin/env python3
"""
Installation verification script
Run this after installing dependencies to verify setup
"""

import sys

def check_imports():
    """Check if all required packages can be imported"""
    print("Checking Python version...")
    if sys.version_info < (3, 8):
        print(f"❌ Python {sys.version_info.major}.{sys.version_info.minor} found.")
        print("   Requires Python 3.8 or higher.")
        return False
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor}")
    
    print("\nChecking required packages...")
    
    packages = [
        ('numpy', 'NumPy'),
        ('matplotlib', 'Matplotlib'),
        ('tifffile', 'tifffile'),
        ('imagecodecs', 'imagecodecs')
    ]
    
    all_good = True
    for module_name, display_name in packages:
        try:
            __import__(module_name)
            print(f"✓ {display_name}")
        except ImportError:
            print(f"❌ {display_name} - Run: pip install {module_name}")
            all_good = False
    
    # GDAL is optional but recommended
    try:
        from osgeo import gdal
        print(f"✓ GDAL (optional)")
    except ImportError:
        print(f"⚠️  GDAL not found (optional, but recommended for terrain data)")
    
    return all_good


def check_data_files():
    """Check if terrain data exists"""
    import os
    
    print("\nChecking data files...")
    
    terrain_file = os.path.join('data', 'output_SRTMGL1.tif')
    if os.path.exists(terrain_file):
        size_mb = os.path.getsize(terrain_file) / 1024 / 1024
        print(f"✓ Terrain data found ({size_mb:.1f} MB)")
        return True
    else:
        print(f"❌ Terrain data not found at {terrain_file}")
        print("   This file is required for terrain-aware planning.")
        return False


def check_structure():
    """Verify directory structure"""
    import os
    
    print("\nChecking project structure...")
    
    required_dirs = [
        'src/arc_scanning',
        'src/layered_spiral',
        'src/utils',
        'data',
        'figures',
        'docs',
        'examples'
    ]
    
    all_good = True
    for dir_path in required_dirs:
        if os.path.isdir(dir_path):
            print(f"✓ {dir_path}/")
        else:
            print(f"❌ {dir_path}/ - Directory missing")
            all_good = False
    
    return all_good


def main():
    print("=" * 60)
    print("Lascar Volcano Mission Planning - Installation Check")
    print("=" * 60)
    
    checks = [
        ("Python & Packages", check_imports()),
        ("Data Files", check_data_files()),
        ("Directory Structure", check_structure())
    ]
    
    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)
    
    all_passed = all(result for _, result in checks)
    
    for check_name, result in checks:
        status = "✓ PASS" if result else "❌ FAIL"
        print(f"{status} - {check_name}")
    
    print("=" * 60)
    
    if all_passed:
        print("\n🎉 All checks passed! You're ready to run the planners.")
        print("\nQuick start:")
        print("  cd src/arc_scanning && python arc_scanning_planner.py")
        return 0
    else:
        print("\n⚠️  Some checks failed. Please fix issues above.")
        print("\nFor help, see: docs/QUICKSTART.md")
        return 1


if __name__ == "__main__":
    sys.exit(main())
