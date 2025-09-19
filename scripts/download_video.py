#!/usr/bin/env python3
"""
CLI script for downloading YouTube videos using the modular downloader
"""

import sys
import argparse
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.downloader import VideoDownloader
from src.utils.logger import logger


def main():
    parser = argparse.ArgumentParser(description="Download YouTube videos for yoga video processing")
    parser.add_argument("url", help="YouTube video URL")
    parser.add_argument("-o", "--output", help="Output directory (default: data/downloads)")
    parser.add_argument("-q", "--quality", help="Video quality (default: best)")
    parser.add_argument("--info-only", action="store_true", help="Get video info without downloading")
    
    args = parser.parse_args()
    
    if not args.url:
        logger.error("Please provide a YouTube URL")
        sys.exit(1)
    
    downloader = VideoDownloader(args.output)
    
    if args.info_only:
        info = downloader.get_video_info(args.url)
        if info:
            print(f"Title: {info['title']}")
            print(f"Duration: {info['duration'] // 60}:{info['duration'] % 60:02d}")
            print(f"Uploader: {info['uploader']}")
            print(f"Views: {info['view_count']:,}")
        else:
            logger.error("Failed to get video info")
            sys.exit(1)
    else:
        result = downloader.download_video(args.url, args.quality)
        
        if result:
            print(f"\nDownload completed successfully!")
            print(f"File: {result['video_path']}")
            print(f"Title: {result['title']}")
        else:
            logger.error("Download failed!")
            sys.exit(1)


if __name__ == "__main__":
    main()