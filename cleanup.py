#!/usr/bin/env python3
"""
Cleanup script for Netflix Video Streaming Platform
Removes unwanted files and directories to clean up the project
"""

import os
import shutil
import glob
from pathlib import Path

def delete_files_by_pattern(directory, pattern, description):
    """Delete files matching a pattern in a directory"""
    if not os.path.exists(directory):
        print(f"Directory {directory} does not exist, skipping...")
        return
    
    files = glob.glob(os.path.join(directory, pattern))
    if files:
        print(f"Found {len(files)} {description} files in {directory}")
        for file in files:
            try:
                os.remove(file)
                print(f"  Deleted: {os.path.basename(file)}")
            except Exception as e:
                print(f"  Error deleting {file}: {e}")
    else:
        print(f"No {description} files found in {directory}")

def delete_directory_contents(directory, description):
    """Delete all contents of a directory but keep the directory itself"""
    if not os.path.exists(directory):
        print(f"Directory {directory} does not exist, skipping...")
        return
    
    try:
        for item in os.listdir(directory):
            item_path = os.path.join(directory, item)
            if os.path.isfile(item_path):
                os.remove(item_path)
                print(f"  Deleted file: {item}")
            elif os.path.isdir(item_path):
                shutil.rmtree(item_path)
                print(f"  Deleted directory: {item}")
        print(f"Cleaned {description}: {directory}")
    except Exception as e:
        print(f"Error cleaning {directory}: {e}")

def main():
    """Main cleanup function"""
    print("🧹 Starting cleanup of Netflix Video Streaming Platform...")
    print("=" * 60)
    
    # Get the project root directory
    project_root = os.path.dirname(os.path.abspath(__file__))
    print(f"Project root: {project_root}")
    print()
    
    # 1. Clean up HLS video segments from worker directory
    print("1. Cleaning HLS video segments from worker directory...")
    worker_dir = os.path.join(project_root, "worker")
    delete_files_by_pattern(worker_dir, "*.ts", "HLS video segment")
    delete_files_by_pattern(worker_dir, "*.m3u8", "HLS playlist")
    print()
    
    # 2. Clean up Python cache files
    print("2. Cleaning Python cache files...")
    for root, dirs, files in os.walk(project_root):
        # Remove __pycache__ directories
        if "__pycache__" in dirs:
            pycache_path = os.path.join(root, "__pycache__")
            try:
                shutil.rmtree(pycache_path)
                print(f"  Deleted: {pycache_path}")
            except Exception as e:
                print(f"  Error deleting {pycache_path}: {e}")
        
        # Remove .pyc files
        for file in files:
            if file.endswith(('.pyc', '.pyo')):
                file_path = os.path.join(root, file)
                try:
                    os.remove(file_path)
                    print(f"  Deleted: {file_path}")
                except Exception as e:
                    print(f"  Error deleting {file_path}: {e}")
    print()
    
    # 3. Clean up video files from various directories
    print("3. Cleaning video files...")
    video_extensions = ['*.mp4', '*.avi', '*.mov', '*.mkv', '*.wmv', '*.flv', '*.webm', '*.m4v', '*.3gp']
    
    for directory in ['backend/videos', 'frontend/public', 'uploads', 'processed', 'transcoded']:
        dir_path = os.path.join(project_root, directory)
        if os.path.exists(dir_path):
            for ext in video_extensions:
                delete_files_by_pattern(dir_path, ext, f"video file ({ext})")
    print()
    
    # 4. Clean up log files
    print("4. Cleaning log files...")
    for root, dirs, files in os.walk(project_root):
        for file in files:
            if file.endswith(('.log', '.out', '.err')):
                file_path = os.path.join(root, file)
                try:
                    os.remove(file_path)
                    print(f"  Deleted: {file_path}")
                except Exception as e:
                    print(f"  Error deleting {file_path}: {e}")
    print()
    
    # 5. Clean up temporary files
    print("5. Cleaning temporary files...")
    temp_patterns = ['*.tmp', '*.temp', '*.bak', '*.backup', '*.old', '*~', '.DS_Store', 'Thumbs.db']
    
    for root, dirs, files in os.walk(project_root):
        for pattern in temp_patterns:
            for file in files:
                if file.endswith(pattern.replace('*', '')):
                    file_path = os.path.join(root, file)
                    try:
                        os.remove(file_path)
                        print(f"  Deleted: {file_path}")
                    except Exception as e:
                        print(f"  Error deleting {file_path}: {e}")
    print()
    
    # 6. Clean up Node.js files if they exist
    print("6. Cleaning Node.js files...")
    node_modules_dirs = []
    for root, dirs, files in os.walk(project_root):
        if 'node_modules' in dirs:
            node_modules_dirs.append(os.path.join(root, 'node_modules'))
    
    for node_modules_dir in node_modules_dirs:
        try:
            shutil.rmtree(node_modules_dir)
            print(f"  Deleted: {node_modules_dir}")
        except Exception as e:
            print(f"  Error deleting {node_modules_dir}: {e}")
    print()
    
    # 7. Clean up specific directories that should be empty
    print("7. Cleaning empty directories...")
    empty_dirs = ['uploads', 'processed', 'transcoded', 'hls', 'minio-data', 'redis-data', 'postgres-data']
    
    for empty_dir in empty_dirs:
        dir_path = os.path.join(project_root, empty_dir)
        if os.path.exists(dir_path):
            try:
                # Only delete if directory is empty
                if not os.listdir(dir_path):
                    os.rmdir(dir_path)
                    print(f"  Deleted empty directory: {dir_path}")
                else:
                    print(f"  Directory not empty, skipping: {dir_path}")
            except Exception as e:
                print(f"  Error with directory {dir_path}: {e}")
    print()
    
    print("=" * 60)
    print("✅ Cleanup completed!")
    print()
    print("Summary of what was cleaned:")
    print("- HLS video segments (*.ts, *.m3u8)")
    print("- Python cache files (__pycache__, *.pyc, *.pyo)")
    print("- Video files (*.mp4, *.avi, *.mov, etc.)")
    print("- Log files (*.log, *.out, *.err)")
    print("- Temporary files (*.tmp, *.temp, *.bak, etc.)")
    print("- Node.js modules (node_modules)")
    print("- Empty directories")
    print()
    print("The .gitignore file has been created to prevent these files")
    print("from being tracked in the future.")

if __name__ == "__main__":
    main()
