#!/usr/bin/env python3
"""
CLI script for extracting audio from video files
"""

import sys
import argparse
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.audio_processor import AudioProcessor
from src.utils.logger import logger


def main():
    parser = argparse.ArgumentParser(description="Extract audio from video files")
    parser.add_argument("video_path", help="Path to input video file")
    parser.add_argument("-o", "--output", help="Output audio file path")
    parser.add_argument("-f", "--format", default="wav", choices=["wav", "mp3"], 
                       help="Audio format (default: wav)")
    parser.add_argument("-r", "--sample-rate", type=int, default=16000,
                       help="Sample rate in Hz (default: 16000)")
    parser.add_argument("--info", action="store_true", help="Show audio info after extraction")
    
    args = parser.parse_args()
    
    video_file = Path(args.video_path)
    if not video_file.exists():
        logger.error(f"Video file not found: {args.video_path}")
        sys.exit(1)
    
    processor = AudioProcessor()
    
    # Extract audio
    audio_path = processor.extract_audio(
        video_path=args.video_path,
        output_path=args.output,
        format=args.format,
        sample_rate=args.sample_rate
    )
    
    if audio_path:
        print(f"Audio extracted successfully: {audio_path}")
        
        # Show audio info if requested
        if args.info:
            audio_info = processor.get_audio_info(audio_path)
            if audio_info:
                print(f"\nAudio Information:")
                print(f"  Duration: {audio_info['duration']:.1f} seconds")
                print(f"  Sample Rate: {audio_info['sample_rate']} Hz")
                print(f"  Channels: {audio_info['channels']}")
                print(f"  Codec: {audio_info['codec']}")
                print(f"  File Size: {audio_info['size'] / (1024*1024):.1f} MB")
    else:
        logger.error("Audio extraction failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()