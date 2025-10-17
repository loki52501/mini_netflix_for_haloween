# Dedicated Server Video Streaming Without NVIDIA GPU

## 🎯 Overview

This document outlines how to deploy the video streaming platform on a dedicated server without NVIDIA GPU support, using alternative transcoding methods and optimized streaming strategies.

## 🏗️ Architecture for Non-GPU Server

### Modified Architecture
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React Frontend │    │  FastAPI Backend │    │  CPU Worker     │
│   (Port 3000)   │◄──►│   (Port 8000)   │◄──►│  (CPU Transcoding)│
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       ▼                       │
         │              ┌─────────────────┐              │
         │              │   PostgreSQL    │              │
         │              │   (Port 5432)   │              │
         │              └─────────────────┘              │
         │                       │                       │
         │                       ▼                       │
         │              ┌─────────────────┐              │
         │              │     Redis       │              │
         │              │   (Port 6379)   │              │
         │              └─────────────────┘              │
         │                       │                       │
         │                       ▼                       │
         │              ┌─────────────────┐              │
         │              │     MinIO       │              │
         │              │ (Port 9000/9001)│              │
         │              └─────────────────┘              │
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 ▼
                    ┌─────────────────┐
                    │  Video Storage  │
                    │   (HLS Files)   │
                    └─────────────────┘
```

## 🔧 Configuration Changes for Non-GPU Server

### 1. **Docker Compose Modification**

Create a new `docker-compose-cpu.yml` file:

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: netflix_demo
      POSTGRES_USER: netflix_user
      POSTGRES_PASSWORD: secure_password_123
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U netflix_user -d netflix_demo"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  minio:
    image: minio/minio:latest
    command: server /data --console-address ":9001"
    environment:
      MINIO_ROOT_USER: minioadmin
      MINIO_ROOT_PASSWORD: minioadmin123
    ports:
      - "9000:9000"
      - "9001:9001"
    volumes:
      - minio_data:/data
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:9000/minio/health/live"]
      interval: 30s
      timeout: 20s
      retries: 3

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://netflix_user:secure_password_123@postgres:5432/netflix_demo
      - REDIS_URL=redis://redis:6379
      - MINIO_ENDPOINT=minio:9000
      - MINIO_ACCESS_KEY=minioadmin
      - MINIO_SECRET_KEY=minioadmin123
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
      minio:
        condition: service_healthy
    volumes:
      - ./backend:/app
      - video_storage:/app/videos

  # CPU-only worker (no GPU support)
  worker:
    build: 
      context: ./worker
      dockerfile: Dockerfile.cpu
    environment:
      - DATABASE_URL=postgresql://netflix_user:secure_password_123@postgres:5432/netflix_demo
      - REDIS_URL=redis://redis:6379
      - MINIO_ENDPOINT=minio:9000
      - MINIO_ACCESS_KEY=minioadmin
      - MINIO_SECRET_KEY=minioadmin123
    depends_on:
      - postgres
      - redis
      - minio
    volumes:
      - ./worker:/app
      - video_storage:/app/videos

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - VITE_API_URL=http://localhost:8000
    depends_on:
      - backend

volumes:
  postgres_data:
  minio_data:
  video_storage:
```

### 2. **CPU-Only Worker Dockerfile**

Create `worker/Dockerfile.cpu`:

```dockerfile
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create videos directory
RUN mkdir -p /app/videos

# Run the worker
CMD ["python", "worker.py"]
```

### 3. **CPU Transcoder Configuration**

Modify `worker/transcoder.py` for CPU optimization:

```python
import subprocess
import os
import json
import logging
from typing import Dict, List, Optional
from config import settings

logger = logging.getLogger(__name__)

class CPUVideoTranscoder:
    def __init__(self):
        self.qualities = settings.transcoding_qualities
        # Optimize for CPU transcoding
        self.cpu_threads = os.cpu_count() or 4
    
    def get_video_info(self, input_path: str) -> Dict:
        """Get video information using ffprobe"""
        try:
            cmd = [
                'ffprobe',
                '-v', 'quiet',
                '-print_format', 'json',
                '-show_format',
                '-show_streams',
                input_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            info = json.loads(result.stdout)
            
            # Find video stream
            video_stream = None
            for stream in info['streams']:
                if stream['codec_type'] == 'video':
                    video_stream = stream
                    break
            
            if not video_stream:
                raise ValueError("No video stream found")
            
            return {
                'duration': float(info['format']['duration']),
                'width': int(video_stream['width']),
                'height': int(video_stream['height']),
                'bitrate': int(info['format'].get('bit_rate', 0)),
                'codec': video_stream['codec_name']
            }
            
        except subprocess.CalledProcessError as e:
            logger.error(f"ffprobe failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Error getting video info: {e}")
            raise
    
    def transcode_to_hls(self, input_path: str, output_dir: str, video_id: int) -> List[Dict]:
        """Transcode video to HLS with CPU optimization"""
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Get video info
        video_info = self.get_video_info(input_path)
        logger.info(f"Video info: {video_info}")
        
        variants = []
        segment_duration = 6  # 6-second segments
        
        # Generate master playlist
        master_playlist_path = os.path.join(output_dir, "playlist.m3u8")
        
        with open(master_playlist_path, 'w') as f:
            f.write("#EXTM3U\n")
            f.write("#EXT-X-VERSION:3\n\n")
        
        # Transcode each quality level with CPU optimization
        for quality_config in self.qualities:
            quality = quality_config['quality']
            bitrate = quality_config['bitrate']
            resolution = quality_config['resolution']
            
            # Skip if source resolution is smaller than target
            if video_info['width'] < int(resolution.split('x')[0]):
                logger.info(f"Skipping {quality} - source resolution too small")
                continue
            
            # Output paths
            playlist_path = os.path.join(output_dir, f"{quality}.m3u8")
            segment_pattern = os.path.join(output_dir, f"{quality}_%03d.ts")
            
            # CPU-optimized FFmpeg command
            cmd = [
                'ffmpeg',
                '-i', input_path,
                '-c:v', 'libx264',  # CPU encoder
                '-preset', 'fast',  # Faster encoding
                '-crf', '23',       # Constant quality
                '-threads', str(self.cpu_threads),  # Use all CPU cores
                '-c:a', 'aac',
                '-b:v', f'{bitrate}k',
                '-s', resolution,
                '-hls_time', str(segment_duration),
                '-hls_playlist_type', 'vod',
                '-hls_segment_filename', segment_pattern,
                '-f', 'hls',
                '-y',  # Overwrite output files
                playlist_path
            ]
            
            try:
                logger.info(f"Transcoding {quality} with CPU...")
                result = subprocess.run(cmd, capture_output=True, text=True, check=True)
                logger.info(f"Transcoding {quality} completed")
                
                # Add to master playlist
                with open(master_playlist_path, 'a') as f:
                    f.write(f"#EXT-X-STREAM-INF:BANDWIDTH={bitrate * 1000},RESOLUTION={resolution}\n")
                    f.write(f"{quality}.m3u8\n\n")
                
                variants.append({
                    'quality': quality,
                    'bitrate': bitrate,
                    'resolution': resolution,
                    'playlist_path': playlist_path,
                    'status': 'completed'
                })
                
            except subprocess.CalledProcessError as e:
                logger.error(f"Transcoding {quality} failed: {e}")
                logger.error(f"FFmpeg stderr: {e.stderr}")
                variants.append({
                    'quality': quality,
                    'bitrate': bitrate,
                    'resolution': resolution,
                    'playlist_path': playlist_path,
                    'status': 'failed',
                    'error': str(e)
                })
        
        return variants
```

### 4. **Worker Configuration Update**

Update `worker/worker.py` to use CPU transcoder:

```python
# Replace GPU transcoder import
# from gpu_transcoder import GPUVideoTranscoder
from transcoder import CPUVideoTranscoder

# Initialize CPU transcoder
transcoder = CPUVideoTranscoder()
```

### 5. **GPU Status Modification**

Update `backend/gpu_status.py` for CPU-only servers:

```python
def get_comprehensive_gpu_status() -> Dict[str, Any]:
    """Get comprehensive status for CPU-only server"""
    return {
        "gpu_available": False,
        "cpu_transcoding": True,
        "cpu_cores": os.cpu_count(),
        "transcoding_method": "CPU (libx264)",
        "performance_note": "CPU transcoding is slower but more compatible",
        "recommendations": [
            "Consider using a server with more CPU cores for better performance",
            "Use faster CPU presets for quicker transcoding",
            "Monitor CPU usage during transcoding operations"
        ]
    }
```

## 🚀 Deployment Instructions

### 1. **Server Requirements**
- **CPU**: Multi-core processor (8+ cores recommended)
- **RAM**: 16GB+ recommended
- **Storage**: SSD recommended for better I/O performance
- **Network**: High bandwidth for video streaming

### 2. **Deployment Steps**

```bash
# 1. Clone the repository
git clone <repository-url>
cd netflixdemo_video

# 2. Create environment file
cp env.example .env

# 3. Deploy with CPU-only configuration
docker-compose -f docker-compose-cpu.yml up -d

# 4. Wait for services to start
docker-compose -f docker-compose-cpu.yml logs -f

# 5. Access the application
# Frontend: http://your-server-ip:3000
# Backend API: http://your-server-ip:8000
```

### 3. **Performance Optimization**

#### **CPU Optimization Settings**
```python
# In transcoder.py
class CPUVideoTranscoder:
    def __init__(self):
        self.cpu_threads = os.cpu_count() or 4
        # Use faster preset for better performance
        self.ffmpeg_preset = 'fast'  # Options: ultrafast, superfast, veryfast, faster, fast
```

#### **FFmpeg Optimization**
```bash
# Use hardware acceleration if available (Intel Quick Sync, AMD VCE)
ffmpeg -hwaccel qsv -i input.mp4 -c:v h264_qsv output.mp4

# Or use software optimization
ffmpeg -i input.mp4 -c:v libx264 -preset fast -crf 23 -threads 8 output.mp4
```

## 📊 Performance Comparison

### **GPU vs CPU Transcoding**

| Aspect | GPU (NVIDIA) | CPU (libx264) |
|--------|--------------|---------------|
| **Speed** | 5-10x faster | Baseline |
| **Quality** | Excellent | Excellent |
| **Compatibility** | Requires NVIDIA | Universal |
| **Power Usage** | Higher | Lower |
| **Cost** | Higher hardware cost | Lower hardware cost |

### **CPU Transcoding Performance**
- **4-core CPU**: ~1x real-time for 1080p
- **8-core CPU**: ~2x real-time for 1080p
- **16-core CPU**: ~4x real-time for 1080p

## 🔧 Alternative Solutions

### 1. **Cloud Transcoding Services**
```python
# Integration with cloud services
class CloudTranscoder:
    def __init__(self):
        self.aws_media_convert = boto3.client('mediaconvert')
        self.azure_media_services = MediaServicesClient()
    
    def transcode_video(self, input_url: str, output_config: dict):
        # Use cloud-based transcoding services
        pass
```

### 2. **External GPU Server**
```yaml
# Separate GPU server for transcoding
services:
  gpu-worker:
    image: nvidia/cuda:12.1-devel-ubuntu22.04
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
```

### 3. **Pre-transcoded Content**
```python
# Upload pre-transcoded HLS content
class PreTranscodedUpload:
    def upload_hls_content(self, hls_directory: str, video_id: int):
        # Upload already transcoded HLS files
        pass
```

## 🎯 Best Practices for CPU-Only Servers

### 1. **Resource Management**
- Monitor CPU usage during transcoding
- Implement transcoding queues to prevent overload
- Use CPU affinity for better performance

### 2. **Quality vs Speed Balance**
```python
# Adjust quality settings based on server capacity
QUALITY_PRESETS = {
    'fast': {'preset': 'ultrafast', 'crf': 28},
    'balanced': {'preset': 'fast', 'crf': 23},
    'quality': {'preset': 'medium', 'crf': 18}
}
```

### 3. **Caching Strategy**
- Cache transcoded content aggressively
- Use CDN for video delivery
- Implement smart pre-transcoding

### 4. **Monitoring & Alerting**
```python
# Monitor transcoding performance
def monitor_transcoding_performance():
    cpu_usage = psutil.cpu_percent()
    memory_usage = psutil.virtual_memory().percent
    
    if cpu_usage > 90:
        logger.warning("High CPU usage during transcoding")
    
    if memory_usage > 85:
        logger.warning("High memory usage during transcoding")
```

## 🚀 Conclusion

While GPU acceleration provides significant performance benefits, CPU-only transcoding is a viable solution for dedicated servers without NVIDIA GPUs. The key is to optimize the CPU transcoding process, implement proper resource management, and consider alternative solutions like cloud transcoding services for high-volume scenarios.

The modified architecture maintains all the core functionality while adapting to hardware constraints, ensuring a robust video streaming platform that can be deployed on any dedicated server.
