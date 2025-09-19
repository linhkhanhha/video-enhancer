"""Audio processing module for extracting and processing audio from video files"""

import subprocess
import os
from pathlib import Path
from typing import Optional, Dict, Any

from ..utils.config import config
from ..utils.logger import logger
from ..utils.file_manager import FileManager


class AudioProcessor:
    """Audio extraction and processing using FFmpeg"""
    
    def __init__(self, temp_dir: Optional[str] = None):
        self.temp_dir = Path(temp_dir) if temp_dir else config.get_path("temp")
        FileManager.ensure_directory(self.temp_dir)
    
    def extract_audio(self, video_path: str, output_path: Optional[str] = None, 
                     format: str = None, sample_rate: int = None) -> Optional[str]:
        """
        Extract audio from video file using FFmpeg.
        
        Args:
            video_path (str): Path to input video file
            output_path (str): Path for output audio file (optional)
            format (str): Audio format (wav, mp3, etc.)
            sample_rate (int): Audio sample rate in Hz
        
        Returns:
            str: Path to extracted audio file, or None if failed
        """
        video_file = Path(video_path)
        if not video_file.exists():
            logger.error(f"Video file not found: {video_path}")
            return None
        
        # Get configuration defaults
        format = format or config.get("audio.format", "wav")
        sample_rate = sample_rate or config.get("audio.sample_rate", 16000)
        
        # Generate output path if not provided
        if not output_path:
            audio_filename = f"{video_file.stem}.{format}"
            output_path = self.temp_dir / audio_filename
        else:
            output_path = Path(output_path)
        
        # Ensure output directory exists
        FileManager.ensure_directory(output_path.parent)
        
        try:
            # Build FFmpeg command
            cmd = [
                "ffmpeg",
                "-i", str(video_file),
                "-vn",  # No video
                "-acodec", "pcm_s16le" if format == "wav" else "libmp3lame",
                "-ar", str(sample_rate),
                "-ac", "1",  # Mono channel
                "-y",  # Overwrite output file
                str(output_path)
            ]
            
            logger.info(f"Extracting audio from {video_file.name}")
            logger.info(f"Output: {output_path}")
            logger.info(f"Format: {format}, Sample rate: {sample_rate}Hz")
            
            # Run FFmpeg
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )
            
            if output_path.exists():
                file_size = output_path.stat().st_size / (1024 * 1024)  # MB
                logger.info(f"Audio extracted successfully: {output_path}")
                logger.info(f"Audio file size: {file_size:.1f} MB")
                return str(output_path)
            else:
                logger.error("Audio extraction failed - output file not created")
                return None
                
        except subprocess.CalledProcessError as e:
            logger.error(f"FFmpeg error: {e.stderr}")
            return None
        except FileNotFoundError:
            logger.error("FFmpeg not found. Please install FFmpeg to extract audio.")
            return None
        except Exception as e:
            logger.error(f"Unexpected error during audio extraction: {e}")
            return None
    
    def get_audio_info(self, audio_path: str) -> Optional[Dict[str, Any]]:
        """
        Get audio file information using FFprobe.
        
        Args:
            audio_path (str): Path to audio file
        
        Returns:
            Dict containing audio information, or None if failed
        """
        audio_file = Path(audio_path)
        if not audio_file.exists():
            logger.error(f"Audio file not found: {audio_path}")
            return None
        
        try:
            cmd = [
                "ffprobe",
                "-v", "quiet",
                "-print_format", "json",
                "-show_format",
                "-show_streams",
                str(audio_file)
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )
            
            import json
            probe_data = json.loads(result.stdout)
            
            # Extract relevant information
            format_info = probe_data.get('format', {})
            stream_info = probe_data.get('streams', [{}])[0]
            
            return {
                'duration': float(format_info.get('duration', 0)),
                'size': int(format_info.get('size', 0)),
                'sample_rate': int(stream_info.get('sample_rate', 0)),
                'channels': int(stream_info.get('channels', 0)),
                'codec': stream_info.get('codec_name', 'unknown'),
                'bitrate': int(format_info.get('bit_rate', 0))
            }
            
        except subprocess.CalledProcessError as e:
            logger.error(f"FFprobe error: {e.stderr}")
            return None
        except FileNotFoundError:
            logger.error("FFprobe not found. Please install FFmpeg to get audio info.")
            return None
        except Exception as e:
            logger.error(f"Error getting audio info: {e}")
            return None
    
    def convert_audio_format(self, input_path: str, output_path: str, 
                           target_format: str = "wav", sample_rate: int = None) -> Optional[str]:
        """
        Convert audio file to different format.
        
        Args:
            input_path (str): Path to input audio file
            output_path (str): Path for output audio file
            target_format (str): Target audio format
            sample_rate (int): Target sample rate
        
        Returns:
            str: Path to converted audio file, or None if failed
        """
        input_file = Path(input_path)
        output_file = Path(output_path)
        
        if not input_file.exists():
            logger.error(f"Input audio file not found: {input_path}")
            return None
        
        sample_rate = sample_rate or config.get("audio.sample_rate", 16000)
        
        try:
            cmd = [
                "ffmpeg",
                "-i", str(input_file),
                "-acodec", "pcm_s16le" if target_format == "wav" else "libmp3lame",
                "-ar", str(sample_rate),
                "-y",
                str(output_file)
            ]
            
            logger.info(f"Converting {input_file.name} to {target_format}")
            
            subprocess.run(cmd, capture_output=True, text=True, check=True)
            
            if output_file.exists():
                logger.info(f"Audio converted successfully: {output_file}")
                return str(output_file)
            else:
                logger.error("Audio conversion failed")
                return None
                
        except subprocess.CalledProcessError as e:
            logger.error(f"FFmpeg conversion error: {e.stderr}")
            return None
        except Exception as e:
            logger.error(f"Error converting audio: {e}")
            return None