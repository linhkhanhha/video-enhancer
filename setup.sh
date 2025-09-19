#!/bin/bash
# Setup script for Video Enhancer - Phase 1

echo "🎥 Setting up Video Enhancer - Phase 1"
echo "======================================"

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed"
    exit 1
fi

echo "✅ Python 3 found"

# Check if FFmpeg is available
if ! command -v ffmpeg &> /dev/null; then
    echo "❌ FFmpeg is required but not installed"
    echo "📋 Install FFmpeg:"
    echo "   macOS: brew install ffmpeg"
    echo "   Ubuntu: sudo apt-get install ffmpeg"
    echo "   Windows: Download from https://ffmpeg.org/"
    exit 1
fi

echo "✅ FFmpeg found"

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p data/downloads data/processed data/temp logs

echo "✅ Directories created"

# Test the installation
echo "🧪 Testing installation..."
python -c "
import sys
sys.path.insert(0, '.')
try:
    from src.core.downloader import VideoDownloader
    from src.core.audio_processor import AudioProcessor
    from src.core.transcriber import Transcriber
    from src.core.translator import Translator
    from src.core.subtitle_generator import SubtitleGenerator
    print('✅ All modules imported successfully')
except Exception as e:
    print(f'❌ Import error: {e}')
    sys.exit(1)
"

if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 Setup completed successfully!"
    echo ""
    echo "🚀 Quick Start:"
    echo "   python process_video.py \"https://youtube.com/watch?v=VIDEO_ID\""
    echo ""
    echo "📖 For more options:"
    echo "   python process_video.py --help"
    echo ""
    echo "📚 Read the full documentation:"
    echo "   cat README.md"
else
    echo "❌ Setup failed during testing"
    exit 1
fi