# 🎥 Video Enhancer - Phase 1 Complete

A comprehensive YouTube video processing pipeline that automatically downloads videos, extracts audio, transcribes speech, translates to any language, and generates synchronized subtitles.

## ✨ Features

- **🎯 One-Command Processing**: Single script processes everything from URL to subtitles
- **🌍 Multi-Language Support**: Auto-detects source language and translates to target language
- **🎵 High-Quality Audio**: 16kHz mono extraction optimized for speech recognition
- **🤖 AI-Powered Transcription**: OpenAI Whisper for accurate speech-to-text
- **📝 Perfect Synchronization**: Generates properly timed SRT subtitle files
- **🎬 Multiple Output Formats**: External SRT files or embedded subtitles
- **✅ Validation & Stats**: Automatic subtitle validation and detailed statistics

## 🚀 Quick Start

### Prerequisites
```bash
# Install FFmpeg (required for audio/video processing)
brew install ffmpeg  # macOS
# or
apt-get install ffmpeg  # Ubuntu

# Install Python dependencies
pip install -r requirements.txt
```

### Simple Usage
```bash
# Process any YouTube video with one command
python process_video.py "https://www.youtube.com/watch?v=VIDEO_ID"

# Translate to Spanish and create external subtitles
python process_video.py "https://youtube.com/watch?v=VIDEO_ID" --target-lang es --external-subtitles

# Use better transcription model and embed subtitles
python process_video.py "https://youtube.com/watch?v=VIDEO_ID" --model small --embed-subtitles
```

## 📖 Detailed Usage

### Complete Pipeline Script
The main script `process_video.py` handles everything automatically:

```bash
python process_video.py [URL] [OPTIONS]

Options:
  -t, --target-lang LANG    Target language (default: en)
  --transcribe-only         Only transcribe, don't translate  
  --external-subtitles      Create external .srt file
  --embed-subtitles         Embed subtitles into video
  --model MODEL             Whisper model: tiny, base, small, medium, large
  --quiet                   Minimal output
```

### Individual Components
You can also run each step separately:

```bash
# 1. Download video
python scripts/download_video.py "https://youtube.com/watch?v=VIDEO_ID"

# 2. Extract audio
python scripts/extract_audio.py "video.mp4" --info

# 3. Transcribe audio  
python scripts/transcribe_audio.py "audio.wav" --model base

# 4. Translate text
python scripts/translate_text.py "transcription.json" --segments --target en

# 5. Generate subtitles
python scripts/generate_subtitles.py "translated.json" --video "video.mp4" --external
```

## 🏗️ Architecture

### Modular Design
```
src/
├── core/                    # Core processing modules
│   ├── downloader.py       # YouTube video downloading
│   ├── audio_processor.py  # Audio extraction & processing
│   ├── transcriber.py      # Speech-to-text (Whisper)
│   ├── translator.py       # Multi-language translation
│   └── subtitle_generator.py # SRT generation & sync
├── utils/                   # Shared utilities
│   ├── config.py           # Configuration management
│   ├── logger.py           # Logging system
│   └── file_manager.py     # File operations
└── vision/                  # Phase 2: Computer vision (future)
```

### Data Flow
```
YouTube URL → Video Download → Audio Extraction → Speech Recognition → Translation → SRT Generation
```

## 🛠️ Configuration

### Default Settings (`config/default.yaml`)
```yaml
video:
  quality: "best"
  format: "mp4"

audio:
  format: "wav"
  sample_rate: 16000

transcription:
  model: "base"
  language: "auto"

translation:
  target_language: "en"
  service: "google"
```

### Supported Languages
- **Auto-detection**: Automatically detects source language
- **Translation**: Supports 100+ languages via Google Translate
- **Common codes**: en, es, fr, de, it, pt, ru, ja, ko, zh, etc.

## 📊 Example Output

```bash
$ python process_video.py "https://www.youtube.com/watch?v=NpDD8Sh1hzE"

============================================================
🎥 Video Processing Pipeline - Phase 1
============================================================
Process: Download → Audio → Transcribe → Translate → Subtitles

ℹ️  Processing: https://www.youtube.com/watch?v=NpDD8Sh1hzE
ℹ️  Target language: en
ℹ️  Whisper model: base

============================================================
📍 Step 1: Download Video
============================================================
✅ Downloaded: 15 Min. Yoga Routine für alle Level | Rücken kräftigen
ℹ️  Duration: 14:34
ℹ️  Size: 191.4 MB

============================================================
📍 Step 2: Extract Audio
============================================================
✅ Audio extracted
ℹ️  Format: WAV, 16kHz mono
ℹ️  Size: 26.7 MB

============================================================
📍 Step 3: Transcribe Speech
============================================================
✅ Transcription completed
ℹ️  Detected language: de
ℹ️  Text length: 9,411 characters
ℹ️  Segments: 119

============================================================
📍 Step 4: Translate DE → EN
============================================================
✅ Translation completed
ℹ️  Translated 119 segments

============================================================
📍 Step 5: Generate Subtitles
============================================================
✅ SRT file generated
✅ SRT validation passed

============================================================
🎉 PROCESSING COMPLETE!
============================================================
📊 Statistics:
   Video duration: 14:34
   Subtitles: 119 segments
   Characters: 8,245
   Processing time: 89.3 seconds

📁 Generated Files:
   🎥 Video: 15 Min. Yoga Routine für alle Level...mp4
   🎵 Audio: 15 Min. Yoga Routine für alle Level...wav
   📝 Subtitles: subtitles.srt

✨ Ready to watch with EN subtitles!
```

## 🔧 Dependencies

### Python Packages
- `yt-dlp` - YouTube video downloading
- `openai-whisper` - Speech-to-text transcription  
- `deep-translator` - Multi-language translation
- `PyYAML` - Configuration file parsing

### System Requirements
- **FFmpeg** - Audio/video processing (required)
- **Python 3.8+** - Runtime environment
- **Chrome browser** - For YouTube cookie authentication (recommended)

## 🚀 Phase 2 Roadmap

### Next Development Phase: Advanced Video Analysis for Yoga Content

#### 🎯 **Planned Features**
1. **🧘 Pose Detection**
   - MediaPipe-based yoga pose recognition
   - Real-time pose classification
   - Pose transition detection

2. **⏱️ Movement Analysis** 
   - Timing analysis for yoga sequences
   - Pose duration tracking
   - Movement flow analysis

3. **🎯 Movement Previews**
   - Generate preview clips for each pose
   - Automatic pose highlight extraction
   - Thumbnail generation for poses

4. **⏰ Countdown Timers**
   - Visual timers for pose holds
   - Breathing cue overlays
   - Progressive difficulty indicators

#### 🏗️ **Technical Implementation Plan**
- Extend `src/vision/` module with MediaPipe integration
- Add pose detection pipeline to main processing flow
- Create overlay generation system for visual enhancements
- Integrate with existing subtitle timing system

#### 📋 **Development Status**
- ✅ **Phase 1**: Complete video processing pipeline (DONE)
- 🔄 **Phase 2**: In planning - pose detection and movement analysis
- ⏳ **Phase 3**: Future - web interface and batch processing

#### 🛠️ **Getting Started with Phase 2**
```bash
# Create development branch
git checkout -b phase2-pose-detection

# Install additional dependencies (when ready)
pip install mediapipe opencv-python

# Start with pose detection module
# Development will begin in src/vision/pose_detector.py
```

## 🤝 Contributing

The modular architecture makes it easy to contribute:
- Add new translation services in `src/core/translator.py`
- Implement new transcription models in `src/core/transcriber.py`
- Enhance subtitle formats in `src/core/subtitle_generator.py`

## 📝 License

MIT License - Feel free to use, modify, and distribute.

---

**🎉 Phase 1 Complete!** Ready for yoga video processing with automated multilingual subtitles.