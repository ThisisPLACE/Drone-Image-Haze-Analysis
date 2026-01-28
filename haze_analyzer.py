"""
Drone Image Haze Analysis Tool - CPU Optimized
===============================================
Analyzes drone images for haze conditions using parallel CPU processing.

Features:
- Recursive directory processing
- CPU parallel processing for optimal speed
- Quarter-resolution downsampling for efficiency
- Individual CSV results per folder
- Detailed performance metrics

Requirements:
    pip install opencv-python numpy

Usage:
    python cloud_analyzer.py /path/to/images
    python cloud_analyzer.py /path/to/images 8  # Specify 8 workers
    python cloud_analyzer.py  # Interactive mode
"""

import cv2
import numpy as np
import os
import csv
import re
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

def analyze_cloud_cover(image_path):
    """
    Analyze haze condition in a drone image.
    
    Args:
        image_path: Path to the image file
    
    Returns:
        dict: Contains haze_score, contrast, avg_brightness, and condition
              Returns None if image cannot be processed
    """
    try:
        # Read image
        img = cv2.imread(str(image_path))
        if img is None:
            return None
        
        # Downsample to quarter resolution for faster processing
        height, width = img.shape[:2]
        img = cv2.resize(img, (width // 4, height // 4), interpolation=cv2.INTER_LINEAR)
        
        # Convert to different color spaces for analysis
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # HAZE DETECTION METRICS
        # Haze reduces contrast and increases brightness uniformly
        
        # Calculate image contrast using standard deviation
        contrast = float(np.std(gray))
        
        # Calculate average brightness
        avg_brightness = float(np.mean(gray))
        
        # Calculate color saturation (low saturation indicates haze)
        avg_saturation = float(np.mean(hsv[:, :, 1]))
        
        # Haze score (0-100, higher = more haze)
        # Normalize and combine factors
        contrast_factor = max(0, 1 - (contrast / 70))  # Lower contrast = more haze
        brightness_factor = min(1, avg_brightness / 200)  # Higher brightness contributes
        saturation_factor = max(0, 1 - (avg_saturation / 100))  # Lower saturation = more haze
        
        haze_score = (contrast_factor * 0.5 + saturation_factor * 0.3 + brightness_factor * 0.2) * 100
        
        # DETERMINE CONDITION
        if haze_score > 60:
            condition = "Heavy Haze"
        elif haze_score > 40:
            condition = "Moderate Haze"
        elif haze_score > 20:
            condition = "Light Haze"
        else:
            condition = "Clear"
        
        return {
            'haze_score': round(haze_score, 2),
            'contrast': round(contrast, 2),
            'avg_brightness': round(avg_brightness, 2),
            'condition': condition
        }
    
    except Exception as e:
        print(f"    Error processing {Path(image_path).name}: {e}")
        return None

def process_directory(input_dir, batch_size=None):
    """
    Process all JPG images recursively in subdirectories and save results to CSV.
    Each subdirectory gets its own CSV file named after the folder.
    
    Args:
        input_dir: Path to parent directory containing subdirectories with drone images
        batch_size: Number of images to process in parallel (None = use all CPU cores)
    """
    input_path = Path(input_dir)
    
    if not input_path.exists():
        print(f"Error: Directory '{input_dir}' does not exist.")
        return
    
    # Find all JPG images recursively (avoid duplicates on case-insensitive systems)
    image_files_set = set()
    image_files_set.update(input_path.rglob('*.jpg'))
    image_files_set.update(input_path.rglob('*.JPG'))
    image_files_set.update(input_path.rglob('*.jpeg'))
    image_files_set.update(input_path.rglob('*.JPEG'))
    image_files = sorted(list(image_files_set))
    
    if not image_files:
        print(f"No JPG images found in '{input_dir}' or its subdirectories")
        return
    
    # Group images by their immediate parent directory
    images_by_folder = {}
    for img_file in image_files:
        parent_folder = img_file.parent
        if parent_folder not in images_by_folder:
            images_by_folder[parent_folder] = []
        images_by_folder[parent_folder].append(img_file)
    
    # Determine number of workers
    if batch_size is None:
        batch_size = os.cpu_count() or 4
    
    print(f"\nFound {len(image_files)} images in {len(images_by_folder)} folder(s)")
    print(f"CPU Parallel Processing: ENABLED with {batch_size} workers")
    print("="*70)
    
    # Start timing
    overall_start = time.time()
    
    # Process each folder separately
    total_processed = 0
    for folder_idx, (folder_path, folder_images) in enumerate(images_by_folder.items(), 1):
        folder_name = folder_path.name
        print(f"\n{'='*70}")
        print(f"FOLDER [{folder_idx}/{len(images_by_folder)}]: {folder_name}")
        print(f"Location: {folder_path}")
        print(f"Images: {len(folder_images)}")
        print("="*70)
        
        folder_start = time.time()
        
        # Process images in parallel using ThreadPoolExecutor
        print(f"\nProcessing {len(folder_images)} images in parallel with {batch_size} workers...")
        print(f"{'─'*70}")
        
        # Process images and collect results
        results = []
        processed_count = 0
        
        with ThreadPoolExecutor(max_workers=batch_size) as executor:
            # Submit all tasks and get futures
            future_to_img = {executor.submit(analyze_cloud_cover, str(img)): img for img in folder_images}
            
            # Process results as they complete
            for future in as_completed(future_to_img):
                img_file = future_to_img[future]
                processed_count += 1
                
                try:
                    analysis = future.result(timeout=30)  # 30 second timeout per image
                    
                    if analysis:
                        print(f"[{processed_count}/{len(folder_images)}] {img_file.name:30s} | "
                              f"Haze: {analysis['haze_score']:5.1f} | "
                              f"Contrast: {analysis['contrast']:5.1f} | "
                              f"{analysis['condition']}")
                        
                        results.append({
                            'image_name': img_file.name,
                            'haze_score': analysis['haze_score'],
                            'contrast': analysis['contrast'],
                            'avg_brightness': analysis['avg_brightness'],
                            'condition': analysis['condition']
                        })
                    else:
                        print(f"[{processed_count}/{len(folder_images)}] {img_file.name:30s} | ERROR")
                
                except Exception as e:
                    print(f"[{processed_count}/{len(folder_images)}] {img_file.name:30s} | ERROR: {e}")
        
        folder_time = time.time() - folder_start
        
        # Save results to CSV in the same folder with images
        if results:
            # Extract numeric code from path after "LOG_" (case-insensitive)
            folder_path_str = str(folder_path)
            log_code = folder_name  # Default to folder name
            
            # Search for LOG_ pattern (case-insensitive)
            match = re.search(r'LOG[_-](\d+)', folder_path_str, re.IGNORECASE)
            if match:
                log_code = match.group(1)
            
            output_csv = folder_path / f'haze_analysis_{log_code}.csv'
            
            with open(output_csv, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=[
                    'image_name', 'haze_score', 
                    'contrast', 'avg_brightness', 'condition'
                ])
                writer.writeheader()
                writer.writerows(results)
            
            fps = len(results) / folder_time if folder_time > 0 else 0
            print(f"\n✓ Folder complete! Results saved to: {output_csv}")
            print(f"✓ Processed {len(results)} images in {folder_time:.2f}s ({fps:.1f} images/sec)")
            total_processed += len(results)
        else:
            print(f"\n✗ No images were successfully processed in {folder_name}")
    
    # Calculate total time
    overall_time = time.time() - overall_start
    overall_fps = total_processed / overall_time if overall_time > 0 else 0
    
    # Format time in human-readable format
    hours = int(overall_time // 3600)
    minutes = int((overall_time % 3600) // 60)
    seconds = overall_time % 60
    
    if hours > 0:
        time_str = f"{hours}h {minutes}m {seconds:.1f}s"
    elif minutes > 0:
        time_str = f"{minutes}m {seconds:.1f}s"
    else:
        time_str = f"{seconds:.2f}s"
    
    print("\n" + "="*70)
    print(f"\n🎉 ALL PROCESSING COMPLETE!")
    print(f"✓ Total images processed: {total_processed}")
    print(f"✓ Total folders processed: {len(images_by_folder)}")
    print(f"✓ Total processing time: {time_str}")
    print(f"✓ Average speed: {overall_fps:.1f} images/sec")
    print("="*70)

if __name__ == "__main__":
    import sys
    
    print("\n" + "="*70)
    print("  DRONE IMAGE HAZE ANALYSIS - CPU OPTIMIZED")
    print("="*70)
    
    if len(sys.argv) > 1:
        directory = sys.argv[1]
        workers = int(sys.argv[2]) if len(sys.argv) > 2 else None
    else:
        print("\nEnter the directory path containing your drone images.")
        print("Examples:")
        print("  Windows: C:\\Users\\YourName\\Pictures\\Drone")
        print("  Mac/Linux: /Users/YourName/Pictures/Drone")
        print("  Current directory: .")
        print("-" * 70)
        directory = input("\nDirectory path: ").strip()
        
        # Remove quotes if user included them
        directory = directory.strip('"').strip("'")
        
        workers_input = input(f"Number of parallel workers (press Enter for auto): ").strip()
        workers = int(workers_input) if workers_input else None
    
    # Convert to absolute path
    directory = os.path.abspath(directory)
    print(f"\nAnalyzing images in: {directory}")
    
    process_directory(directory, batch_size=workers)
