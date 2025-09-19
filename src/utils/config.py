"""Configuration management for the video enhancer application"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any


class Config:
    """Configuration manager"""
    
    def __init__(self, config_file: str = None):
        self.config_file = config_file or "config/default.yaml"
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        config_path = Path(self.config_file)
        
        if config_path.exists():
            with open(config_path, 'r') as f:
                return yaml.safe_load(f) or {}
        
        return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Default configuration values"""
        return {
            "paths": {
                "downloads": "data/downloads",
                "processed": "data/processed", 
                "temp": "data/temp"
            },
            "video": {
                "quality": "best",
                "format": "mp4"
            },
            "audio": {
                "format": "wav",
                "sample_rate": 16000
            },
            "transcription": {
                "model": "base",
                "language": "auto"
            },
            "translation": {
                "target_language": "en",
                "service": "google"
            }
        }
    
    def get(self, key: str, default=None):
        """Get configuration value using dot notation"""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def get_path(self, path_key: str) -> Path:
        """Get path from configuration and ensure it exists"""
        path_str = self.get(f"paths.{path_key}")
        if not path_str:
            raise ValueError(f"Path '{path_key}' not found in configuration")
        
        path = Path(path_str)
        path.mkdir(parents=True, exist_ok=True)
        return path


# Global config instance
config = Config()