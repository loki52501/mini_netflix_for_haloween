from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from decimal import Decimal


class VideoBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None


class VideoCreate(VideoBase):
    pass


class VideoVariantBase(BaseModel):
    quality: str
    bitrate: int
    resolution: str
    file_path: str
    status: str = "pending"


class VideoVariantResponse(VideoVariantBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class VideoResponse(VideoBase):
    id: int
    filename: str
    original_filename: str
    file_size: int
    duration: Optional[Decimal]
    status: str
    created_at: datetime
    updated_at: Optional[datetime]
    user_id: int
    variants: List[VideoVariantResponse] = []

    class Config:
        from_attributes = True


class VideoListResponse(BaseModel):
    videos: List[VideoResponse]
    total: int
    page: int
    per_page: int


class TranscodingJobResponse(BaseModel):
    id: int
    video_id: int
    job_id: str
    status: str
    progress: int
    error_message: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


class UploadResponse(BaseModel):
    message: str
    video_id: int
    filename: str


class StreamResponse(BaseModel):
    video_id: int
    title: str
    description: Optional[str]
    duration: Optional[Decimal]
    variants: List[VideoVariantResponse]
    hls_playlist_url: str

