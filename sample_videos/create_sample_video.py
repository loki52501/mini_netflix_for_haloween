#!/usr/bin/env python3
"""
Script to create a sample Halloween video for testing purposes.
This creates a simple animated video with Halloween-themed content.
"""

import cv2
import numpy as np
import os
from datetime import datetime

def create_halloween_video(output_path="sample_halloween.mp4", duration=30, fps=30):
    """
    Create a simple Halloween-themed video for testing.
    
    Args:
        output_path: Path where the video will be saved
        duration: Duration of the video in seconds
        fps: Frames per second
    """
    
    # Video properties
    width, height = 1920, 1080
    total_frames = duration * fps
    
    # Create video writer
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    print(f"Creating Halloween video: {output_path}")
    print(f"Duration: {duration}s, Resolution: {width}x{height}, FPS: {fps}")
    
    for frame_num in range(total_frames):
        # Create a dark background
        frame = np.zeros((height, width, 3), dtype=np.uint8)
        
        # Add some Halloween colors
        progress = frame_num / total_frames
        
        # Animate background colors
        bg_color = (
            int(20 + 10 * np.sin(progress * 4 * np.pi)),  # Red
            int(10 + 5 * np.sin(progress * 3 * np.pi)),   # Green  
            int(40 + 20 * np.sin(progress * 2 * np.pi))   # Blue
        )
        frame[:, :] = bg_color
        
        # Add some animated elements
        center_x, center_y = width // 2, height // 2
        
        # Animated circle (pumpkin)
        radius = 100 + int(20 * np.sin(progress * 6 * np.pi))
        cv2.circle(frame, (center_x, center_y), radius, (255, 165, 0), -1)
        
        # Eyes
        eye_y = center_y - 30
        cv2.circle(frame, (center_x - 30, eye_y), 15, (0, 0, 0), -1)
        cv2.circle(frame, (center_x + 30, eye_y), 15, (0, 0, 0), -1)
        
        # Mouth
        mouth_points = np.array([
            [center_x - 40, center_y + 20],
            [center_x - 20, center_y + 40],
            [center_x + 20, center_y + 40],
            [center_x + 40, center_y + 20]
        ], np.int32)
        cv2.fillPoly(frame, [mouth_points], (0, 0, 0))
        
        # Add floating bats
        for i in range(3):
            bat_x = int(200 + i * 400 + 100 * np.sin(progress * 4 * np.pi + i))
            bat_y = int(200 + 50 * np.sin(progress * 3 * np.pi + i))
            cv2.circle(frame, (bat_x, bat_y), 8, (50, 50, 50), -1)
        
        # Add text
        text = "HALLOWEEN NIGHT"
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 2
        thickness = 3
        
        # Get text size for centering
        (text_width, text_height), _ = cv2.getTextSize(text, font, font_scale, thickness)
        text_x = (width - text_width) // 2
        text_y = height - 100
        
        # Add text shadow
        cv2.putText(frame, text, (text_x + 2, text_y + 2), font, font_scale, (0, 0, 0), thickness + 2)
        # Add main text
        cv2.putText(frame, text, (text_x, text_y), font, font_scale, (255, 255, 255), thickness)
        
        # Add timestamp
        timestamp = f"Frame: {frame_num + 1}/{total_frames}"
        cv2.putText(frame, timestamp, (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        
        # Write frame
        out.write(frame)
        
        # Progress indicator
        if frame_num % (total_frames // 10) == 0:
            progress_percent = (frame_num / total_frames) * 100
            print(f"Progress: {progress_percent:.1f}%")
    
    # Release everything
    out.release()
    cv2.destroyAllWindows()
    
    # Get file size
    file_size = os.path.getsize(output_path)
    file_size_mb = file_size / (1024 * 1024)
    
    print(f"Video created successfully!")
    print(f"File size: {file_size_mb:.2f} MB")
    print(f"Location: {os.path.abspath(output_path)}")

if __name__ == "__main__":
    # Create the sample video
    create_halloween_video()
    
    print("\n" + "="*50)
    print("Sample video created! You can now:")
    print("1. Upload it through the web interface")
    print("2. Test the transcoding process")
    print("3. Verify HLS streaming works")
    print("="*50)


