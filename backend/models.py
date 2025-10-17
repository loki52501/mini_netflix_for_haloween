from sqlalchemy import Column, Integer, String, Text, BigInteger, Numeric, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class Video(Base):
    __tablename__ = "videos"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_size = Column(BigInteger, nullable=False)
    duration = Column(Numeric(10, 2))
    status = Column(String(50), default="uploaded")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    user_id = Column(Integer, default=1)

    # Relationships
    variants = relationship("VideoVariant", back_populates="video", cascade="all, delete-orphan")
    transcoding_jobs = relationship("TranscodingJob", back_populates="video", cascade="all, delete-orphan")


class VideoVariant(Base):
    __tablename__ = "video_variants"

    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey("videos.id"), nullable=False)
    quality = Column(String(20), nullable=False)  # '1080p', '720p', '480p', '360p'
    bitrate = Column(Integer, nullable=False)
    resolution = Column(String(20), nullable=False)
    file_path = Column(String(500), nullable=False)
    status = Column(String(50), default="pending")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    video = relationship("Video", back_populates="variants")


class TranscodingJob(Base):
    __tablename__ = "transcoding_jobs"

    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey("videos.id"), nullable=False)
    job_id = Column(String(255), unique=True, nullable=False)
    status = Column(String(50), default="pending")
    progress = Column(Integer, default=0)
    error_message = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    video = relationship("Video", back_populates="transcoding_jobs")
