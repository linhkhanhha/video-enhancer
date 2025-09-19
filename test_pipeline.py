#!/usr/bin/env python3
"""
Test the pipeline with existing downloaded files
"""

import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from src.core.audio_processor import AudioProcessor
from src.core.transcriber import Transcriber
from src.core.translator import Translator
from src.core.subtitle_generator import SubtitleGenerator
from src.utils.logger import logger

def main():
    print("🧪 Testing Pipeline with Existing Files")
    print("=" * 50)
    
    # Use existing downloaded video
    video_path = "data/downloads/15 Min. Yoga Routine für alle Level ｜ Rücken kräftigen und Schultern lockern ｜ Yoga Refresh.mp4"
    
    if not Path(video_path).exists():
        print("❌ Video file not found. Please run download first.")
        return
    
    try:
        # Step 1: Extract audio (if not already done)
        print("\n📍 Step 1: Extract Audio")
        audio_processor = AudioProcessor()
        audio_path = audio_processor.extract_audio(video_path)
        print(f"✅ Audio: {Path(audio_path).name}")
        
        # Step 2: Transcribe (first 60 seconds for quick test)
        print("\n📍 Step 2: Transcribe (Quick Test - 60s)")
        transcriber = Transcriber(model_name="tiny")  # Use tiny model for speed
        
        # For demo, we'll use a smaller audio segment
        print("ℹ️  Using Whisper tiny model for quick demo")
        transcription_result = transcriber.transcribe_audio(audio_path)
        
        if not transcription_result:
            print("❌ Transcription failed")
            return
        
        print(f"✅ Transcribed: {transcription_result['language']} detected")
        print(f"ℹ️  {len(transcription_result['segments'])} segments")
        
        # Step 3: Translate first 5 segments for demo
        print("\n📍 Step 3: Translate Sample Segments")
        translator = Translator()
        
        # Take first 5 segments for quick demo
        sample_segments = transcription_result['segments'][:5]
        translated_segments = translator.translate_segments(sample_segments, 'en')
        
        if translated_segments:
            print(f"✅ Translated {len(translated_segments)} sample segments")
            
            # Show sample
            for i, seg in enumerate(translated_segments[:2]):
                print(f"   {i+1}. [{seg['start']:.1f}s] {seg['text'][:50]}...")
        
        # Step 4: Generate subtitles from sample
        print("\n📍 Step 4: Generate Sample SRT")
        subtitle_generator = SubtitleGenerator()
        srt_path = subtitle_generator.generate_srt(translated_segments)
        
        if srt_path:
            print(f"✅ SRT generated: {Path(srt_path).name}")
            
            # Validate
            if subtitle_generator.validate_srt(srt_path):
                print("✅ SRT validation passed")
            
            # Show stats
            stats = subtitle_generator.get_subtitle_stats(srt_path)
            if stats:
                print(f"ℹ️  {stats['subtitle_count']} subtitles, {stats['total_characters']} chars")
        
        print("\n🎉 Pipeline Test Completed Successfully!")
        print("\nℹ️  This was a quick demo with sample segments.")
        print("ℹ️  For full processing, use: python process_video.py [URL]")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        logger.error(f"Pipeline test error: {e}", exc_info=True)

if __name__ == "__main__":
    main()