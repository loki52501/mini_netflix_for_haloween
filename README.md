# 🎃 Halloween Video Streaming Platform 👻

A complete, production-ready video streaming platform with a spooky Halloween theme. Built with FastAPI, React, PostgreSQL, Redis, and MinIO for high-quality HLS streaming with adaptive bitrate switching.

## ✨ Features

### **🚀 Performance Optimizations**
- **⚡ GPU Acceleration**: NVIDIA NVENC/NVDEC hardware acceleration (5-10x faster)
- **🔄 Parallel Processing**: Simultaneous multi-quality transcoding
- **📺 Advanced HLS**: Range requests, adaptive streaming, buffer optimization
- **💾 Smart Caching**: Redis caching for manifests, metadata, and transcoding results
- **🌐 Network Optimization**: Adaptive quality based on connection speed
- **📊 Real-time Monitoring**: GPU usage, buffer health, and system status

### **🎬 Core Features**
- **🎬 Video Upload & Management**: Drag-and-drop interface with resumable uploads
- **🔄 Automatic Transcoding**: FFmpeg-powered transcoding to multiple quality levels (1080p, 720p, 480p, 360p)
- **📺 HLS Streaming**: High-quality streaming with adaptive bitrate switching
- **🎨 Halloween Theme**: Spooky UI with animated elements and Halloween colors
- **⚡ Real-time Processing**: Redis-based job queue for video processing
- **🗄️ Scalable Storage**: MinIO S3-compatible object storage
- **🔒 Production Ready**: Secure configuration with environment variables
- **🧪 Comprehensive Testing**: Unit tests and sample video generation

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React Frontend │    │  FastAPI Backend │    │  Python Worker  │
│   (Port 3000)   │◄──►│   (Port 8000)   │◄──►│  (Transcoding)  │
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

## 🚀 Quick Start (Windows)

### Prerequisites

1. **Docker Desktop for Windows**
   - Download from: https://www.docker.com/products/docker-desktop/
   - Enable WSL 2 backend (recommended)
   - Ensure Docker Desktop is running

2. **NVIDIA GPU (Optional - for GPU acceleration)**
   - NVIDIA RTX/GTX series GPU
   - Latest NVIDIA drivers installed
   - NVIDIA Container Toolkit (for Docker GPU support)

3. **Git** (if not already installed)
   - Download from: https://git-scm.com/download/win

### Installation Steps

1. **Clone the repository**
   ```powershell
   git clone <repository-url>
   cd netflixdemo_video
   ```

2. **Create environment file**
   ```powershell
   copy env.example .env
   ```

3. **Deploy the platform**
   ```powershell
   deploy.bat
   ```
   - Uses NVIDIA CUDA 12.1.1 with Ubuntu 22.04
   - Python 3.11 with GPU acceleration
   - Advanced HLS streaming with range requests
   - Redis caching and real-time monitoring

4. **Wait for services to start** (2-3 minutes)
   ```powershell
   docker-compose logs -f
   ```

5. **Access the application**
   - **Frontend**: http://localhost:3000
   - **Backend API**: http://localhost:8000
   - **GPU Status**: http://localhost:8000/api/system/gpu-status
   - **MinIO Console**: http://localhost:9001 (admin/admin123)

## 📋 Windows PowerShell Commands

### Start the Platform
```powershell
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Check service status
docker-compose ps
```

### Stop the Platform
```powershell
# Stop all services
docker-compose down

# Stop and remove volumes (WARNING: deletes all data)
docker-compose down -v
```

### Restart Individual Services
```powershell
# Restart backend
docker-compose restart backend

# Restart worker
docker-compose restart worker

# Restart frontend
docker-compose restart frontend
```

### View Logs
```powershell
# All services
docker-compose logs

# Specific service
docker-compose logs backend
docker-compose logs worker
docker-compose logs frontend

# Follow logs in real-time
docker-compose logs -f backend
```

### Database Operations
```powershell
# Connect to PostgreSQL
docker-compose exec postgres psql -U netflix_user -d netflix_demo

# Backup database
docker-compose exec postgres pg_dump -U netflix_user netflix_demo > backup.sql

# Restore database
docker-compose exec -T postgres psql -U netflix_user -d netflix_demo < backup.sql
```

## 🎬 Using the Platform

### 1. Upload a Video
1. Open http://localhost:3000
2. Click "Upload" in the navigation
3. Drag and drop a video file or click "browse files"
4. Enter a title and description
5. Click "Upload Video"

### 2. Monitor Processing
- Videos appear in the list with "uploaded" status
- Status changes to "processing" when transcoding starts
- Status changes to "processed" when ready to stream

### 3. Watch Videos
1. Click "Watch" on any processed video
2. Use the video player controls
3. Quality automatically adjusts based on connection

## 🧪 Testing

### Run Backend Tests
```powershell
# Enter backend container
docker-compose exec backend bash

# Install test dependencies
pip install -r requirements-test.txt

# Run tests
pytest tests/ -v
```

### Create Sample Video
```powershell
# Enter sample videos directory
cd sample_videos

# Install dependencies
pip install -r requirements.txt

# Create sample video
python create_sample_video.py
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file with the following variables:

```env
# Database
POSTGRES_PASSWORD=secure_password_123

# MinIO
MINIO_ROOT_USER=minioadmin
MINIO_ROOT_PASSWORD=minioadmin123

# Security
SECRET_KEY=your-secret-key-change-in-production
```

### Customizing Video Quality

Edit `backend/config.py` to modify transcoding settings:

```python
transcoding_qualities: list = [
    {"quality": "1080p", "bitrate": 5000, "resolution": "1920x1080"},
    {"quality": "720p", "bitrate": 2500, "resolution": "1280x720"},
    {"quality": "480p", "bitrate": 1000, "resolution": "854x480"},
    {"quality": "360p", "bitrate": 500, "resolution": "640x360"}
]
```

## 🐛 Troubleshooting

### Quick Fixes

**🔧 Automated Troubleshooting:**
```powershell
# Run comprehensive diagnosis
troubleshoot.bat

# Quick Docker Desktop fix
fix-docker.bat
```

### Common Issues

1. **"unable to get image" or Docker connection errors**
   ```powershell
   # Quick fix
   fix-docker.bat
   
   # Or manually:
   # 1. Start Docker Desktop from Start Menu
   # 2. Wait for whale icon to be steady in system tray
   # 3. Restart Docker Desktop if needed
   ```

2. **Port Already in Use**
   ```powershell
   # Check what's using the port
   netstat -ano | findstr :3000
   
   # Kill the process (replace PID)
   taskkill /PID <PID> /F
   ```

3. **Docker Compose Version Warning**
   - This is fixed in the latest docker-compose.yml
   - The warning is harmless and can be ignored

4. **Services Not Starting**
   ```powershell
   # Check Docker logs
   docker-compose logs
   
   # Restart Docker Desktop
   # Or restart specific service
   docker-compose restart <service-name>
   ```

4. **Video Upload Fails**
   - Check file size (max 5GB)
   - Ensure file format is supported (MP4, AVI, MOV, MKV)
   - Check backend logs: `docker-compose logs backend`

5. **Video Not Processing**
   - Check worker logs: `docker-compose logs worker`
   - Ensure Redis is running: `docker-compose ps`
   - Restart worker: `docker-compose restart worker`

### Performance Optimization

1. **Increase Docker Resources**
   - Docker Desktop → Settings → Resources
   - **CPU**: 6+ cores recommended for 5GB files
   - **Memory**: 16GB+ recommended for large video processing
   - **Disk**: 100GB+ free space for video storage

2. **Use SSD Storage**
   - Store project on SSD for better performance
   - Configure Docker to use SSD for volumes
   - Large video files benefit significantly from SSD storage

3. **Network Optimization**
   - Use WSL 2 backend for better performance
   - Ensure stable internet connection for video streaming
   - Consider wired connection for large file uploads

## 📊 Monitoring

### Health Checks
```powershell
# Check all services
curl http://localhost:8000/health

# Check individual services
docker-compose ps
```

### Resource Usage
```powershell
# View resource usage
docker stats

# View specific container
docker stats <container-name>
```

## 🔒 Security Notes

- Change default passwords in production
- Use HTTPS in production
- Configure proper CORS settings
- Set up proper firewall rules
- Regular security updates

## 📚 API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

If you encounter issues:

1. Check the troubleshooting section
2. Review Docker logs
3. Ensure all prerequisites are met
4. Check GitHub issues for similar problems

---

**Happy Streaming! 🎃👻**
