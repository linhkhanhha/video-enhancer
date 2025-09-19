"""Translation module for converting text between languages"""

import time
from typing import Optional, Dict, Any, List
from pathlib import Path

try:
    from deep_translator import GoogleTranslator
except ImportError:
    GoogleTranslator = None

from ..utils.config import config
from ..utils.logger import logger
from ..utils.file_manager import FileManager


class Translator:
    """Text translation using Google Translate or other services"""
    
    def __init__(self, service: str = None):
        self.service = service or config.get("translation.service", "google")
        self.target_language = config.get("translation.target_language", "en")
        self.translator = None
        self._init_translator()
    
    def _init_translator(self):
        """Initialize the translation service"""
        if self.service == "google":
            if GoogleTranslator is None:
                raise ImportError("deep-translator not installed. Run: pip install deep-translator")
            
            try:
                self.translator = GoogleTranslator(source='auto', target='en')
                logger.info("Google Translate service initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Google Translate: {e}")
                raise
        else:
            raise ValueError(f"Unsupported translation service: {self.service}")
    
    def translate_text(self, text: str, target_lang: str = None, 
                      source_lang: str = "auto") -> Optional[Dict[str, Any]]:
        """
        Translate text to target language.
        
        Args:
            text (str): Text to translate
            target_lang (str): Target language code (e.g., 'en', 'es', 'fr')
            source_lang (str): Source language code or 'auto' for detection
        
        Returns:
            Dict containing translation results, or None if failed
        """
        if not text or not text.strip():
            logger.warning("Empty text provided for translation")
            return None
        
        target_lang = target_lang or self.target_language
        
        if self.service == "google":
            return self._translate_google(text, target_lang, source_lang)
        else:
            logger.error(f"Translation service {self.service} not implemented")
            return None
    
    def _translate_google(self, text: str, target_lang: str, 
                         source_lang: str) -> Optional[Dict[str, Any]]:
        """Translate using Google Translate via deep-translator"""
        try:
            logger.info(f"Translating text ({len(text)} chars) from {source_lang} to {target_lang}")
            start_time = time.time()
            
            # Create translator with specific languages
            translator = GoogleTranslator(source=source_lang, target=target_lang)
            
            # Handle long text by splitting into chunks
            max_chunk_size = 4500  # Google Translate limit is ~5000 chars
            
            if len(text) <= max_chunk_size:
                translated_text = translator.translate(text)
                detected_lang = source_lang if source_lang != 'auto' else 'unknown'
            else:
                # Split text into sentences and process in chunks
                chunks = self._split_text_into_chunks(text, max_chunk_size)
                translated_chunks = []
                detected_lang = source_lang if source_lang != 'auto' else 'unknown'
                
                for i, chunk in enumerate(chunks):
                    logger.info(f"Translating chunk {i+1}/{len(chunks)}")
                    translated_chunk = translator.translate(chunk)
                    translated_chunks.append(translated_chunk)
                    
                    # Add small delay between requests to avoid rate limiting
                    if i < len(chunks) - 1:
                        time.sleep(0.1)
                
                translated_text = " ".join(translated_chunks)
            
            translation_time = time.time() - start_time
            
            translation_data = {
                'original_text': text,
                'translated_text': translated_text,
                'source_language': detected_lang,
                'target_language': target_lang,
                'service': self.service,
                'translation_time': translation_time,
                'character_count': len(text),
                'translated_character_count': len(translated_text)
            }
            
            logger.info(f"Translation completed in {translation_time:.1f} seconds")
            logger.info(f"Detected source language: {detected_lang}")
            logger.info(f"Translated {len(text)} → {len(translated_text)} characters")
            
            return translation_data
            
        except Exception as e:
            logger.error(f"Google Translate error: {e}")
            return None
    
    def _split_text_into_chunks(self, text: str, max_size: int) -> List[str]:
        """Split text into chunks at sentence boundaries"""
        sentences = text.replace('. ', '.\n').replace('! ', '!\n').replace('? ', '?\n').split('\n')
        chunks = []
        current_chunk = ""
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
                
            # If adding this sentence would exceed the limit, start a new chunk
            if len(current_chunk) + len(sentence) + 1 > max_size:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                    current_chunk = sentence
                else:
                    # Single sentence is too long, split it
                    chunks.append(sentence[:max_size])
                    current_chunk = sentence[max_size:]
            else:
                current_chunk += " " + sentence if current_chunk else sentence
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def translate_segments(self, segments: List[Dict[str, Any]], 
                          target_lang: str = None) -> Optional[List[Dict[str, Any]]]:
        """
        Translate timestamped segments (from transcription).
        
        Args:
            segments (List): List of segments with 'text', 'start', 'end' keys
            target_lang (str): Target language code
        
        Returns:
            List of translated segments with original timing, or None if failed
        """
        if not segments:
            logger.warning("No segments provided for translation")
            return None
        
        target_lang = target_lang or self.target_language
        translated_segments = []
        
        try:
            logger.info(f"Translating {len(segments)} segments")
            
            for i, segment in enumerate(segments):
                if 'text' not in segment:
                    logger.warning(f"Segment {i} missing 'text' field")
                    continue
                
                text = segment['text'].strip()
                if not text:
                    continue
                
                # Translate the segment text
                result = self.translate_text(text, target_lang, source_lang='de')
                
                if result:
                    translated_segment = {
                        'text': result['translated_text'],
                        'original_text': text,
                        'start': segment.get('start', 0),
                        'end': segment.get('end', 0),
                        'source_language': result['source_language'],
                        'target_language': result['target_language']
                    }
                    translated_segments.append(translated_segment)
                else:
                    logger.warning(f"Failed to translate segment {i}: {text[:50]}...")
                
                # Add delay between requests
                if i < len(segments) - 1:
                    time.sleep(0.1)
            
            logger.info(f"Successfully translated {len(translated_segments)}/{len(segments)} segments")
            return translated_segments
            
        except Exception as e:
            logger.error(f"Error translating segments: {e}")
            return None
    
    def save_translation(self, translation_data: Dict[str, Any], 
                        output_path: str) -> bool:
        """Save translation results to file"""
        try:
            output_file = Path(output_path)
            FileManager.ensure_directory(output_file.parent)
            
            import json
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(translation_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Translation saved to: {output_file}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save translation: {e}")
            return False
    
    def get_supported_languages(self) -> Dict[str, str]:
        """Get supported language codes and names"""
        if self.service == "google" and GoogleTranslator:
            try:
                from googletrans import LANGUAGES
                return LANGUAGES
            except ImportError:
                pass
        
        # Fallback common languages
        return {
            'en': 'english',
            'es': 'spanish', 
            'fr': 'french',
            'de': 'german',
            'it': 'italian',
            'pt': 'portuguese',
            'ru': 'russian',
            'ja': 'japanese',
            'ko': 'korean',
            'zh': 'chinese'
        }