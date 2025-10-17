# MapMyCells Analysis Pipeline

A configurable Python pipeline for analyzing single-cell RNA-seq data using MapMyCells with multi-level performance metrics and heatmap visualizations.

## Features

- **Memory-efficient processing** with backed mode h5ad loading
- **Configurable workflows** via YAML configuration
- **Multi-level taxonomy analysis** with precision, recall, and F1 metrics
- **Cell loss reporting** for transparency in filtering
- **Scalable chunking** for large datasets
- **Interactive visualizations** with customizable heatmaps

## Quick Start

```python
from mapmycells_analysis import MapMyCellsPipeline

# Run analysis with configuration file
pipeline = MapMyCellsPipeline.from_config("config.yaml")
results = pipeline.run()

# Generate heatmap
results.plot_heatmap(save_path="results/heatmap.png")
```

## Installation

```bash
pip install -e .
```

## Requirements

- Python 3.8+
- scanpy
- pandas
- numpy
- seaborn
- matplotlib
- pyyaml
- cell_type_mapper

## Project Structure

```
mapmycells_analysis/
├── src/mapmycells_analysis/
│   ├── __init__.py
│   ├── config.py           # Configuration system
│   ├── preprocessor.py     # Data preprocessing with backed mode
│   ├── client.py          # MapMyCells client wrapper
│   ├── processor.py       # Results processing and metrics
│   ├── visualization.py   # Heatmap generation
│   └── pipeline.py        # Main pipeline orchestrator
├── tests/                 # Test suite
├── examples/             # Example configurations and notebooks
└── docs/                # Documentation
```

## Configuration

See `examples/config.yaml` for detailed configuration options.

## Contributing

Please read IMPLEMENTATION_PLAN.md for development guidelines and known issues.