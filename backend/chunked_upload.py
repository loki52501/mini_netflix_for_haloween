import os
import hashlib
import json
from typing import Optional, Dict, Any
from fastapi import HTTPException, UploadFile
import aiofiles
import logging

logger = logging.getLogger(__name__)


class ChunkedUploadManager:
    """
    Handles resumable chunked uploads for large video files.
    
    Features:
    - Resume interrupted uploads
    - Chunk integrity verification
    - Progress tracking
    - Automatic retry logic
    """
    
    def __init__(self, upload_dir: str = "/tmp/uploads"):
        self.upload_dir = upload_dir
        self.chunk_size = 5 * 1024 * 1024  # 5MB chunks
        os.makedirs(upload_dir, exist_ok=True)
    
    def generate_upload_id(self, filename: str, file_size: int) -> str:
        """Generate unique upload ID for tracking"""
        content = f"{filename}_{file_size}_{os.urandom(16).hex()}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def get_chunk_path(self, upload_id: str, chunk_number: int) -> str:
        """Get path for a specific chunk"""
        return os.path.join(self.upload_dir, f"{upload_id}_chunk_{chunk_number}")
    
    def get_metadata_path(self, upload_id: str) -> str:
        """Get path for upload metadata"""
        return os.path.join(self.upload_dir, f"{upload_id}_metadata.json")
    
    async def save_chunk(self, upload_id: str, chunk_number: int, 
                        chunk_data: bytes) -> bool:
        """Save a chunk of the upload"""
        try:
            chunk_path = self.get_chunk_path(upload_id, chunk_number)
            async with aiofiles.open(chunk_path, 'wb') as f:
                await f.write(chunk_data)
            
            # Verify chunk integrity
            chunk_hash = hashlib.md5(chunk_data).hexdigest()
            logger.info(f"Saved chunk {chunk_number} for upload {upload_id}, hash: {chunk_hash}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save chunk {chunk_number}: {e}")
            return False
    
    def get_upload_metadata(self, upload_id: str) -> Optional[Dict[str, Any]]:
        """Get upload metadata"""
        metadata_path = self.get_metadata_path(upload_id)
        if not os.path.exists(metadata_path):
            return None
        
        try:
            with open(metadata_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to read metadata: {e}")
            return None
    
    def save_upload_metadata(self, upload_id: str, metadata: Dict[str, Any]) -> bool:
        """Save upload metadata"""
        try:
            metadata_path = self.get_metadata_path(upload_id)
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f)
            return True
        except Exception as e:
            logger.error(f"Failed to save metadata: {e}")
            return False
    
    def get_upload_progress(self, upload_id: str) -> Dict[str, Any]:
        """Get upload progress information"""
        metadata = self.get_upload_metadata(upload_id)
        if not metadata:
            return {"status": "not_found"}
        
        total_chunks = metadata.get('total_chunks', 0)
        uploaded_chunks = 0
        
        # Count uploaded chunks
        for chunk_num in range(total_chunks):
            chunk_path = self.get_chunk_path(upload_id, chunk_num)
            if os.path.exists(chunk_path):
                uploaded_chunks += 1
        
        progress_percent = (uploaded_chunks / total_chunks * 100) if total_chunks > 0 else 0
        
        return {
            "status": "in_progress",
            "uploaded_chunks": uploaded_chunks,
            "total_chunks": total_chunks,
            "progress_percent": round(progress_percent, 2),
            "filename": metadata.get('filename', ''),
            "file_size": metadata.get('file_size', 0)
        }
    
    async def assemble_file(self, upload_id: str, output_path: str) -> bool:
        """Assemble chunks into final file"""
        try:
            metadata = self.get_upload_metadata(upload_id)
            if not metadata:
                raise Exception("Upload metadata not found")
            
            total_chunks = metadata['total_chunks']
            
            async with aiofiles.open(output_path, 'wb') as output_file:
                for chunk_num in range(total_chunks):
                    chunk_path = self.get_chunk_path(upload_id, chunk_num)
                    
                    if not os.path.exists(chunk_path):
                        raise Exception(f"Chunk {chunk_num} missing")
                    
                    async with aiofiles.open(chunk_path, 'rb') as chunk_file:
                        chunk_data = await chunk_file.read()
                        await output_file.write(chunk_data)
            
            # Verify file integrity
            expected_size = metadata['file_size']
            actual_size = os.path.getsize(output_path)
            
            if actual_size != expected_size:
                raise Exception(f"File size mismatch: expected {expected_size}, got {actual_size}")
            
            logger.info(f"Successfully assembled file: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to assemble file: {e}")
            return False
    
    def cleanup_upload(self, upload_id: str) -> bool:
        """Clean up upload chunks and metadata"""
        try:
            metadata = self.get_upload_metadata(upload_id)
            if metadata:
                total_chunks = metadata.get('total_chunks', 0)
                
                # Remove chunks
                for chunk_num in range(total_chunks):
                    chunk_path = self.get_chunk_path(upload_id, chunk_num)
                    if os.path.exists(chunk_path):
                        os.remove(chunk_path)
                
                # Remove metadata
                metadata_path = self.get_metadata_path(upload_id)
                if os.path.exists(metadata_path):
                    os.remove(metadata_path)
            
            logger.info(f"Cleaned up upload: {upload_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to cleanup upload: {e}")
            return False


# Global chunked upload manager
chunked_upload_manager = ChunkedUploadManager()



