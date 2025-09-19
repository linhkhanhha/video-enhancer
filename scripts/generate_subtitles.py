#!/usr/bin/env python3
"""
CLI script for generating SRT subtitles from transcription segments
"""

import sys
import argparse
import json
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.subtitle_generator import SubtitleGenerator
from src.utils.logger import logger


def main():
    parser = argparse.ArgumentParser(description="Generate SRT subtitles from transcription segments")
    parser.add_argument("input", help="Path to transcription JSON file with segments")
    parser.add_argument("-o", "--output", help="Output SRT file path")
    parser.add_argument("-v", "--video", help="Video file path (for embedding or external subtitles)")
    parser.add_argument("--embed", action="store_true", help="Embed subtitles into video file")
    parser.add_argument("--external", action="store_true", help="Create external subtitle file")
    parser.add_argument("--validate", action="store_true", help="Validate generated SRT file")
    parser.add_argument("--stats", action="store_true", help="Show subtitle statistics")
    
    args = parser.parse_args()
    
    input_file = Path(args.input)
    if not input_file.exists():
        logger.error(f"Input file not found: {args.input}")
        sys.exit(1)
    
    try:
        # Load transcription segments
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Extract segments from different possible formats
        segments = None
        if 'segments' in data:
            segments = data['segments']
        elif isinstance(data, list):
            segments = data
        else:
            logger.error("No segments found in input file")
            sys.exit(1)
        
        if not segments:
            logger.error("No segments found in transcription data")
            sys.exit(1)
        
        # Initialize subtitle generator
        generator = SubtitleGenerator()
        
        # Generate SRT file
        srt_path = generator.generate_srt(segments, args.output)
        
        if not srt_path:
            logger.error("Failed to generate SRT file")
            sys.exit(1)
        
        print(f"SRT file generated: {srt_path}")
        
        # Validate SRT file if requested
        if args.validate:
            if generator.validate_srt(srt_path):
                print("✓ SRT file validation passed")
            else:
                print("✗ SRT file validation failed")
                sys.exit(1)
        
        # Show statistics if requested
        if args.stats:
            stats = generator.get_subtitle_stats(srt_path)
            if stats:
                print(f"\nSubtitle Statistics:")
                print(f"  Subtitle count: {stats['subtitle_count']}")
                print(f"  Total duration: {stats['total_duration']:.1f} seconds")
                print(f"  Total characters: {stats['total_characters']}")
                print(f"  Average chars per subtitle: {stats['average_chars_per_subtitle']:.1f}")
                print(f"  File size: {stats['file_size']} bytes")
        
        # Handle video operations
        if args.video:
            video_file = Path(args.video)
            if not video_file.exists():
                logger.error(f"Video file not found: {args.video}")
                sys.exit(1)
            
            if args.embed:
                # Embed subtitles into video
                output_video = generator.embed_subtitles(args.video, srt_path)
                if output_video:
                    print(f"Video with embedded subtitles: {output_video}")
                else:
                    logger.error("Failed to embed subtitles")
                    sys.exit(1)
            
            if args.external:
                # Create external subtitle file
                external_srt = generator.create_external_subtitles(args.video, srt_path)
                if external_srt:
                    print(f"External subtitle file: {external_srt}")
                else:
                    logger.error("Failed to create external subtitle file")
                    sys.exit(1)
        
        print(f"\nSubtitle generation completed successfully!")
        
    except json.JSONDecodeError:
        logger.error("Invalid JSON file")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error generating subtitles: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()