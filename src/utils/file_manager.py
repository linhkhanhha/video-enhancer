"""File management utilities"""

import os
import shutil
from pathlib import Path
from typing import List, Optional
from .logger import logger


class FileManager:
    """Utility class for file operations"""
    
    @staticmethod
    def ensure_directory(path: Path) -> Path:
        """Ensure directory exists, create if not"""
        path.mkdir(parents=True, exist_ok=True)
        return path
    
    @staticmethod
    def clean_filename(filename: str) -> str:
        """Clean filename by removing invalid characters"""
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        return filename
    
    @staticmethod
    def get_file_size(file_path: Path) -> int:
        """Get file size in bytes"""
        return file_path.stat().st_size if file_path.exists() else 0
    
    @staticmethod
    def move_file(source: Path, destination: Path) -> bool:
        """Move file from source to destination"""
        try:
            FileManager.ensure_directory(destination.parent)
            shutil.move(str(source), str(destination))
            logger.info(f"Moved file: {source} -> {destination}")
            return True
        except Exception as e:
            logger.error(f"Failed to move file {source} to {destination}: {e}")
            return False
    
    @staticmethod
    def copy_file(source: Path, destination: Path) -> bool:
        """Copy file from source to destination"""
        try:
            FileManager.ensure_directory(destination.parent)
            shutil.copy2(str(source), str(destination))
            logger.info(f"Copied file: {source} -> {destination}")
            return True
        except Exception as e:
            logger.error(f"Failed to copy file {source} to {destination}: {e}")
            return False
    
    @staticmethod
    def delete_file(file_path: Path) -> bool:
        """Delete file safely"""
        try:
            if file_path.exists():
                file_path.unlink()
                logger.info(f"Deleted file: {file_path}")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to delete file {file_path}: {e}")
            return False
    
    @staticmethod
    def find_files(directory: Path, pattern: str = "*") -> List[Path]:
        """Find files matching pattern in directory"""
        if not directory.exists():
            return []
        return list(directory.glob(pattern))