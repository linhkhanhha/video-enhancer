#!/usr/bin/env python3
"""
🎥 Complete Video Processing Pipeline - Phase 1
===============================================

Single command to process YouTube videos:
Download → Extract Audio → Transcribe → Translate → Generate Subtitles

Usage:
    python process_video.py "https://youtube.com/watch?v=VIDEO_ID"
    python process_video.py "https://youtube.com/watch?v=VIDEO_ID" --target-lang es
    python process_video.py "https://youtube.com/watch?v=VIDEO_ID" --external-subtitles
"""

import sys
import argparse
import time
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from src.core.downloader import VideoDownloader
from src.core.audio_processor import AudioProcessor
from src.core.transcriber import Transcriber
from src.core.translator import Translator
from src.core.subtitle_generator import SubtitleGenerator
from src.utils.logger import logger


def print_banner():
    """Print welcome banner"""
    print("=" * 60)
    print("🎥 Video Processing Pipeline - Phase 1")
    print("=" * 60)
    print("Process: Download → Audio → Transcribe → Translate → Subtitles")
    print()


def print_step(step_num, title):
    """Print step header"""
    print(f"\n{'='*60}")
    print(f"📍 Step {step_num}: {title}")
    print('='*60)


def print_success(message):
    """Print success message"""
    print(f"✅ {message}")


def print_error(message):
    """Print error message"""
    print(f"❌ {message}")


def print_info(message):
    """Print info message"""
    print(f"ℹ️  {message}")


def main():
    parser = argparse.ArgumentParser(
        description="🎥 Complete YouTube Video Processing Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python process_video.py "https://youtube.com/watch?v=dQw4w9WgXcQ"
  python process_video.py "URL" --target-lang es --external-subtitles
  python process_video.py "URL" --model small --embed-subtitles
        """
    )
    
    parser.add_argument("url", help="YouTube video URL")
    parser.add_argument("-t", "--target-lang", default="en", 
                       help="Target language for translation (default: en)")
    parser.add_argument("--transcribe-only", action="store_true", 
                       help="Only transcribe, don't translate")
    parser.add_argument("--embed-subtitles", action="store_true", 
                       help="Embed subtitles into video file")
    parser.add_argument("--external-subtitles", action="store_true", 
                       help="Create external subtitle file (auto-loads in players)")
    parser.add_argument("--model", default="base", 
                       choices=["tiny", "base", "small", "medium", "large"],
                       help="Whisper model size - larger = more accurate (default: base)")
    parser.add_argument("--quiet", action="store_true", 
                       help="Minimal output (errors only)")
    
    args = parser.parse_args()
    
    if not args.quiet:
        print_banner()
    
    start_time = time.time()
    
    try:
        # Validate URL
        if not ('youtube.com' in args.url or 'youtu.be' in args.url):
            print_error("Invalid YouTube URL provided")
            sys.exit(1)
        
        if not args.quiet:
            print_info(f"Processing: {args.url}")
            print_info(f"Target language: {args.target_lang}")
            print_info(f"Whisper model: {args.model}")
        
        # Step 1: Download video
        if not args.quiet:
            print_step(1, "Download Video")
        
        downloader = VideoDownloader()
        video_result = downloader.download_video(args.url)
        
        if not video_result:
            print_error("Video download failed")
            sys.exit(1)
        
        video_path = video_result['video_path']
        video_title = video_result['title']
        duration_str = f"{video_result['duration'] // 60}:{video_result['duration'] % 60:02d}"
        
        if not args.quiet:
            print_success(f"Downloaded: {video_title}")
            print_info(f"Duration: {duration_str}")
            print_info(f"Size: {Path(video_path).stat().st_size / (1024*1024):.1f} MB")
        
        # Step 2: Extract audio
        if not args.quiet:
            print_step(2, "Extract Audio")
        
        audio_processor = AudioProcessor()
        audio_path = audio_processor.extract_audio(video_path)
        
        if not audio_path:
            print_error("Audio extraction failed")
            sys.exit(1)
        
        if not args.quiet:
            print_success("Audio extracted")
            print_info(f"Format: WAV, 16kHz mono")
            print_info(f"Size: {Path(audio_path).stat().st_size / (1024*1024):.1f} MB")
        
        # Step 3: Transcribe audio
        if not args.quiet:
            print_step(3, "Transcribe Speech")
        
        transcriber = Transcriber(model_name=args.model)
        transcription_result = transcriber.transcribe_audio(audio_path)
        
        if not transcription_result:
            print_error("Transcription failed")
            sys.exit(1)
        
        detected_lang = transcription_result['language']
        text_length = len(transcription_result['text'])
        segment_count = len(transcription_result['segments'])
        
        if not args.quiet:
            print_success(f"Transcription completed")
            print_info(f"Detected language: {detected_lang}")
            print_info(f"Text length: {text_length:,} characters")
            print_info(f"Segments: {segment_count}")
        
        # Step 4: Translate (if needed)
        segments_for_subtitles = transcription_result['segments']
        translation_performed = False
        
        if not args.transcribe_only and detected_lang != args.target_lang:
            if not args.quiet:
                print_step(4, f"Translate {detected_lang.upper()} → {args.target_lang.upper()}")
            
            translator = Translator()
            translated_segments = translator.translate_segments(
                transcription_result['segments'], 
                args.target_lang
            )
            
            if not translated_segments:
                print_error("Translation failed")
                sys.exit(1)
            
            segments_for_subtitles = translated_segments
            translation_performed = True
            
            if not args.quiet:
                print_success(f"Translation completed")
                print_info(f"Translated {len(translated_segments)} segments")
        else:
            if not args.quiet:
                if args.transcribe_only:
                    print_info("Skipping translation (transcribe-only mode)")
                else:
                    print_info(f"Skipping translation (already in {args.target_lang})")
        
        # Step 5: Generate subtitles
        step_num = 5 if translation_performed else 4
        if not args.quiet:
            print_step(step_num, "Generate Subtitles")
        
        subtitle_generator = SubtitleGenerator()
        srt_path = subtitle_generator.generate_srt(segments_for_subtitles)
        
        if not srt_path:
            print_error("Subtitle generation failed")
            sys.exit(1)
        
        # Validate subtitles
        validation_passed = subtitle_generator.validate_srt(srt_path)
        
        if not args.quiet:
            print_success("SRT file generated")
            if validation_passed:
                print_success("SRT validation passed")
            else:
                print_error("SRT validation failed")
        
        # Optional: Create external or embedded subtitles
        output_video = None
        external_srt = None
        
        if args.external_subtitles:
            step_num += 1
            if not args.quiet:
                print_step(step_num, "Create External Subtitles")
            
            external_srt = subtitle_generator.create_external_subtitles(video_path, srt_path)
            if external_srt:
                if not args.quiet:
                    print_success("External subtitle file created")
                    print_info("Will auto-load in most video players")
            else:
                print_error("Failed to create external subtitle file")
        
        if args.embed_subtitles:
            step_num += 1
            if not args.quiet:
                print_step(step_num, "Embed Subtitles")
            
            output_video = subtitle_generator.embed_subtitles(video_path, srt_path)
            if output_video:
                if not args.quiet:
                    print_success("Subtitles embedded into video")
                    print_info(f"Size: {Path(output_video).stat().st_size / (1024*1024):.1f} MB")
            else:
                print_error("Failed to embed subtitles")
        
        # Final summary
        total_time = time.time() - start_time
        
        if not args.quiet:
            print(f"\n{'='*60}")
            print("🎉 PROCESSING COMPLETE!")
            print('='*60)
            
            # Show statistics
            stats = subtitle_generator.get_subtitle_stats(srt_path)
            if stats:
                print(f"📊 Statistics:")
                print(f"   Video duration: {duration_str}")
                print(f"   Subtitles: {stats['subtitle_count']} segments")
                print(f"   Characters: {stats['total_characters']:,}")
                print(f"   Processing time: {total_time:.1f} seconds")
            
            print(f"\n📁 Generated Files:")
            print(f"   🎥 Video: {Path(video_path).name}")
            print(f"   🎵 Audio: {Path(audio_path).name}")
            print(f"   📝 Subtitles: {Path(srt_path).name}")
            
            if external_srt:
                print(f"   📋 External SRT: {Path(external_srt).name}")
            
            if output_video:
                print(f"   🎬 Video + Subs: {Path(output_video).name}")
            
            print(f"\n✨ Ready to watch with {args.target_lang.upper()} subtitles!")
        else:
            # Quiet mode - just print essential info
            print(f"✅ Success: {video_title}")
            print(f"📝 Subtitles: {srt_path}")
            if external_srt:
                print(f"📋 External: {external_srt}")
            if output_video:
                print(f"🎬 With subs: {output_video}")
        
    except KeyboardInterrupt:
        print_error("Processing interrupted by user")
        sys.exit(1)
    except Exception as e:
        print_error(f"Pipeline error: {e}")
        logger.error(f"Detailed error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()