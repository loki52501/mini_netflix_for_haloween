# 🪟 Windows Setup Guide

This guide provides detailed Windows-specific setup instructions for the Halloween Video Streaming Platform.

## 📋 Prerequisites

### 1. Windows Requirements
- **Windows 10/11** (64-bit)
- **16GB RAM minimum** (32GB recommended for 5GB videos)
- **100GB free disk space** (for large video storage)
- **Stable internet connection** (wired recommended for large uploads)

### 2. Docker Desktop for Windows

#### Download and Install
1. Go to: https://www.docker.com/products/docker-desktop/
2. Download "Docker Desktop for Windows"
3. Run the installer as Administrator
4. Follow the installation wizard
5. Restart your computer when prompted

#### Configure Docker Desktop
1. **Start Docker Desktop**
2. **Enable WSL 2 Integration** (Recommended)
   - Go to Settings → General
   - Check "Use the WSL 2 based engine"
3. **Allocate Resources**
   - Go to Settings → Resources
   - **CPUs**: 6+ cores (8+ recommended for 5GB videos)
   - **Memory**: 16GB+ (32GB recommended for large video processing)
   - **Disk image size**: 100GB+ (for large video storage)
4. **Apply & Restart**

#### Verify Installation
Open PowerShell and run:
```powershell
docker --version
docker-compose --version
```

### 3. Git for Windows (Optional)
If you don't have Git installed:
1. Download from: https://git-scm.com/download/win
2. Install with default settings
3. Verify: `git --version`

## 🚀 Installation Steps

### Step 1: Download the Project

#### Option A: Using Git
```powershell
# Open PowerShell in your desired directory
git clone <repository-url>
cd netflixdemo_video
```

#### Option B: Download ZIP
1. Download the project ZIP file
2. Extract to a folder (e.g., `C:\netflixdemo_video`)
3. Open PowerShell in that folder

### Step 2: Configure Environment

```powershell
# Copy the example environment file
copy env.example .env

# Edit the .env file (optional - defaults work fine)
notepad .env
```

### Step 3: Start the Platform

```powershell
# Start all services
docker-compose up -d

# Wait for services to initialize (2-3 minutes)
# You can monitor the logs:
docker-compose logs -f
```

### Step 4: Verify Installation

Open your browser and check:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **MinIO Console**: http://localhost:9001

## 🎮 Windows PowerShell Commands

### Essential Commands

```powershell
# Start the platform
docker-compose up -d

# Stop the platform
docker-compose down

# View logs
docker-compose logs -f

# Check service status
docker-compose ps

# Restart a service
docker-compose restart backend

# View resource usage
docker stats
```

### Advanced Commands

```powershell
# Rebuild services (after code changes)
docker-compose up -d --build

# Remove everything (including data)
docker-compose down -v

# Execute commands in containers
docker-compose exec backend bash
docker-compose exec postgres psql -U netflix_user -d netflix_demo

# View specific service logs
docker-compose logs backend
docker-compose logs worker
docker-compose logs frontend
```

## 🔧 Windows-Specific Configuration

### 1. Firewall Configuration

Windows Defender Firewall might block Docker. To allow:

```powershell
# Run as Administrator
New-NetFirewallRule -DisplayName "Docker Desktop" -Direction Inbound -Protocol TCP -LocalPort 3000,8000,9000,9001 -Action Allow
```

### 2. Antivirus Exclusions

Add these paths to your antivirus exclusions:
- `C:\Users\%USERNAME%\AppData\Local\Docker`
- `C:\ProgramData\Docker`
- Your project directory

### 3. WSL 2 Setup (Recommended)

If using WSL 2 backend:

```powershell
# Enable WSL feature
dism.exe /online /enable-feature /featurename:Microsoft-Windows-Subsystem-Linux /all /norestart
dism.exe /online /enable-feature /featurename:VirtualMachinePlatform /all /norestart

# Restart computer, then install WSL 2
wsl --install
```

## 🐛 Windows Troubleshooting

### Common Issues and Solutions

#### 1. "Docker Desktop is not running" or "unable to get image" error
```powershell
# Quick fix - run the automated fix script:
fix-docker.bat

# Or manually:
# 1. Start Docker Desktop from Start Menu
# 2. Wait for it to fully initialize (whale icon steady in system tray)
# 3. Check if it's running:
Get-Process "Docker Desktop"

# 4. If still having issues, run detailed diagnosis:
troubleshoot.bat
```

#### 2. "Port already in use"
```powershell
# Find what's using the port
netstat -ano | findstr :3000

# Kill the process (replace PID with actual number)
taskkill /PID 1234 /F
```

#### 3. "Access denied" errors
```powershell
# Run PowerShell as Administrator
# Or check file permissions
icacls "C:\path\to\project" /grant Everyone:F /T
```

#### 4. Services not starting
```powershell
# Check Docker logs
docker-compose logs

# Restart Docker Desktop
# Or restart specific service
docker-compose restart backend
```

#### 5. Slow performance
- Increase Docker Desktop resources (Settings → Resources)
- Use SSD storage for the project
- Close unnecessary applications
- Enable WSL 2 backend

#### 6. Network connectivity issues
```powershell
# Reset Docker network
docker network prune

# Restart Docker Desktop
# Check Windows Firewall settings
```

### Performance Optimization

#### 1. Docker Desktop Settings
- **CPUs**: 4+ cores
- **Memory**: 8GB+ (16GB recommended)
- **Enable WSL 2**: Better performance on Windows
- **Use SSD**: Store project on SSD drive

#### 2. Windows Settings
- **Disable Windows Defender real-time scanning** for project folder
- **Close unnecessary applications**
- **Use wired internet connection** for better streaming

#### 3. Browser Optimization
- **Use Chrome/Edge** for best HLS support
- **Disable browser extensions** that might interfere
- **Clear browser cache** if experiencing issues

## 📊 Monitoring on Windows

### Task Manager
- Monitor CPU and Memory usage
- Check Docker Desktop process
- Monitor network usage

### Docker Desktop Dashboard
- View container status
- Monitor resource usage
- View logs and metrics

### PowerShell Monitoring
```powershell
# Monitor resource usage
docker stats

# Monitor specific container
docker stats <container-name>

# View system resources
Get-Process | Sort-Object CPU -Descending | Select-Object -First 10
```

## 🔒 Security Considerations

### Windows Security
1. **Keep Windows updated**
2. **Use Windows Defender** or trusted antivirus
3. **Configure firewall rules** properly
4. **Use strong passwords** for production

### Docker Security
1. **Don't run as Administrator** unless necessary
2. **Keep Docker Desktop updated**
3. **Use official images** only
4. **Scan images** for vulnerabilities

## 📱 Mobile Testing

To test on mobile devices on the same network:

1. **Find your computer's IP address**:
   ```powershell
   ipconfig
   ```

2. **Update docker-compose.yml** to bind to all interfaces:
   ```yaml
   ports:
     - "0.0.0.0:3000:3000"
   ```

3. **Access from mobile**: `http://YOUR_IP:3000`

## 🆘 Getting Help

### Windows-Specific Issues
1. **Check Windows Event Viewer** for system errors
2. **Update Windows** to latest version
3. **Check Docker Desktop logs** in Settings → Troubleshoot
4. **Restart Windows** if experiencing persistent issues

### General Support
1. Check the main README.md
2. Review Docker Desktop documentation
3. Check GitHub issues
4. Ensure all prerequisites are met

---

**Happy Streaming on Windows! 🪟🎃**
