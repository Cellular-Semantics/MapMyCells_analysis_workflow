#!/usr/bin/env python3
"""
Basic usage example for MapMyCells analysis pipeline.

This example demonstrates how to:
1. Create a configuration
2. Run the full pipeline
3. Access results and generate visualizations

Note: This example uses mock data and the placeholder MapMyCells client.
For real analysis, you'll need to install cell_type_mapper and provide actual data.
"""

import sys
from pathlib import Path

# Add the src directory to Python path for development
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from mapmycells_analysis import MapMyCellsPipeline, Config, create_default_config


def main():
    """Run basic pipeline example."""
    print("MapMyCells Analysis Pipeline - Basic Usage Example")
    print("=" * 50)

    # Example 1: Create a default configuration
    print("\n1. Creating default configuration...")

    # For this example, we'll use a placeholder path
    h5ad_path = "path/to/your/data.h5ad"
    config_path = "example_config.yaml"

    try:
        config = create_default_config(h5ad_path, config_path)
        print(f"✓ Created default configuration: {config_path}")
        print(f"  - Input file: {config.input.h5ad_path}")
        print(f"  - Annotation column: {config.input.annotation_column}")
        print(f"  - Bootstrap threshold: {config.processing.bootstrap_threshold}")
        print(f"  - Output directory: {config.output.results_dir}")
    except Exception as e:
        print(f"✗ Failed to create configuration: {e}")
        return

    # Example 2: Load configuration and create pipeline
    print("\n2. Loading configuration and creating pipeline...")

    try:
        # For this example, we'll modify the config to use the existing example
        config.input.h5ad_path = str(Path(__file__).parent / "config.yaml")  # Placeholder
        config.input.annotation_column = "cluster"
        config.output.results_dir = "example_results"

        # Create pipeline
        pipeline = MapMyCellsPipeline(config)
        print("✓ Pipeline created successfully")
        print(f"  - Preprocessor: {type(pipeline.preprocessor).__name__}")
        print(f"  - Client: {type(pipeline.client).__name__}")
        print(f"  - Processor: {type(pipeline.processor).__name__}")
        print(f"  - Visualizer: {type(pipeline.visualizer).__name__}")
    except Exception as e:
        print(f"✗ Failed to create pipeline: {e}")
        return

    # Example 3: Alternative - load from config file
    print("\n3. Alternative: Loading pipeline from config file...")

    try:
        # Create pipeline directly from config file
        pipeline_from_file = MapMyCellsPipeline.from_config("examples/config.yaml")
        print("✓ Pipeline loaded from config file")
    except Exception as e:
        print(f"✗ Failed to load from config: {e}")
        # This is expected since the example data file doesn't exist

    # Example 4: Running the pipeline (commented out for demo)
    print("\n4. Running the pipeline...")
    print("   [This step is commented out as it requires real data]")

    # Uncomment the following lines when you have real data:
    """
    try:
        # Run full pipeline
        results = pipeline.run()

        print("✓ Pipeline completed successfully")
        print(f"  - Execution time: {results['summary']['execution_time_seconds']:.2f} seconds")

        # Access results
        metrics_summary = pipeline.get_metrics_summary()
        if metrics_summary is not None:
            print(f"  - Processed {len(metrics_summary)} annotation-level combinations")
            print(f"  - Average F1 score: {metrics_summary['f1_score'].mean():.3f}")

        cell_loss_summary = pipeline.get_cell_loss_summary()
        if cell_loss_summary:
            total_cells_lost = sum(report['cells_lost'] for report in cell_loss_summary)
            print(f"  - Total cells lost through filtering: {total_cells_lost}")

        # Save pipeline report
        report_path = pipeline.save_pipeline_report("example_results/pipeline_report.json")
        print(f"  - Pipeline report saved: {report_path}")

    except Exception as e:
        print(f"✗ Pipeline execution failed: {e}")
    """

    # Example 5: Configuration validation
    print("\n5. Configuration validation...")

    try:
        # Test configuration validation
        test_config = Config.from_dict({
            "input": {"h5ad_path": "nonexistent.h5ad"},
            "processing": {"bootstrap_threshold": 1.5},  # Invalid threshold
            "output": {},
            "advanced": {}
        })
        test_config.validate()
    except Exception as e:
        print(f"✓ Configuration validation working: {e}")

    print("\n" + "=" * 50)
    print("Example completed!")
    print("\nNext steps:")
    print("1. Install cell_type_mapper: pip install cell_type_mapper@git+https://github.com/AllenInstitute/cell_type_mapper")
    print("2. Prepare your h5ad data file")
    print("3. Update the configuration with your data path")
    print("4. Run the pipeline!")


if __name__ == "__main__":
    main()