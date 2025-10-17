"""
AI-Powered Power BI Dashboard Generator Modules

This package contains all the core modules for the dashboard generator:
- data_processor: Handles data loading and preprocessing
- ai_models: Manages AI model loading and inference
- pbit_generator: Generates Power BI template files
- visualization_analyzer: Analyzes data for visualization recommendations
- tiny_recursive_agent: Multi-step reasoning agent for design processing
"""

__version__ = "1.0.0"
__author__ = "AI Dashboard Generator"

# Import main classes for easier access
try:
    from .data_processor import DataProcessor
    from .ai_models import AIModels
    from .pbit_generator import PBITGenerator
    from .visualization_analyzer import VisualizationAnalyzer
    from .tiny_recursive_agent import TinyRecursiveAgent
    
    __all__ = [
        'DataProcessor',
        'AIModels', 
        'PBITGenerator',
        'VisualizationAnalyzer',
        'TinyRecursiveAgent'
    ]
except ImportError as e:
    print(f"Warning: Some modules failed to import: {e}")
    __all__ = []
