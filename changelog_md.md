# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-01-28

### Added
- Initial release of Drone Image Haze Analysis System
- CPU parallel processing with ThreadPoolExecutor
- Multi-factor haze scoring (contrast, brightness, saturation)
- Recursive directory scanning for batch processing
- Automated CSV report generation per mission folder
- Quarter-resolution optimization for 4x speed improvement
- Support for JPG/JPEG formats (case-insensitive)
- Smart LOG number extraction from directory paths
- Real-time progress display with processing statistics
- Comprehensive error handling with timeout protection
- Field-tested during BVLOS operations in Kingdom of Tonga

### Features
- Process 15-50 images/second on standard hardware
- Automatic worker count detection based on CPU cores
- Manual worker count override option
- Interactive and command-line modes
- Four-level classification system (Clear, Light Haze, Moderate Haze, Heavy Haze)
- Human-readable processing time reports
- Per-folder and overall performance metrics

### Technical
- Built with OpenCV 4.5+ and NumPy
- Python 3.7+ compatibility
- No GPU required
- HSV color space analysis
- Weighted haze scoring algorithm

## [Unreleased]

### Planned
- Unit tests
- Support for TIFF and PNG formats
- GPU acceleration (CUDA) support
- Web-based interface
- Real-time video feed analysis
- Additional metrics (sharpness, exposure)
- Progress bar visualization
- Configuration file support

---

For detailed changes in each version, see the [commit history](https://github.com/PLACE-Tech/drone-haze-analysis/commits/main).