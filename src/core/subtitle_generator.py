"""Subtitle generation module for creating SRT files from transcription segments"""

import os
import subprocess
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import timedelta

from ..utils.config import config
from ..utils.logger import logger
from ..utils.file_manager import FileManager


class SubtitleGenerator:
    """Generate and synchronize SRT subtitle files"""
    
    def __init__(self, output_dir: Optional[str] = None):
        self.output_dir = Path(output_dir) if output_dir else config.get_path("processed")
        FileManager.ensure_directory(self.output_dir)
    
    def generate_srt(self, segments: List[Dict[str, Any]], 
                    output_path: Optional[str] = None) -> Optional[str]:
        """
        Generate SRT subtitle file from timestamped segments.
        
        Args:
            segments (List): List of segments with 'text', 'start', 'end' keys
            output_path (str): Path for output SRT file
        
        Returns:
            str: Path to generated SRT file, or None if failed
        """
        if not segments:
            logger.error("No segments provided for SRT generation")
            return None
        
        if not output_path:
            output_path = self.output_dir / "subtitles.srt"
        else:
            output_path = Path(output_path)
        
        FileManager.ensure_directory(output_path.parent)
        
        try:
            logger.info(f"Generating SRT file with {len(segments)} segments")
            
            srt_content = []
            
            for i, segment in enumerate(segments, 1):
                if 'text' not in segment:
                    logger.warning(f"Segment {i} missing 'text' field")
                    continue
                
                text = segment['text'].strip()
                if not text:
                    continue
                
                start_time = segment.get('start', 0)
                end_time = segment.get('end', start_time + 2)  # Default 2-second duration
                
                # Format timestamps for SRT
                start_srt = self._seconds_to_srt_time(start_time)
                end_srt = self._seconds_to_srt_time(end_time)
                
                # Add SRT entry
                srt_entry = f"{i}\n{start_srt} --> {end_srt}\n{text}\n"
                srt_content.append(srt_entry)
            
            # Write SRT file
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(srt_content))
            
            logger.info(f"SRT file generated: {output_path}")
            logger.info(f"Total subtitle entries: {len(srt_content)}")
            
            return str(output_path)
            
        except Exception as e:
            logger.error(f"Error generating SRT file: {e}")
            return None
    
    def _seconds_to_srt_time(self, seconds: float) -> str:
        """Convert seconds to SRT time format (HH:MM:SS,mmm)"""
        td = timedelta(seconds=seconds)
        hours, remainder = divmod(td.total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        milliseconds = int((seconds % 1) * 1000)
        
        return f"{int(hours):02d}:{int(minutes):02d}:{int(seconds):02d},{milliseconds:03d}"
    
    def embed_subtitles(self, video_path: str, srt_path: str, 
                       output_path: Optional[str] = None) -> Optional[str]:
        """
        Embed SRT subtitles into video file using FFmpeg.
        
        Args:
            video_path (str): Path to input video file
            srt_path (str): Path to SRT subtitle file
            output_path (str): Path for output video with embedded subtitles
        
        Returns:
            str: Path to video with embedded subtitles, or None if failed
        """
        video_file = Path(video_path)
        srt_file = Path(srt_path)
        
        if not video_file.exists():
            logger.error(f"Video file not found: {video_path}")
            return None
        
        if not srt_file.exists():
            logger.error(f"SRT file not found: {srt_path}")
            return None
        
        if not output_path:
            output_path = self.output_dir / f"{video_file.stem}_with_subtitles.mp4"
        else:
            output_path = Path(output_path)
        
        FileManager.ensure_directory(output_path.parent)
        
        try:
            logger.info(f"Embedding subtitles into video: {video_file.name}")
            
            cmd = [
                "ffmpeg",
                "-i", str(video_file),
                "-i", str(srt_file),
                "-c", "copy",
                "-c:s", "mov_text",
                "-metadata:s:s:0", "language=eng",
                "-y",  # Overwrite output file
                str(output_path)
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )
            
            if output_path.exists():
                file_size = output_path.stat().st_size / (1024 * 1024)  # MB
                logger.info(f"Video with subtitles created: {output_path}")
                logger.info(f"Output file size: {file_size:.1f} MB")
                return str(output_path)
            else:
                logger.error("Failed to create video with subtitles")
                return None
                
        except subprocess.CalledProcessError as e:
            logger.error(f"FFmpeg error: {e.stderr}")
            return None
        except FileNotFoundError:
            logger.error("FFmpeg not found. Please install FFmpeg to embed subtitles.")
            return None
        except Exception as e:
            logger.error(f"Error embedding subtitles: {e}")
            return None
    
    def create_external_subtitles(self, video_path: str, srt_path: str) -> Optional[str]:
        """
        Create external subtitle file with same name as video for auto-loading.
        
        Args:
            video_path (str): Path to video file
            srt_path (str): Path to SRT file
        
        Returns:
            str: Path to copied SRT file, or None if failed
        """
        video_file = Path(video_path)
        srt_file = Path(srt_path)
        
        if not video_file.exists():
            logger.error(f"Video file not found: {video_path}")
            return None
        
        if not srt_file.exists():
            logger.error(f"SRT file not found: {srt_path}")
            return None
        
        # Create SRT file with same name as video
        external_srt_path = video_file.parent / f"{video_file.stem}.srt"
        
        try:
            if FileManager.copy_file(srt_file, external_srt_path):
                logger.info(f"External subtitle file created: {external_srt_path}")
                return str(external_srt_path)
            else:
                return None
                
        except Exception as e:
            logger.error(f"Error creating external subtitle file: {e}")
            return None
    
    def validate_srt(self, srt_path: str) -> bool:
        """
        Validate SRT file format and content.
        
        Args:
            srt_path (str): Path to SRT file
        
        Returns:
            bool: True if valid, False otherwise
        """
        srt_file = Path(srt_path)
        
        if not srt_file.exists():
            logger.error(f"SRT file not found: {srt_path}")
            return False
        
        try:
            with open(srt_file, 'r', encoding='utf-8') as f:
                content = f.read().strip()
            
            if not content:
                logger.error("SRT file is empty")
                return False
            
            # Basic validation - check for sequence numbers and timestamps
            lines = content.split('\n')
            subtitle_count = 0
            
            for i, line in enumerate(lines):
                line = line.strip()
                if not line:
                    continue
                
                # Check if line is a sequence number
                if line.isdigit():
                    subtitle_count += 1
                    # Next non-empty line should be timestamp
                    timestamp_found = False
                    for j in range(i + 1, len(lines)):
                        next_line = lines[j].strip()
                        if next_line:
                            if ' --> ' in next_line:
                                timestamp_found = True
                            break
                    
                    if not timestamp_found:
                        logger.error(f"Invalid SRT format: missing timestamp for subtitle {subtitle_count}")
                        return False
            
            logger.info(f"SRT file validation passed: {subtitle_count} subtitles found")
            return True
            
        except Exception as e:
            logger.error(f"Error validating SRT file: {e}")
            return False
    
    def get_subtitle_stats(self, srt_path: str) -> Optional[Dict[str, Any]]:
        """
        Get statistics about subtitle file.
        
        Args:
            srt_path (str): Path to SRT file
        
        Returns:
            Dict with subtitle statistics, or None if failed
        """
        if not self.validate_srt(srt_path):
            return None
        
        try:
            with open(srt_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            lines = content.strip().split('\n')
            subtitle_count = 0
            total_chars = 0
            total_duration = 0
            
            for line in lines:
                line = line.strip()
                if ' --> ' in line:
                    # Parse timestamps
                    start_str, end_str = line.split(' --> ')
                    start_time = self._srt_time_to_seconds(start_str)
                    end_time = self._srt_time_to_seconds(end_str)
                    total_duration = max(total_duration, end_time)
                elif line and not line.isdigit():
                    # Subtitle text
                    total_chars += len(line)
                    subtitle_count += 1
            
            return {
                'subtitle_count': subtitle_count,
                'total_characters': total_chars,
                'total_duration': total_duration,
                'average_chars_per_subtitle': total_chars / subtitle_count if subtitle_count > 0 else 0,
                'file_size': Path(srt_path).stat().st_size
            }
            
        except Exception as e:
            logger.error(f"Error getting subtitle stats: {e}")
            return None
    
    def _srt_time_to_seconds(self, srt_time: str) -> float:
        """Convert SRT time format (HH:MM:SS,mmm) to seconds"""
        try:
            time_part, ms_part = srt_time.replace(',', '.').split('.')
            h, m, s = map(int, time_part.split(':'))
            ms = int(ms_part.ljust(3, '0')[:3])  # Ensure 3 digits
            
            return h * 3600 + m * 60 + s + ms / 1000
        except:
            return 0.0