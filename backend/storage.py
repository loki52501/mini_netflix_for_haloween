from minio import Minio
from minio.error import S3Error
import os
from config import settings
from typing import Optional
import logging
from datetime import timedelta

logger = logging.getLogger(__name__)


class StorageManager:
    def __init__(self):
        self.client = Minio(
            settings.minio_endpoint,
            access_key=settings.minio_access_key,
            secret_key=settings.minio_secret_key,
            secure=False  # Set to True for HTTPS
        )
        self.bucket_name = settings.minio_bucket
        self._ensure_bucket_exists()

    def _ensure_bucket_exists(self):
        """Ensure the bucket exists, create if it doesn't"""
        try:
            if not self.client.bucket_exists(self.bucket_name):
                self.client.make_bucket(self.bucket_name)
                logger.info(f"Created bucket: {self.bucket_name}")
        except S3Error as e:
            logger.error(f"Error creating bucket: {e}")
            raise

    def upload_file(self, file_path: str, object_name: str, content_type: str = "video/mp4") -> bool:
        """Upload a file to MinIO"""
        try:
            self.client.fput_object(
                self.bucket_name,
                object_name,
                file_path,
                content_type=content_type
            )
            logger.info(f"Uploaded {file_path} as {object_name}")
            return True
        except S3Error as e:
            logger.error(f"Error uploading file: {e}")
            return False

    def download_file(self, object_name: str, file_path: str) -> bool:
        """Download a file from MinIO"""
        try:
            self.client.fget_object(self.bucket_name, object_name, file_path)
            logger.info(f"Downloaded {object_name} to {file_path}")
            return True
        except S3Error as e:
            logger.error(f"Error downloading file: {e}")
            return False

    def get_presigned_url(self, object_name: str, expires_in_seconds: int = 3600) -> Optional[str]:
        """Get a presigned URL for accessing a file"""
        try:
            # Convert seconds to timedelta for MinIO client
            expires = timedelta(seconds=expires_in_seconds)
            url = self.client.presigned_get_object(
                self.bucket_name,
                object_name,
                expires
            )
            # Replace internal Docker hostname with localhost for external access
            if url and 'minio:9000' in url:
                url = url.replace('minio:9000', 'localhost:9000')
            return url
        except S3Error as e:
            logger.error(f"Error generating presigned URL: {e}")
            return None

    def delete_file(self, object_name: str) -> bool:
        """Delete a file from MinIO"""
        try:
            self.client.remove_object(self.bucket_name, object_name)
            logger.info(f"Deleted {object_name}")
            return True
        except S3Error as e:
            logger.error(f"Error deleting file: {e}")
            return False

    def file_exists(self, object_name: str) -> bool:
        """Check if a file exists in MinIO"""
        try:
            self.client.stat_object(self.bucket_name, object_name)
            return True
        except S3Error:
            return False

    def get_file_url(self, object_name: str) -> str:
        """Get the public URL for a file"""
        return f"http://{settings.minio_endpoint}/{self.bucket_name}/{object_name}"


# Global storage manager instance
storage_manager = StorageManager()
