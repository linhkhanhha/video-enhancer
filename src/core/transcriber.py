"""Speech-to-text transcription module using OpenAI Whisper"""

import os
import time
from pathlib import Path
from typing import Optional, Dict, Any, List

try:
    import whisper
except ImportError:
    whisper = None

from ..utils.config import config
from ..utils.logger import logger
from ..utils.file_manager import FileManager


class Transcriber:
    """Speech-to-text transcription using OpenAI Whisper"""
    
    def __init__(self, model_name: str = None):
        if whisper is None:
            raise ImportError("OpenAI Whisper not installed. Run: pip install openai-whisper")
        
        self.model_name = model_name or config.get("transcription.model", "base")
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """Load Whisper model"""
        try:
            logger.info(f"Loading Whisper model: {self.model_name}")
            start_time = time.time()
            self.model = whisper.load_model(self.model_name)
            load_time = time.time() - start_time
            logger.info(f"Model loaded in {load_time:.1f} seconds")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            raise
    
    def transcribe_audio(self, audio_path: str, language: str = None, 
                        output_path: str = None) -> Optional[Dict[str, Any]]:
        """
        Transcribe audio file to text.
        
        Args:
            audio_path (str): Path to audio file
            language (str): Language code (e.g., 'en', 'de', 'auto')
            output_path (str): Path to save transcription results
        
        Returns:
            Dict containing transcription results, or None if failed
        """
        audio_file = Path(audio_path)
        if not audio_file.exists():
            logger.error(f"Audio file not found: {audio_path}")
            return None
        
        if self.model is None:
            logger.error("Whisper model not loaded")
            return None
        
        language = language or config.get("transcription.language", "auto")
        if language == "auto":
            language = None  # Let Whisper auto-detect
        
        try:
            logger.info(f"Transcribing audio: {audio_file.name}")
            logger.info(f"Language: {language or 'auto-detect'}")
            
            start_time = time.time()
            
            # Transcribe with Whisper
            result = self.model.transcribe(
                str(audio_file),
                language=language,
                task="transcribe",
                verbose=False
            )
            
            transcription_time = time.time() - start_time
            logger.info(f"Transcription completed in {transcription_time:.1f} seconds")
            
            # Extract information
            transcription_data = {
                'text': result['text'].strip(),
                'language': result.get('language', 'unknown'),
                'segments': result.get('segments', []),
                'audio_path': str(audio_file),
                'model': self.model_name,
                'transcription_time': transcription_time
            }
            
            # Save to file if output path provided
            if output_path:
                self._save_transcription(transcription_data, output_path)
            
            logger.info(f"Detected language: {transcription_data['language']}")
            logger.info(f"Text length: {len(transcription_data['text'])} characters")
            logger.info(f"Number of segments: {len(transcription_data['segments'])}")
            
            return transcription_data
            
        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            return None
    
    def _save_transcription(self, transcription_data: Dict[str, Any], output_path: str):
        """Save transcription results to file"""
        try:
            output_file = Path(output_path)
            FileManager.ensure_directory(output_file.parent)
            
            # Save as JSON
            import json
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(transcription_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Transcription saved to: {output_file}")
            
        except Exception as e:
            logger.error(f"Failed to save transcription: {e}")
    
    def transcribe_with_timestamps(self, audio_path: str, language: str = None) -> Optional[List[Dict[str, Any]]]:
        """
        Transcribe audio with detailed timestamps for each segment.
        
        Args:
            audio_path (str): Path to audio file
            language (str): Language code
        
        Returns:
            List of segments with timestamps, or None if failed
        """
        result = self.transcribe_audio(audio_path, language)
        if not result:
            return None
        
        segments = []
        for segment in result.get('segments', []):
            segments.append({
                'text': segment.get('text', '').strip(),
                'start': segment.get('start', 0),
                'end': segment.get('end', 0),
                'confidence': segment.get('avg_logprob', 0)
            })
        
        return segments
    
    def get_supported_languages(self) -> List[str]:
        """Get list of supported languages"""
        if whisper is None:
            return []
        
        try:
            return list(whisper.tokenizer.LANGUAGES.keys())
        except:
            return ['en', 'es', 'fr', 'de', 'it', 'pt', 'ru', 'ja', 'ko', 'zh']
    
    def estimate_transcription_time(self, audio_duration: float) -> float:
        """
        Estimate transcription time based on audio duration and model size.
        
        Args:
            audio_duration (float): Audio duration in seconds
        
        Returns:
            float: Estimated transcription time in seconds
        """
        # Rough estimates based on model size (real-time factor)
        model_factors = {
            'tiny': 0.1,
            'base': 0.2,
            'small': 0.4,
            'medium': 0.8,
            'large': 1.5
        }
        
        factor = model_factors.get(self.model_name, 0.5)
        return audio_duration * factor