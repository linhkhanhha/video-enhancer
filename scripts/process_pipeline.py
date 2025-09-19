#!/usr/bin/env python3
"""
Complete processing pipeline: Download → Extract Audio → Transcribe → Translate → Generate Subtitles
"""

import sys
import argparse
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.downloader import VideoDownloader
from src.core.audio_processor import AudioProcessor
from src.core.transcriber import Transcriber
from src.core.translator import Translator
from src.core.subtitle_generator import SubtitleGenerator
from src.utils.logger import logger


def main():
    parser = argparse.ArgumentParser(description="Complete video processing pipeline")
    parser.add_argument("url", help="YouTube video URL")
    parser.add_argument("-t", "--target-lang", default="en", help="Target language for translation (default: en)")
    parser.add_argument("--transcribe-only", action="store_true", help="Only transcribe, don't translate")
    parser.add_argument("--embed-subtitles", action="store_true", help="Embed subtitles into video")
    parser.add_argument("--external-subtitles", action="store_true", help="Create external subtitle file")
    parser.add_argument("--model", default="base", choices=["tiny", "base", "small", "medium", "large"],
                       help="Whisper model size (default: base)")
    
    args = parser.parse_args()
    
    try:
        logger.info("Starting complete video processing pipeline")
        logger.info(f"URL: {args.url}")
        logger.info(f"Target language: {args.target_lang}")
        
        # Step 1: Download video
        logger.info("=" * 50)
        logger.info("Step 1: Downloading video")
        downloader = VideoDownloader()
        video_result = downloader.download_video(args.url)
        
        if not video_result:
            logger.error("Video download failed")
            sys.exit(1)
        
        video_path = video_result['video_path']
        logger.info(f"✓ Video downloaded: {Path(video_path).name}")
        
        # Step 2: Extract audio
        logger.info("=" * 50)
        logger.info("Step 2: Extracting audio")
        audio_processor = AudioProcessor()
        audio_path = audio_processor.extract_audio(video_path)
        
        if not audio_path:
            logger.error("Audio extraction failed")
            sys.exit(1)
        
        logger.info(f"✓ Audio extracted: {Path(audio_path).name}")
        
        # Step 3: Transcribe audio
        logger.info("=" * 50)
        logger.info("Step 3: Transcribing audio")
        transcriber = Transcriber(model_name=args.model)
        transcription_result = transcriber.transcribe_audio(audio_path)
        
        if not transcription_result:
            logger.error("Transcription failed")
            sys.exit(1)
        
        logger.info(f"✓ Transcription completed: {transcription_result['language']} detected")
        logger.info(f"  Text length: {len(transcription_result['text'])} characters")
        logger.info(f"  Segments: {len(transcription_result['segments'])}")
        
        # Step 4: Translate (if not transcribe-only)
        segments_for_subtitles = transcription_result['segments']
        
        if not args.transcribe_only and transcription_result['language'] != args.target_lang:
            logger.info("=" * 50)
            logger.info("Step 4: Translating text")
            translator = Translator()
            translated_segments = translator.translate_segments(
                transcription_result['segments'], 
                args.target_lang
            )
            
            if not translated_segments:
                logger.error("Translation failed")
                sys.exit(1)
            
            segments_for_subtitles = translated_segments
            logger.info(f"✓ Translation completed: {len(translated_segments)} segments translated")
        else:
            logger.info("Skipping translation (same language or transcribe-only mode)")
        
        # Step 5: Generate subtitles
        logger.info("=" * 50)
        logger.info("Step 5: Generating subtitles")
        subtitle_generator = SubtitleGenerator()
        srt_path = subtitle_generator.generate_srt(segments_for_subtitles)
        
        if not srt_path:
            logger.error("Subtitle generation failed")
            sys.exit(1)
        
        logger.info(f"✓ SRT file generated: {Path(srt_path).name}")
        
        # Validate subtitles
        if subtitle_generator.validate_srt(srt_path):
            logger.info("✓ SRT file validation passed")
        else:
            logger.warning("⚠ SRT file validation failed")
        
        # Optional: Embed or create external subtitles
        if args.embed_subtitles:
            logger.info("=" * 50)
            logger.info("Step 6: Embedding subtitles into video")
            output_video = subtitle_generator.embed_subtitles(video_path, srt_path)
            if output_video:
                logger.info(f"✓ Video with embedded subtitles: {Path(output_video).name}")
            else:
                logger.error("Failed to embed subtitles")
        
        if args.external_subtitles:
            logger.info("=" * 50)
            logger.info("Step 6: Creating external subtitle file")
            external_srt = subtitle_generator.create_external_subtitles(video_path, srt_path)
            if external_srt:
                logger.info(f"✓ External subtitle file: {Path(external_srt).name}")
            else:
                logger.error("Failed to create external subtitle file")
        
        # Show final statistics
        stats = subtitle_generator.get_subtitle_stats(srt_path)
        if stats:
            logger.info("=" * 50)
            logger.info("Final Statistics:")
            logger.info(f"  Video duration: {video_result['duration'] // 60}:{video_result['duration'] % 60:02d}")
            logger.info(f"  Subtitle count: {stats['subtitle_count']}")
            logger.info(f"  Total characters: {stats['total_characters']}")
            logger.info(f"  Average chars per subtitle: {stats['average_chars_per_subtitle']:.1f}")
        
        logger.info("=" * 50)
        logger.info("🎉 Processing pipeline completed successfully!")
        
        print(f"\nFiles generated:")
        print(f"  Video: {video_path}")
        print(f"  Audio: {audio_path}")
        print(f"  Subtitles: {srt_path}")
        
        if args.embed_subtitles and 'output_video' in locals():
            print(f"  Video with subtitles: {output_video}")
        
        if args.external_subtitles and 'external_srt' in locals():
            print(f"  External subtitles: {external_srt}")
        
    except KeyboardInterrupt:
        logger.info("Processing interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Pipeline error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()