# Getting Started with MapMyCells Analysis Pipeline

This guide will walk you through setting up and running your first MapMyCells analysis.

## Installation

### Prerequisites

- Python 3.8 or higher
- A single-cell RNA-seq dataset in h5ad format

### Install the Package

1. Clone or download this repository
2. Install in development mode:

```bash
cd mapmycells_analysis
pip install -e .
```

### Install MapMyCells Backend

The pipeline requires the `cell_type_mapper` package:

```bash
pip install cell_type_mapper@git+https://github.com/AllenInstitute/cell_type_mapper
```

## Quick Start

### 1. Prepare Your Data

Ensure your h5ad file contains:
- Raw count data (preferably in `.raw` slot)
- Cell type annotations in `.obs` (e.g., "cluster", "cell_type")

### 2. Create Configuration

```python
from mapmycells_analysis import create_default_config

# Create a default configuration
config = create_default_config(
    h5ad_path="path/to/your/data.h5ad",
    output_path="my_config.yaml"
)
```

Or manually create `config.yaml`:

```yaml
input:
  h5ad_path: "path/to/your/data.h5ad"
  annotation_column: "cluster"
  backed_mode: true

processing:
  bootstrap_threshold: 0.8
  mapmycells_target: "WMB-taxonomy-v1"

output:
  results_dir: "results"
  formats: ["png", "pdf"]
  report_cell_loss: true
```

### 3. Run the Pipeline

```python
from mapmycells_analysis import MapMyCellsPipeline

# Load pipeline from config
pipeline = MapMyCellsPipeline.from_config("my_config.yaml")

# Run complete analysis
results = pipeline.run()

# Access results
metrics_summary = pipeline.get_metrics_summary()
cell_loss_summary = pipeline.get_cell_loss_summary()
```

### 4. View Results

The pipeline generates:

- **Multi-level heatmaps** showing F1, precision, and recall scores
- **Cell loss reports** documenting filtering effects
- **Metrics summaries** with detailed statistics
- **Combined results** CSV files for further analysis

Results are saved in your configured output directory:

```
results/
├── preprocessed/          # Cleaned h5ad files for MapMyCells
├── mapping/              # Raw MapMyCells outputs
├── processed/            # Calculated metrics and summaries
└── visualizations/       # Generated plots and heatmaps
```

## Understanding the Output

### Metrics Summary

The pipeline calculates three key metrics for each annotation at each taxonomy level:

- **Group Purity (Precision)**: Fraction of cells in annotation group mapping to the best target
- **Target Purity (Recall)**: Fraction of target cells coming from the annotation group
- **F1 Score**: Harmonic mean of group and target purity

### Cell Loss Report

Reports how many cells are filtered out at each step:

- Original cell counts per annotation
- Cells retained after bootstrap filtering
- Percentage loss for transparency

### Visualizations

- **F1 Heatmap**: Main result showing mapping quality across taxonomy levels
- **Multi-metric Comparison**: Side-by-side precision, recall, and F1 plots
- **Cell Loss Summary**: Bar charts showing filtering effects

## Configuration Options

### Key Parameters

- `bootstrap_threshold`: Confidence threshold for cell filtering (default: 0.8)
- `chunk_size`: Maximum cells per MapMyCells submission (default: 100,000)
- `backed_mode`: Use memory-efficient loading (recommended: true)
- `mapmycells_target`: Target taxonomy for mapping

### Memory Management

For large datasets:

1. Enable `backed_mode: true`
2. Adjust `chunk_size` based on available memory
3. Set `max_file_size_gb` appropriately

### Output Customization

- `formats`: Choose output formats (png, pdf, svg, eps)
- `report_cell_loss`: Include/exclude cell loss reporting
- `save_intermediate`: Keep intermediate processing files

## Troubleshooting

### Common Issues

1. **"cell_type_mapper not found"**
   - Install with: `pip install cell_type_mapper@git+https://github.com/AllenInstitute/cell_type_mapper`

2. **Memory errors with large files**
   - Enable `backed_mode: true`
   - Reduce `chunk_size`
   - Process annotations individually

3. **No cells pass bootstrap filtering**
   - Lower `bootstrap_threshold`
   - Check MapMyCells mapping quality
   - Verify annotation column contains expected values

4. **Empty visualization plots**
   - Check that metrics calculation succeeded
   - Verify annotation values exist in data
   - Review cell loss reports for filtering issues

### Getting Help

1. Check the implementation plan: `IMPLEMENTATION_PLAN.md`
2. Review example configurations in `examples/`
3. Run the basic usage example: `python examples/basic_usage.py`
4. Check test files for expected behavior

## Next Steps

1. **Validate Results**: Compare with original notebook analysis
2. **Customize Analysis**: Adjust thresholds and parameters
3. **Extend Pipeline**: Add custom metrics or visualizations
4. **Scale Analysis**: Process larger datasets with chunking

See the API documentation for detailed function references and advanced usage patterns.