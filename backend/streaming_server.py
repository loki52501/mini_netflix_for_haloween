import os
import mimetypes
from fastapi import HTTPException, Request, Response
from fastapi.responses import StreamingResponse, FileResponse
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class StreamingServer:
    """
    Advanced streaming server with range request support and caching.
    
    Features:
    - HTTP range requests for seeking
    - Efficient file serving
    - MIME type detection
    - Caching headers
    - Prefetch optimization
    """
    
    def __init__(self):
        self.cache_headers = {
            'Cache-Control': 'public, max-age=3600',
            'ETag': '',
            'Accept-Ranges': 'bytes'
        }
    
    def serve_hls_file(self, file_path: str, request: Request) -> Response:
        """
        Serve HLS file with range request support for seeking.
        
        This enables smooth seeking in video players by allowing
        partial content requests.
        """
        
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="HLS file not found")
        
        # Get file info
        file_size = os.path.getsize(file_path)
        file_name = os.path.basename(file_path)
        
        # Determine MIME type
        mime_type, _ = mimetypes.guess_type(file_path)
        if not mime_type:
            if file_path.endswith('.m3u8'):
                mime_type = 'application/vnd.apple.mpegurl'
            elif file_path.endswith('.ts'):
                mime_type = 'video/mp2t'
            else:
                mime_type = 'application/octet-stream'
        
        # Check for range request
        range_header = request.headers.get('range')
        
        if range_header:
            return self._handle_range_request(file_path, range_header, file_size, mime_type)
        else:
            # Serve entire file
            return FileResponse(
                file_path,
                media_type=mime_type,
                headers=self.cache_headers
            )
    
    def _handle_range_request(self, file_path: str, range_header: str, 
                            file_size: int, mime_type: str) -> Response:
        """Handle HTTP range requests for video seeking"""
        
        try:
            # Parse range header (e.g., "bytes=0-1023")
            range_match = range_header.replace('bytes=', '').split('-')
            start = int(range_match[0]) if range_match[0] else 0
            end = int(range_match[1]) if range_match[1] else file_size - 1
            
            # Validate range
            if start >= file_size or end >= file_size or start > end:
                return Response(
                    status_code=416,
                    headers={'Content-Range': f'bytes */{file_size}'}
                )
            
            # Calculate content length
            content_length = end - start + 1
            
            # Read file chunk
            def file_generator():
                with open(file_path, 'rb') as f:
                    f.seek(start)
                    remaining = content_length
                    while remaining > 0:
                        chunk_size = min(8192, remaining)  # 8KB chunks
                        chunk = f.read(chunk_size)
                        if not chunk:
                            break
                        remaining -= len(chunk)
                        yield chunk
            
            # Set response headers
            headers = {
                'Content-Range': f'bytes {start}-{end}/{file_size}',
                'Content-Length': str(content_length),
                'Accept-Ranges': 'bytes',
                'Cache-Control': 'public, max-age=3600'
            }
            
            return StreamingResponse(
                file_generator(),
                status_code=206,  # Partial Content
                headers=headers,
                media_type=mime_type
            )
            
        except (ValueError, IndexError):
            # Invalid range header
            return Response(
                status_code=416,
                headers={'Content-Range': f'bytes */{file_size}'}
            )
    
    def generate_optimized_hls_playlist(self, video_id: int, variants: list) -> str:
        """
        Generate optimized HLS master playlist with advanced features.
        
        Features:
        - Adaptive bitrate selection
        - Prefetch hints
        - CDN-friendly URLs
        - Quality-based ordering
        """
        
        playlist_content = [
            "#EXTM3U",
            "#EXT-X-VERSION:6",  # Latest HLS version
            "#EXT-X-INDEPENDENT-SEGMENTS",
            ""
        ]
        
        # Sort variants by bitrate (lowest first for better adaptation)
        sorted_variants = sorted(variants, key=lambda x: x['bitrate'])
        
        for variant in sorted_variants:
            if variant['status'] == 'completed':
                # Add stream info with advanced parameters
                stream_info = [
                    f"#EXT-X-STREAM-INF:BANDWIDTH={variant['bitrate'] * 1000}",
                    f"RESOLUTION={variant['resolution']}",
                    f"CODECS=\"avc1.640028,mp4a.40.2\"",  # H.264 + AAC
                    f"FRAME-RATE=30"
                ]
                
                playlist_content.append(",".join(stream_info))
                playlist_content.append(f"hls/{video_id}/{variant['quality']}.m3u8")
                playlist_content.append("")
        
        return "\n".join(playlist_content)
    
    def add_prefetch_hints(self, playlist_content: str, video_id: int) -> str:
        """Add prefetch hints to HLS playlist for better streaming"""
        
        # This would analyze viewing patterns and add prefetch hints
        # For now, we'll add basic hints for the next segment
        
        lines = playlist_content.split('\n')
        enhanced_lines = []
        
        for line in lines:
            enhanced_lines.append(line)
            
            # Add prefetch hint after each segment
            if line.endswith('.ts'):
                segment_num = line.split('_')[-1].replace('.ts', '')
                next_segment = f"hls/{video_id}/1080p_{int(segment_num) + 1:03d}.ts"
                enhanced_lines.append(f"#EXT-X-PREFETCH:{next_segment}")
        
        return '\n'.join(enhanced_lines)


# Global streaming server instance
streaming_server = StreamingServer()



