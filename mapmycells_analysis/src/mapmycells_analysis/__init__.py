"""
MapMyCells Analysis Pipeline

A configurable Python pipeline for analyzing single-cell RNA-seq data using MapMyCells
with multi-level performance metrics and heatmap visualizations.
"""

from .pipeline import MapMyCellsPipeline
from .config import Config
from .preprocessor import DataPreprocessor
from .client import MapMyCellsClient
from .processor import ResultsProcessor
from .visualization import VisualizationEngine

__version__ = "0.1.0"
__author__ = "Cellular Semantics Team"

__all__ = [
    "MapMyCellsPipeline",
    "Config",
    "DataPreprocessor",
    "MapMyCellsClient",
    "ResultsProcessor",
    "VisualizationEngine",
]