#!/usr/bin/env python3
"""
Example script to reproduce the MLI-PLI analysis from the original notebooks.

This script demonstrates how to configure the pipeline to match the
original analysis parameters and reproduce the results shown in Figure 2.
"""

import sys
from pathlib import Path

# Add the src directory to Python path for development
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from mapmycells_analysis import MapMyCellsPipeline, Config, InputConfig, ProcessingConfig, OutputConfig, AdvancedConfig


def create_mli_pli_config(h5ad_path: str) -> Config:
    """
    Create configuration matching the original MLI-PLI analysis.

    Parameters from the original notebooks:
    - Bootstrap threshold: 0.8
    - Annotations: PLI_1, PLI_2, PLI_3, MLI1, MLI2
    - Target taxonomy: WMB (Whole Mouse Brain)
    - Confidence filtering: >0.8 bootstrap score
    """

    config = Config(
        input=InputConfig(
            h5ad_path=h5ad_path,
            annotation_column="cluster",  # Original used 'cluster' column
            backed_mode=True  # Memory efficient for large cerebellar dataset
        ),
        processing=ProcessingConfig(
            chunk_size=150000,  # MapMyCells limit
            bootstrap_threshold=0.8,  # Original threshold
            mapmycells_target="WMB-taxonomy-v1",  # Whole Mouse Brain taxonomy
            max_file_size_gb=2.0
        ),
        output=OutputConfig(
            results_dir="mli_pli_results",
            formats=["png", "pdf"],  # Publication quality
            report_cell_loss=True,  # Important for scientific transparency
            save_intermediate=True
        ),
        advanced=AdvancedConfig(
            algorithms=["correlation"],  # Match original algorithm choice
            parallel_processing=False,
            random_seed=42,  # For reproducibility
            log_level="INFO"
        )
    )

    return config


def main():
    """
    Reproduce the MLI-PLI analysis.
    """
    print("MLI-PLI Analysis Reproduction")
    print("=" * 40)

    # Configuration
    print("\n1. Setting up configuration...")

    # You'll need to update this path to your actual data file
    # The original analysis used cerebellar interneuron data
    h5ad_path = "path/to/cerebellar_interneuron_data.h5ad"

    # Create configuration
    config = create_mli_pli_config(h5ad_path)

    print("Configuration:")
    print(f"  - Data file: {config.input.h5ad_path}")
    print(f"  - Annotation column: {config.input.annotation_column}")
    print(f"  - Bootstrap threshold: {config.processing.bootstrap_threshold}")
    print(f"  - MapMyCells target: {config.processing.mapmycells_target}")
    print(f"  - Output directory: {config.output.results_dir}")

    # Save configuration for reference
    config.to_yaml("mli_pli_config.yaml")
    print(f"  - Configuration saved: mli_pli_config.yaml")

    # Expected annotations in the original dataset
    expected_annotations = ["PLI_1", "PLI_2", "PLI_3", "MLI1", "MLI2"]
    print(f"  - Expected annotations: {expected_annotations}")

    print("\n2. Creating pipeline...")

    try:
        pipeline = MapMyCellsPipeline(config)
        print("✓ Pipeline created successfully")
    except Exception as e:
        print(f"✗ Failed to create pipeline: {e}")
        return

    print("\n3. Running analysis...")
    print("   [Uncomment the following section when you have the data file]")

    # Uncomment this section when you have the actual data file:
    """
    try:
        # Run pipeline with specific annotations
        results = pipeline.run(annotations=expected_annotations)

        print("✓ Analysis completed successfully")

        # Print summary
        summary = results['summary']
        print(f"  - Execution time: {summary['execution_time_seconds']:.2f} seconds")

        # Check preprocessing results
        preprocessing = results['preprocessing']
        print(f"  - Annotations processed: {preprocessing['n_successful']}/{len(expected_annotations)}")

        # Check cell loss
        cell_loss_summary = pipeline.get_cell_loss_summary()
        if cell_loss_summary:
            print("\\n  Cell Loss Summary:")
            for report in cell_loss_summary:
                annotation = report['annotation_value']
                original = report['original_count']
                filtered = report['filtered_count']
                percent_lost = report['percent_lost']
                print(f"    {annotation}: {original} → {filtered} cells ({percent_lost:.1f}% lost)")

        # Check metrics
        metrics_summary = pipeline.get_metrics_summary()
        if metrics_summary is not None:
            print("\\n  Best F1 Scores by Annotation:")
            best_scores = metrics_summary.groupby('annotation_value')['f1_score'].max()
            for annotation, f1_score in best_scores.items():
                print(f"    {annotation}: {f1_score:.3f}")

        # Save detailed report
        report_path = pipeline.save_pipeline_report("mli_pli_results/analysis_report.json")
        print(f"\\n  - Detailed report saved: {report_path}")

        print("\\n4. Generated outputs:")

        # List visualization outputs
        viz_results = results.get('visualization', {})
        if viz_results.get('status') == 'success':
            saved_plots = viz_results['saved_plots']
            for plot_type, file_paths in saved_plots.items():
                print(f"  - {plot_type}: {len(file_paths)} files")
                for file_path in file_paths[:2]:  # Show first 2 files
                    print(f"    {file_path}")
                if len(file_paths) > 2:
                    print(f"    ... and {len(file_paths) - 2} more")

        print("\\n5. Comparison with original results:")
        print("   To validate the reproduction:")
        print("   1. Compare F1 scores with Table 1 in the original README")
        print("   2. Check that heatmap patterns match Figure 2")
        print("   3. Verify cell counts and loss percentages")
        print("   4. Ensure taxonomy mappings are consistent")

    except Exception as e:
        print(f"✗ Analysis failed: {e}")
        import traceback
        traceback.print_exc()
    """

    print("\n" + "=" * 40)
    print("Setup completed!")
    print("\nTo run the actual analysis:")
    print("1. Obtain the cerebellar interneuron h5ad file")
    print("2. Update h5ad_path in this script")
    print("3. Uncomment the analysis section")
    print("4. Run: python reproduce_mli_pli_analysis.py")
    print("\nExpected results should match:")
    print("- Table 1: Best mappings and F1 scores")
    print("- Figure 2: Multi-level heatmap")
    print("- Cell counts from preprocessing notebooks")


if __name__ == "__main__":
    main()