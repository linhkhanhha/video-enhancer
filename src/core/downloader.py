"""YouTube video downloader module"""

from pathlib import Path
from typing import Optional, Dict, Any
import yt_dlp

from ..utils.config import config
from ..utils.logger import logger
from ..utils.file_manager import FileManager


class VideoDownloader:
    """YouTube video downloader using yt-dlp"""
    
    def __init__(self, output_dir: Optional[str] = None):
        self.output_dir = Path(output_dir) if output_dir else config.get_path("downloads")
        FileManager.ensure_directory(self.output_dir)
    
    def download_video(self, url: str, quality: str = None) -> Optional[Dict[str, Any]]:
        """
        Download a YouTube video to the configured directory.
        
        Args:
            url (str): YouTube video URL
            quality (str): Video quality preference (best, worst, or specific format)
        
        Returns:
            Dict containing video info and file path, or None if failed
        """
        quality = quality or config.get("video.quality", "best")
        
        # Configure yt-dlp options
        ydl_opts = {
            'format': quality,
            'outtmpl': str(self.output_dir / '%(title)s.%(ext)s'),
            'writesubtitles': True,
            'writeautomaticsub': True,
            'subtitleslangs': ['en'],
            'cookiesfrombrowser': ('chrome',),  # Use Chrome cookies to bypass bot detection
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Get video info first
                info = ydl.extract_info(url, download=False)
                video_title = FileManager.clean_filename(info.get('title', 'Unknown'))
                duration = info.get('duration', 0)
                
                logger.info(f"Video: {video_title}")
                logger.info(f"Duration: {duration // 60}:{duration % 60:02d}")
                logger.info(f"Downloading to: {self.output_dir}")
                
                # Download the video
                ydl.download([url])
                
                # Find the downloaded file - use a more robust search
                for file in self.output_dir.iterdir():
                    if file.suffix in ['.mp4', '.mkv', '.webm'] and file.is_file():
                        # Check if this file was just created (within last 2 minutes)
                        import time
                        if time.time() - file.stat().st_mtime < 120:
                            logger.info(f"Successfully downloaded: {file}")
                            
                            return {
                                'video_path': str(file),
                                'title': video_title,
                                'duration': duration,
                                'url': url,
                                'info': info
                            }
                
                logger.error("Downloaded file not found")
                return None
                        
        except Exception as e:
            logger.error(f"Error downloading video: {e}")
            return None
    
    def get_video_info(self, url: str) -> Optional[Dict[str, Any]]:
        """Get video information without downloading"""
        try:
            ydl_opts = {'cookiesfrombrowser': ('chrome',)}
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                return {
                    'title': info.get('title', 'Unknown'),
                    'duration': info.get('duration', 0),
                    'description': info.get('description', ''),
                    'uploader': info.get('uploader', 'Unknown'),
                    'upload_date': info.get('upload_date'),
                    'view_count': info.get('view_count', 0)
                }
        except Exception as e:
            logger.error(f"Error getting video info: {e}")
            return None