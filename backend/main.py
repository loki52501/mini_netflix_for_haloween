from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse, Response
from fastapi.middleware import Middleware
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import uuid
import aiofiles
import subprocess
from datetime import datetime

from database import get_db, engine
from models import Video, VideoVariant, TranscodingJob
from schemas import (
    VideoCreate, VideoResponse, VideoListResponse, UploadResponse,
    StreamResponse, TranscodingJobResponse
)
from storage import storage_manager
from redis_client import redis_client
from cache_manager import cache_manager
from streaming_server import streaming_server
from gpu_status import get_comprehensive_gpu_status
from config import settings

# Create database tables
from models import Base
Base.metadata.create_all(bind=engine)

# Custom middleware for large file uploads
class LargeFileUploadMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            # Increase the maximum request body size for large file uploads
            scope["max_content_length"] = 5 * 1024 * 1024 * 1024  # 5GB
        await self.app(scope, receive, send)

app = FastAPI(
    title="Netflix Demo Video Streaming API",
    description="A Halloween-themed video streaming platform",
    version="1.0.0"
)

# Add middleware for large file uploads
app.add_middleware(LargeFileUploadMiddleware)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://frontend:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"message": "🎃 Welcome to the Halloween Video Streaming API! 👻"}


@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now()}


@app.get("/api/system/gpu-status")
async def get_gpu_status():
    """Get comprehensive GPU status and capabilities"""
    return get_comprehensive_gpu_status()


@app.post("/api/videos/upload", response_model=UploadResponse)
async def upload_video(
    file: UploadFile = File(...),
    title: str = Form(...),
    description: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """Upload a new video file"""
    
    # Validate file type
    if file.content_type not in settings.allowed_video_types:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed types: {settings.allowed_video_types}"
        )
    
    # Validate file size
    if file.size and file.size > settings.max_file_size:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size: {settings.max_file_size / (1024*1024):.1f}MB"
        )
    
    # Generate unique filename
    file_extension = os.path.splitext(file.filename)[1]
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    local_path = f"/app/videos/{unique_filename}"
    
    try:
        # Save file locally first
        async with aiofiles.open(local_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        # Upload to MinIO
        object_name = f"originals/{unique_filename}"
        if not storage_manager.upload_file(local_path, object_name, file.content_type):
            raise HTTPException(status_code=500, detail="Failed to upload file to storage")
        
        # Create video record in database
        video = Video(
            title=title,
            description=description,
            filename=unique_filename,
            original_filename=file.filename,
            file_size=len(content),
            status="uploaded"
        )
        
        db.add(video)
        db.commit()
        db.refresh(video)
        
        # Queue transcoding job
        job_data = {
            "video_id": video.id,
            "filename": unique_filename,
            "local_path": local_path,
            "object_name": object_name
        }
        redis_client.lpush("transcoding_queue", job_data)
        
        # Clean up local file
        os.remove(local_path)
        
        return UploadResponse(
            message="Video uploaded successfully",
            video_id=video.id,
            filename=unique_filename
        )
        
    except Exception as e:
        # Clean up on error
        if os.path.exists(local_path):
            os.remove(local_path)
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@app.get("/api/videos", response_model=VideoListResponse)
async def list_videos(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """List all videos with pagination"""
    
    offset = (page - 1) * per_page
    
    # Get videos with variants
    videos = db.query(Video).offset(offset).limit(per_page).all()
    total = db.query(Video).count()
    
    return VideoListResponse(
        videos=videos,
        total=total,
        page=page,
        per_page=per_page
    )


@app.get("/api/videos/{video_id}", response_model=VideoResponse)
async def get_video(video_id: int, db: Session = Depends(get_db)):
    """Get a specific video by ID"""
    
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    return video


@app.get("/api/videos/{video_id}/stream", response_model=StreamResponse)
async def get_stream_info(video_id: int, db: Session = Depends(get_db)):
    """Get streaming information for a video"""
    
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    if video.status != "processed":
        raise HTTPException(status_code=400, detail="Video is not ready for streaming")
    
    # Get video variants
    variants = db.query(VideoVariant).filter(
        VideoVariant.video_id == video_id,
        VideoVariant.status == "completed"
    ).all()
    
    if not variants:
        raise HTTPException(status_code=400, detail="No video variants available")
    
    # Generate HLS playlist URL
    hls_playlist_url = f"/api/videos/{video_id}/hls/playlist.m3u8"
    
    return StreamResponse(
        video_id=video.id,
        title=video.title,
        description=video.description,
        duration=video.duration,
        variants=variants,
        hls_playlist_url=hls_playlist_url
    )


@app.get("/api/videos/{video_id}/hls/{filename}")
async def serve_hls_file(video_id: int, filename: str, request: Request):
    """Serve HLS files with range request support and caching"""
    
    # Check cache first for manifests
    if filename.endswith('.m3u8'):
        cached_manifest = cache_manager.get_hls_manifest(video_id, filename.replace('.m3u8', ''))
        if cached_manifest:
            return Response(
                content=cached_manifest,
                media_type="application/vnd.apple.mpegurl",
                headers={
                    'Cache-Control': 'public, max-age=3600',
                    'X-Cache': 'HIT'
                }
            )
    
    # Construct the object name in MinIO
    object_name = f"hls/{video_id}/{filename}"
    
    # Check if file exists in MinIO
    if not storage_manager.file_exists(object_name):
        raise HTTPException(status_code=404, detail="HLS file not found")
    
    # Download file from MinIO and serve directly
    import tempfile
    import os
    
    with tempfile.NamedTemporaryFile(delete=False) as temp_file:
        if storage_manager.download_file(object_name, temp_file.name):
            # Read file content based on file type
            if filename.endswith('.m3u8'):
                # Read as text for HLS playlists
                with open(temp_file.name, 'r', encoding='utf-8') as f:
                    content = f.read()
                media_type = "application/vnd.apple.mpegurl"
            else:
                # Read as binary for video segments
                with open(temp_file.name, 'rb') as f:
                    content = f.read()
                if filename.endswith('.ts'):
                    media_type = "video/mp2t"
                else:
                    media_type = "application/octet-stream"
            
            # Clean up temp file
            os.unlink(temp_file.name)
            
            # Return file content directly
            # Ensure content is bytes for Response
            if isinstance(content, str):
                content = content.encode('utf-8')
            
            return Response(
                content=content,
                media_type=media_type,
                headers={
                    'Cache-Control': 'public, max-age=3600',
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Methods': 'GET, HEAD, OPTIONS',
                    'Access-Control-Allow-Headers': 'Range, Content-Range'
                }
            )
        else:
            raise HTTPException(status_code=404, detail="Failed to retrieve HLS file")


@app.get("/api/videos/{video_id}/transcoding-status", response_model=List[TranscodingJobResponse])
async def get_transcoding_status(video_id: int, db: Session = Depends(get_db)):
    """Get transcoding status for a video"""
    
    jobs = db.query(TranscodingJob).filter(TranscodingJob.video_id == video_id).all()
    return jobs


@app.delete("/api/videos/{video_id}")
async def delete_video(video_id: int, db: Session = Depends(get_db)):
    """Delete a video and all its variants"""
    
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    try:
        # Delete from MinIO
        storage_manager.delete_file(f"originals/{video.filename}")
        
        # Delete HLS files
        for variant in video.variants:
            storage_manager.delete_file(variant.file_path)
        
        # Delete from database (cascade will handle variants and jobs)
        db.delete(video)
        db.commit()
        
        return {"message": "Video deleted successfully"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete video: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
