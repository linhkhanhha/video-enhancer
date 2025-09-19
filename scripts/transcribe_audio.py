#!/usr/bin/env python3
"""
CLI script for transcribing audio files using Whisper
"""

import sys
import argparse
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.transcriber import Transcriber
from src.utils.logger import logger


def main():
    parser = argparse.ArgumentParser(description="Transcribe audio files using OpenAI Whisper")
    parser.add_argument("audio_path", help="Path to input audio file")
    parser.add_argument("-m", "--model", default="base", 
                       choices=["tiny", "base", "small", "medium", "large"],
                       help="Whisper model size (default: base)")
    parser.add_argument("-l", "--language", help="Language code (e.g., en, de, es) or 'auto' for detection")
    parser.add_argument("-o", "--output", help="Output file path for transcription results")
    parser.add_argument("--timestamps", action="store_true", help="Show detailed timestamps")
    parser.add_argument("--text-only", action="store_true", help="Output only the transcribed text")
    
    args = parser.parse_args()
    
    audio_file = Path(args.audio_path)
    if not audio_file.exists():
        logger.error(f"Audio file not found: {args.audio_path}")
        sys.exit(1)
    
    try:
        # Initialize transcriber
        transcriber = Transcriber(model_name=args.model)
        
        if args.timestamps:
            # Get detailed timestamps
            segments = transcriber.transcribe_with_timestamps(args.audio_path, args.language)
            if segments:
                if args.text_only:
                    print(' '.join(segment['text'] for segment in segments))
                else:
                    print("Transcription with timestamps:")
                    for segment in segments:
                        start_time = f"{int(segment['start']//60):02d}:{int(segment['start']%60):02d}"
                        end_time = f"{int(segment['end']//60):02d}:{int(segment['end']%60):02d}"
                        print(f"[{start_time} - {end_time}] {segment['text']}")
            else:
                logger.error("Transcription failed!")
                sys.exit(1)
        else:
            # Regular transcription
            result = transcriber.transcribe_audio(args.audio_path, args.language, args.output)
            
            if result:
                if args.text_only:
                    print(result['text'])
                else:
                    print(f"Transcription successful!")
                    print(f"Detected language: {result['language']}")
                    print(f"Model used: {result['model']}")
                    print(f"Transcription time: {result['transcription_time']:.1f} seconds")
                    print(f"Text length: {len(result['text'])} characters")
                    print(f"\nTranscribed text:")
                    print("-" * 50)
                    print(result['text'])
                    
                    if args.output:
                        print(f"\nFull results saved to: {args.output}")
            else:
                logger.error("Transcription failed!")
                sys.exit(1)
                
    except ImportError as e:
        logger.error("OpenAI Whisper not installed. Install with: pip install openai-whisper")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error during transcription: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()