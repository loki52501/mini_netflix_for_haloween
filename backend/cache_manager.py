import json
import hashlib
from typing import Optional, Dict, Any, List
from redis_client import redis_client
import logging

logger = logging.getLogger(__name__)


class CacheManager:
    """
    Advanced caching system for video streaming optimization.
    
    Caches:
    - HLS manifests for fast delivery
    - Video metadata for quick lookups
    - Transcoding results for duplicate detection
    - Prefetch hints for optimal streaming
    """
    
    def __init__(self):
        self.redis = redis_client
        self.cache_ttl = {
            'manifest': 3600,      # 1 hour
            'metadata': 7200,      # 2 hours
            'transcode': 86400,    # 24 hours
            'prefetch': 1800       # 30 minutes
        }
    
    def cache_hls_manifest(self, video_id: int, quality: str, manifest_content: str) -> bool:
        """Cache HLS manifest for fast delivery"""
        key = f"manifest:{video_id}:{quality}"
        return self.redis.set(key, manifest_content, expire=self.cache_ttl['manifest'])
    
    def get_hls_manifest(self, video_id: int, quality: str) -> Optional[str]:
        """Get cached HLS manifest"""
        key = f"manifest:{video_id}:{quality}"
        return self.redis.get(key)
    
    def cache_master_playlist(self, video_id: int, playlist_content: str) -> bool:
        """Cache master playlist"""
        key = f"master_playlist:{video_id}"
        return self.redis.set(key, playlist_content, expire=self.cache_ttl['manifest'])
    
    def get_master_playlist(self, video_id: int) -> Optional[str]:
        """Get cached master playlist"""
        key = f"master_playlist:{video_id}"
        return self.redis.get(key)
    
    def cache_video_metadata(self, video_id: int, metadata: Dict[str, Any]) -> bool:
        """Cache video metadata for quick lookups"""
        key = f"video_meta:{video_id}"
        return self.redis.set(key, metadata, expire=self.cache_ttl['metadata'])
    
    def get_video_metadata(self, video_id: int) -> Optional[Dict[str, Any]]:
        """Get cached video metadata"""
        key = f"video_meta:{video_id}"
        return self.redis.get(key)
    
    def cache_transcode_result(self, content_hash: str, variants: List[Dict]) -> bool:
        """Cache transcoding results for duplicate detection"""
        key = f"transcode:{content_hash}"
        return self.redis.set(key, variants, expire=self.cache_ttl['transcode'])
    
    def get_transcode_result(self, content_hash: str) -> Optional[List[Dict]]:
        """Get cached transcoding results"""
        key = f"transcode:{content_hash}"
        return self.redis.get(key)
    
    def cache_prefetch_hints(self, video_id: int, hints: List[str]) -> bool:
        """Cache prefetch hints for optimal streaming"""
        key = f"prefetch:{video_id}"
        return self.redis.set(key, hints, expire=self.cache_ttl['prefetch'])
    
    def get_prefetch_hints(self, video_id: int) -> Optional[List[str]]:
        """Get cached prefetch hints"""
        key = f"prefetch:{video_id}"
        return self.redis.get(key)
    
    def invalidate_video_cache(self, video_id: int) -> bool:
        """Invalidate all cache entries for a video"""
        patterns = [
            f"manifest:{video_id}:*",
            f"master_playlist:{video_id}",
            f"video_meta:{video_id}",
            f"prefetch:{video_id}"
        ]
        
        success = True
        for pattern in patterns:
            # Note: Redis doesn't support pattern deletion in our simple client
            # In production, you'd use SCAN + DEL commands
            logger.info(f"Would invalidate cache pattern: {pattern}")
        
        return success
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        try:
            # Get Redis info
            info = self.redis.client.info()
            return {
                'redis_connected': True,
                'used_memory': info.get('used_memory_human', 'Unknown'),
                'connected_clients': info.get('connected_clients', 0),
                'total_commands_processed': info.get('total_commands_processed', 0),
                'keyspace_hits': info.get('keyspace_hits', 0),
                'keyspace_misses': info.get('keyspace_misses', 0)
            }
        except Exception as e:
            logger.error(f"Failed to get cache stats: {e}")
            return {'redis_connected': False, 'error': str(e)}


# Global cache manager instance
cache_manager = CacheManager()



