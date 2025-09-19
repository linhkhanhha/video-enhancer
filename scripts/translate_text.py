#!/usr/bin/env python3
"""
CLI script for translating text using various translation services
"""

import sys
import argparse
import json
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.translator import Translator
from src.utils.logger import logger


def main():
    parser = argparse.ArgumentParser(description="Translate text using various translation services")
    parser.add_argument("input", help="Text to translate or path to file containing text/transcription")
    parser.add_argument("-t", "--target", default="en", help="Target language code (default: en)")
    parser.add_argument("-s", "--source", default="auto", help="Source language code or 'auto' (default: auto)")
    parser.add_argument("--service", default="google", choices=["google"], help="Translation service (default: google)")
    parser.add_argument("-o", "--output", help="Output file path for translation results")
    parser.add_argument("--segments", action="store_true", help="Translate timestamped segments from transcription file")
    parser.add_argument("--text-only", action="store_true", help="Output only the translated text")
    
    args = parser.parse_args()
    
    try:
        # Initialize translator
        translator = Translator(service=args.service)
        
        # Determine if input is a file or direct text
        input_path = Path(args.input)
        if input_path.exists():
            # Read from file
            with open(input_path, 'r', encoding='utf-8') as f:
                if args.segments:
                    # Load transcription JSON with segments
                    try:
                        transcription_data = json.load(f)
                        if 'segments' in transcription_data:
                            segments = transcription_data['segments']
                        else:
                            logger.error("No 'segments' found in transcription file")
                            sys.exit(1)
                    except json.JSONDecodeError:
                        logger.error("Invalid JSON file")
                        sys.exit(1)
                else:
                    # Read as plain text
                    text = f.read().strip()
        else:
            # Direct text input
            if args.segments:
                logger.error("--segments flag requires a file input")
                sys.exit(1)
            text = args.input
        
        if args.segments:
            # Translate segments with timestamps
            translated_segments = translator.translate_segments(segments, args.target)
            
            if translated_segments:
                if args.text_only:
                    # Output just the translated text
                    for segment in translated_segments:
                        print(segment['text'])
                else:
                    print(f"Translation successful!")
                    print(f"Translated {len(translated_segments)} segments")
                    print(f"Target language: {args.target}")
                    print("\nTranslated segments with timestamps:")
                    print("-" * 60)
                    
                    for segment in translated_segments:
                        start_time = f"{int(segment['start']//60):02d}:{int(segment['start']%60):02d}"
                        end_time = f"{int(segment['end']//60):02d}:{int(segment['end']%60):02d}"
                        print(f"[{start_time} - {end_time}] {segment['text']}")
                
                # Save to file if output specified
                if args.output:
                    translation_data = {
                        'segments': translated_segments,
                        'target_language': args.target,
                        'service': args.service,
                        'total_segments': len(translated_segments)
                    }
                    translator.save_translation(translation_data, args.output)
                    print(f"\nTranslated segments saved to: {args.output}")
            else:
                logger.error("Translation failed!")
                sys.exit(1)
        else:
            # Translate plain text
            result = translator.translate_text(text, args.target, args.source)
            
            if result:
                if args.text_only:
                    print(result['translated_text'])
                else:
                    print(f"Translation successful!")
                    print(f"Detected source language: {result['source_language']}")
                    print(f"Target language: {result['target_language']}")
                    print(f"Service: {result['service']}")
                    print(f"Translation time: {result['translation_time']:.1f} seconds")
                    print(f"Character count: {result['character_count']} → {result['translated_character_count']}")
                    print(f"\nTranslated text:")
                    print("-" * 50)
                    print(result['translated_text'])
                
                # Save to file if output specified
                if args.output:
                    translator.save_translation(result, args.output)
                    print(f"\nTranslation saved to: {args.output}")
            else:
                logger.error("Translation failed!")
                sys.exit(1)
                
    except ImportError as e:
        logger.error("deep-translator not installed. Install with: pip install deep-translator")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error during translation: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()