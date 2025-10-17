from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql://netflix_user:secure_password_123@localhost:5432/netflix_demo"
    
    # Redis
    redis_url: str = "redis://localhost:6379"
    
    # MinIO
    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin123"
    minio_bucket: str = "videos"
    
    # Security
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Video settings
    max_file_size: int = 5 * 1024 * 1024 * 1024  # 5GB
    allowed_video_types: list = ["video/mp4", "video/avi", "video/mov", "video/mkv"]
    
    # Transcoding settings
    transcoding_qualities: list = [
        {"quality": "1080p", "bitrate": 5000, "resolution": "1920x1080"},
        {"quality": "720p", "bitrate": 2500, "resolution": "1280x720"},
        {"quality": "480p", "bitrate": 1000, "resolution": "854x480"},
        {"quality": "360p", "bitrate": 500, "resolution": "640x360"}
    ]
    
    class Config:
        env_file = ".env"


settings = Settings()
