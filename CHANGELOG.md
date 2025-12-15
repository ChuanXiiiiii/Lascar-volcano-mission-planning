# Changelog

All notable changes to this project will be documented in this file.

## [1.0.1] - 2025-12-14

### Fixed
- **Terrain Data Integration**: Fixed hardcoded paths to use relative paths (`data/output_SRTMGL1.tif`)
- **GeoTIFF Support**: Added tifffile + imagecodecs for compressed terrain data handling
- **Code Cleanup**: Removed all emoji symbols for universal compatibility and terminal consistency

### Changed
- **VTOL Visualization**: Replaced time allocation chart with Mission Time Breakdown table format
  - Now displays precise time values in seconds/minutes for Original vs VTOL Optimized modes
  - Shows time differences and hover percentage for clearer analysis
- **Energy Analysis Charts**: Updated 2x2 grid to include detailed time breakdown table
- **Output Paths**: Unified figure generation to `figures/` folder with relative path references
- **Dependencies**: Updated requirements for tifffile and imagecodecs with LZW compression support

### Improved
- Real Lascar volcano SRTM terrain data fully integrated in all visualizations (6.4MB figures)
- Energy calculations reflect realistic terrain-induced path modifications
- Better waypoint counts: Arc 36→59, Spiral 72→125 (terrain-optimized)
- Console output emoji-free for cross-platform compatibility

---

## [1.0.0] - 2025-12-14

### Added
- Arc scanning algorithm for horizontal plume transects
- Layered spiral algorithm for 3D volumetric sampling
- SRTM terrain integration with collision avoidance
- Wind field modeling and adaptive path adjustment
- Plume zone classification (core/transition/edge)
- 3D visualization with matplotlib
- ArduPilot-compatible waypoint export
- Comprehensive documentation and examples
- MIT License

### Features
- Real-time coverage analysis
- Energy budget estimation
- Publication-ready figures
- Multiple output formats (PNG, TXT mission files)

### Documentation
- Main README with quick start guide
- Technical documentation with algorithms
- Example scripts for both methods
- Installation and troubleshooting guide

---

## Future Releases

### [1.1.0] - Planned
- [ ] GUI for parameter adjustment
- [ ] Real-time SITL integration
- [ ] Wind data import from GRIB files
- [ ] Automated mission comparison tool

### [1.2.0] - Planned
- [ ] Multi-UAV coordination
- [ ] Dynamic replanning based on sensor feedback
- [ ] Machine learning for optimal waypoint placement

---

**Maintained by:** Ziyan Lei  
**Project Start:** November 2025  
**Repository:** [GitHub](https://github.com/yourusername/lascar-volcano-mission-planning)
