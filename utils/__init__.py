"""
Utilities Package

Contains utility modules for file handling and common operations
used across the AI-powered Power BI dashboard generator.
"""

__version__ = "1.0.0"
__author__ = "AI Dashboard Generator"

# Import main utility classes for easier access
try:
    from .file_utils import FileUtils
    
    __all__ = [
        'FileUtils'
    ]
except ImportError as e:
    print(f"Warning: Some utilities failed to import: {e}")
    __all__ = []
