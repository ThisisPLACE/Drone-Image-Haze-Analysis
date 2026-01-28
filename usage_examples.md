# Usage Examples

This document provides detailed examples of using the Drone Image Haze Analysis System in various scenarios.

## Table of Contents

- [Basic Usage](#basic-usage)
- [Common Scenarios](#common-scenarios)
- [Advanced Usage](#advanced-usage)
- [Interpreting Results](#interpreting-results)
- [Troubleshooting](#troubleshooting)

## Basic Usage

### Example 1: Single Mission Folder

Process a single mission folder with default settings:

```bash
python haze_analyzer.py /data/missions/LOG_001
```

**Expected Output:**
```
======================================================================
  DRONE IMAGE HAZE ANALYSIS - CPU OPTIMIZED
======================================================================

Analyzing images in: /data/missions/LOG_001

Found 120 images in 1 folder(s)
CPU Parallel Processing: ENABLED with 8 workers
======================================================================

FOLDER [1/1]: LOG_001
Location: /data/missions/LOG_001
Images: 120
======================================================================

Processing 120 images in parallel with 8 workers...
──────────────────────────────────────────────────────────────────────
[1/120] IMG_0001.jpg                   | Haze: 23.5 | Contrast: 58.3 | Light Haze
...

✓ Folder complete! Results saved to: haze_analysis_001.csv
✓ Processed 120 images in 8.45s (14.2 images/sec)
```

### Example 2: Multiple Mission Folders

Process multiple missions at once:

```bash
python haze_analyzer.py /data/missions
```

**Directory Structure:**
```
/data/missions/
├── LOG_001/
│   ├── IMG_0001.jpg
│   └── IMG_0002.jpg
├── LOG_002/
│   ├── IMG_0101.jpg
│   └── IMG_0102.jpg
└── LOG_003/
    └── IMG_0201.jpg
```

**Result:**
- Each folder gets its own CSV: `haze_analysis_001.csv`, `haze_analysis_002.csv`, etc.
- All processed sequentially with summary at the end

### Example 3: Custom Worker Count

Control the number of parallel workers:

```bash
# Use 4 workers (good for laptops)
python haze_analyzer.py /data/missions 4

# Use 16 workers (good for workstations)
python haze_analyzer.py /data/missions 16
```

**When to adjust workers:**
- **Low (2-4)**: Laptop or limited RAM
- **Medium (4-8)**: Desktop with 8-16GB RAM
- **High (12-16+)**: Workstation with 32GB+ RAM

## Common Scenarios

### Scenario 1: BVLOS Mission Quality Check

**Use Case:** Check if images from high-altitude BVLOS flight are usable

```bash
python haze_analyzer.py /missions/tonga_bvlos_20260128
```

**What to look for in results:**
- Haze scores > 60 = Consider re-flight
- Haze scores 40-60 = Review manually
- Haze scores < 40 = Likely usable

### Scenario 2: Compare Morning vs Afternoon Flights

**Directory Structure:**
```
/daily_flights/
├── morning_flight/
└── afternoon_flight/
```

```bash
python haze_analyzer.py /daily_flights
```

**Analysis:**
- Open both CSV files
- Compare average haze scores
- Determine optimal flight time

### Scenario 3: Urgent Mission Decision

**Use Case:** Quick check during field operations

```bash
# Process current mission folder
python haze_analyzer.py . 16

# Review CSV immediately
cat haze_analysis_*.csv | grep "Heavy Haze" | wc -l
```

**Decision making:**
- If > 30% Heavy Haze → Re-fly
- If 10-30% Heavy Haze → Review selectively
- If < 10% Heavy Haze → Proceed

### Scenario 4: Windows Path with Spaces

```bash
python haze_analyzer.py "C:\Users\John Smith\Drone Missions\Flight 001"
```

**Note:** Always use quotes for paths with spaces

### Scenario 5: Network Drive Processing

```bash
# Mount network drive first
# Linux/Mac:
python haze_analyzer.py /mnt/network/missions

# Windows:
python haze_analyzer.py "Z:\missions"
```

## Advanced Usage

### Batch Script for Daily Processing

**Linux/Mac (`process_daily.sh`):**
```bash
#!/bin/bash
DATE=$(date +%Y%m%d)
MISSION_DIR="/data/missions/${DATE}"
LOG_FILE="/logs/haze_analysis_${DATE}.log"

python haze_analyzer.py "$MISSION_DIR" 8 | tee "$LOG_FILE"

echo "Processing complete for ${DATE}"
```

**Windows (`process_daily.bat`):**
```batch
@echo off
set DATE=%DATE:~-4%%DATE:~3,2%%DATE:~0,2%
set MISSION_DIR=C:\Missions\%DATE%
set LOG_FILE=C:\Logs\haze_analysis_%DATE%.log

python haze_analyzer.py "%MISSION_DIR%" 8 > "%LOG_FILE%" 2>&1

echo Processing complete for %DATE%
```

### Filter Results by Condition

**Linux/Mac:**
```bash
# Find all Heavy Haze images
grep "Heavy Haze" haze_analysis_*.csv

# Count images by condition
grep -o "[^,]*$" haze_analysis_001.csv | sort | uniq -c

# Export only problematic images
awk -F',' '$5 ~ /Heavy|Moderate/ {print $1}' haze_analysis_001.csv > refly_list.txt
```

**Windows (PowerShell):**
```powershell
# Find all Heavy Haze images
Select-String "Heavy Haze" haze_analysis_*.csv

# Count images by condition
Import-Csv haze_analysis_001.csv | Group-Object condition | Select Name, Count

# Export problematic images
Import-Csv haze_analysis_001.csv | Where-Object {$_.condition -match "Heavy|Moderate"} | Select image_name | Export-Csv refly_list.csv
```

### Automate Re-flight Decision

**Python script (`auto_decision.py`):**
```python
import pandas as pd
import sys

def analyze_mission(csv_file, threshold=60, percentage=0.3):
    """
    Analyze CSV and recommend re-flight if needed.
    
    Args:
        csv_file: Path to haze analysis CSV
        threshold: Haze score threshold
        percentage: Max acceptable percentage of bad images
    """
    df = pd.read_csv(csv_file)
    
    total_images = len(df)
    bad_images = len(df[df['haze_score'] > threshold])
    bad_percentage = bad_images / total_images
    
    print(f"Total Images: {total_images}")
    print(f"Bad Images (haze > {threshold}): {bad_images}")
    print(f"Percentage: {bad_percentage*100:.1f}%")
    
    if bad_percentage > percentage:
        print(f"\n❌ RECOMMENDATION: RE-FLIGHT REQUIRED")
        print(f"   {bad_percentage*100:.1f}% of images exceed threshold")
    else:
        print(f"\n✅ RECOMMENDATION: MISSION ACCEPTABLE")
        print(f"   Only {bad_percentage*100:.1f}% of images exceed threshold")
    
    return bad_percentage <= percentage

if __name__ == "__main__":
    csv_file = sys.argv[1] if len(sys.argv) > 1 else "haze_analysis_001.csv"
    analyze_mission(csv_file)
```

**Usage:**
```bash
python auto_decision.py haze_analysis_001.csv
```

## Interpreting Results

### CSV Fields Explained

```csv
image_name,haze_score,contrast,avg_brightness,condition
IMG_0001.jpg,23.45,58.32,145.67,Light Haze
```

- **image_name**: Original filename
- **haze_score**: 0-100 (higher = more haze)
- **contrast**: Standard deviation of pixel values (higher = sharper)
- **avg_brightness**: Mean pixel value 0-255
- **condition**: Classification result

### Score Interpretation Guide

| Haze Score | Contrast | Brightness | Likely Condition | Action |
|------------|----------|------------|------------------|--------|
| 0-20       | > 60     | 120-160    | Clear sky        | ✅ Use |
| 21-40      | 45-60    | 130-170    | Light haze       | ✅ Use |
| 41-60      | 30-45    | 150-180    | Moderate haze    | ⚠️ Review |
| 61-80      | 20-30    | 170-200    | Heavy haze       | ❌ Consider re-flight |
| 81-100     | < 20     | > 190      | Very heavy haze  | ❌ Re-flight needed |

### Real-World Examples

**Example 1: Clear Morning Flight**
```csv
IMG_0001.jpg,15.23,72.45,132.89,Clear
IMG_0002.jpg,18.67,68.32,128.45,Clear
IMG_0003.jpg,22.11,65.78,135.67,Light Haze
```
**Analysis:** Excellent conditions, all images usable

**Example 2: Afternoon with Building Haze**
```csv
IMG_0050.jpg,38.45,52.33,155.22,Light Haze
IMG_0051.jpg,45.67,48.12,162.89,Moderate Haze
IMG_0052.jpg,58.23,41.56,171.34,Moderate Haze
```
**Analysis:** Progressive deterioration, early images better

**Example 3: Cloud Layer Encounter**
```csv
IMG_0100.jpg,25.34,61.22,142.11,Light Haze
IMG_0101.jpg,72.89,28.45,185.67,Heavy Haze
IMG_0102.jpg,68.34,31.22,179.23,Heavy Haze
```
**Analysis:** Sudden jump indicates cloud layer, re-fly those sections

## Troubleshooting

### Issue: "No JPG images found"

**Solution:**
```bash
# Check if images exist
ls /path/to/images/*.jpg

# Check file extensions
ls /path/to/images/

# Verify path is correct
python haze_analyzer.py "$(pwd)/images"
```

### Issue: Processing is very slow

**Solutions:**
1. Reduce workers: `python haze_analyzer.py /path 4`
2. Check system resources: `top` or Task Manager
3. Close other applications
4. Process smaller batches

### Issue: High memory usage

**Solutions:**
- Reduce worker count
- Process folders one at a time
- Close other applications
- The quarter-resolution already helps with this

### Issue: CSV file not created

**Possible causes:**
- No images successfully processed
- Permission denied in output directory
- Images are corrupted

**Check:**
```bash
# Verify write permissions
touch /output/directory/test.txt
rm /output/directory/test.txt

# Run with verbose output
python haze_analyzer.py /path/to/images 2>&1 | tee output.log
```

### Issue: "ERROR" for all images

**Solution:**
- Check image format (must be JPG/JPEG)
- Verify images aren't corrupted
- Try with a known-good image first

---

For more help, please [open an issue](https://github.com/PLACE-Tech/drone-haze-analysis/issues) on GitHub.