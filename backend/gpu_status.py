import subprocess
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

def get_gpu_status_from_worker() -> Dict[str, Any]:
    """Get GPU status by checking if we can access GPU directly"""
    try:
        # Try to run nvidia-smi directly (if GPU is available in this container)
        result = subprocess.run([
            'nvidia-smi', '--query-gpu=name,memory.total,memory.used,utilization.gpu,temperature.gpu', 
            '--format=csv,noheader,nounits'
        ], capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            gpu_info = result.stdout.strip().split(', ')
            return {
                "gpu_available": True,
                "gpu_name": gpu_info[0],
                "memory_total_mb": int(gpu_info[1]),
                "memory_used_mb": int(gpu_info[2]),
                "utilization_percent": int(gpu_info[3]),
                "temperature_c": int(gpu_info[4]),
                "memory_free_mb": int(gpu_info[1]) - int(gpu_info[2]),
                "source": "backend_container"
            }
        else:
            return {
                "gpu_available": False, 
                "error": "GPU not available in backend container",
                "stderr": result.stderr
            }
            
    except subprocess.TimeoutExpired:
        return {
            "gpu_available": False,
            "error": "GPU check timeout"
        }
    except FileNotFoundError:
        return {
            "gpu_available": False,
            "error": "nvidia-smi not available in backend container"
        }
    except Exception as e:
        logger.error(f"GPU status check failed: {e}")
        return {
            "gpu_available": False,
            "error": str(e)
        }

def get_comprehensive_gpu_status() -> Dict[str, Any]:
    """Get GPU status from host system"""
    try:
        # Check if nvidia-smi is available on host
        result = subprocess.run([
            'nvidia-smi', '--query-gpu=name,memory.total,memory.used,utilization.gpu,temperature.gpu', 
            '--format=csv,noheader,nounits'
        ], capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            gpu_info = result.stdout.strip().split(', ')
            return {
                "gpu_available": True,
                "gpu_name": gpu_info[0],
                "memory_total_mb": int(gpu_info[1]),
                "memory_used_mb": int(gpu_info[2]),
                "utilization_percent": int(gpu_info[3]),
                "temperature_c": int(gpu_info[4]),
                "memory_free_mb": int(gpu_info[1]) - int(gpu_info[2]),
                "source": "host_system"
            }
        else:
            return {
                "gpu_available": False,
                "error": "NVIDIA GPU not detected on host"
            }
            
    except FileNotFoundError:
        return {
            "gpu_available": False,
            "error": "nvidia-smi not available on host system"
        }
    except Exception as e:
        return {
            "gpu_available": False,
            "error": str(e)
        }



