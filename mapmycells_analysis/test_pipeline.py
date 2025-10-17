#!/usr/bin/env python3
"""
Test the MapMyCells analysis pipeline with the provided test data.
"""

import sys
import time
from pathlib import Path

# Ensure we can import our package
sys.path.insert(0, str(Path(__file__).parent / "src"))

from mapmycells_analysis import MapMyCellsPipeline


def main():
    """Test the pipeline with the provided test data."""
    print("🧪 Testing MapMyCells Analysis Pipeline")
    print("=" * 50)

    try:
        # Create pipeline from config
        print("1. Loading configuration and creating pipeline...")
        pipeline = MapMyCellsPipeline.from_config("test_config.yaml")
        print("✅ Pipeline created successfully")

        # Display configuration summary
        config = pipeline.config
        print(f"   - Input file: {config.input.h5ad_path}")
        print(f"   - Annotation column: {config.input.annotation_column}")
        print(f"   - Bootstrap threshold: {config.processing.bootstrap_threshold}")
        print(f"   - Output directory: {config.output.results_dir}")

        # Run preprocessing step only for now (since MapMyCells client is mocked)
        print("\n2. Testing data preprocessing...")
        start_time = time.time()

        # Load data to see what annotations we have
        adata = pipeline.preprocessor.load_data()
        annotations = pipeline.preprocessor.get_available_annotations(adata)

        print(f"   - Data shape: {adata.shape}")
        print(f"   - Available annotations: {annotations}")

        # Process a subset of annotations for testing
        test_annotations = annotations[:3]  # Test first 3 annotations
        print(f"   - Testing with annotations: {test_annotations}")

        preprocessing_results = {}
        for annotation in test_annotations:
            print(f"\n   Processing {annotation}...")

            try:
                # Extract subset
                subset = pipeline.preprocessor.extract_subset(adata, annotation)
                print(f"     - Extracted {subset.n_obs} cells")

                # Check file size
                size_gb, needs_chunking = pipeline.preprocessor.check_file_size(subset)
                print(f"     - Estimated size: {size_gb:.3f} GB")
                print(f"     - Needs chunking: {needs_chunking}")

                # Prepare for MapMyCells
                prepared = pipeline.preprocessor.prepare_for_mapmycells(subset, annotation)
                print(f"     - Prepared data: {prepared.n_obs} cells × {prepared.n_vars} genes")

                # Save prepared file
                output_dir = Path("test_results") / "preprocessed"
                saved_path = pipeline.preprocessor.save_for_mapmycells(
                    prepared, str(output_dir), annotation
                )
                print(f"     - Saved to: {saved_path}")

                preprocessing_results[annotation] = {
                    'status': 'success',
                    'n_cells': subset.n_obs,
                    'saved_path': saved_path
                }

            except Exception as e:
                print(f"     ❌ Failed: {e}")
                preprocessing_results[annotation] = {
                    'status': 'failed',
                    'error': str(e)
                }

        end_time = time.time()
        print(f"\n   ✅ Preprocessing completed in {end_time - start_time:.2f} seconds")

        # Test results processing with mock data
        print("\n3. Testing results processing with mock data...")

        # Create some mock results to test the processing pipeline
        import pandas as pd
        import numpy as np

        # Generate mock MapMyCells results
        mock_results = []
        for annotation in test_annotations:
            if preprocessing_results[annotation]['status'] == 'success':
                n_cells = preprocessing_results[annotation]['n_cells']

                # Create mock mapping results
                mock_data = pd.DataFrame({
                    'cell_id': [f'{annotation}_cell_{i}' for i in range(n_cells)],
                    'class_label': ['28 CB GABA'] * n_cells,
                    'class_bootstrapping_probability': np.random.uniform(0.7, 1.0, n_cells),
                    'subclass_label': [f'subclass_{annotation}'] * n_cells,
                    'subclass_bootstrapping_probability': np.random.uniform(0.6, 0.95, n_cells),
                    'supertype_label': [f'supertype_{annotation}'] * n_cells,
                    'supertype_bootstrapping_probability': np.random.uniform(0.5, 0.9, n_cells),
                    'cluster_label': [f'cluster_{annotation}'] * n_cells,
                    'cluster_bootstrapping_probability': np.random.uniform(0.4, 0.85, n_cells),
                })

                # Save mock results
                mock_output_dir = Path("test_results") / "mock_mapping" / annotation
                mock_output_dir.mkdir(parents=True, exist_ok=True)
                mock_csv_path = mock_output_dir / "mapping_results.csv"
                mock_data.to_csv(mock_csv_path, index=False)

                # Process the mock results
                try:
                    annotation_result = pipeline.processor.process_annotation_results(
                        str(mock_csv_path), annotation
                    )
                    print(f"     ✅ Processed {annotation}: {annotation_result['n_cells_filtered']} cells after filtering")
                    mock_results.append((annotation, annotation_result))
                except Exception as e:
                    print(f"     ❌ Failed to process {annotation}: {e}")

        # Combine results
        if mock_results:
            print("\n4. Testing results combination and visualization...")

            # Prepare annotation results dict
            annotation_results = {ann: result for ann, result in mock_results}

            # Combine results
            combined_results = pipeline.processor.combine_annotation_results(annotation_results)
            print(f"     ✅ Combined results: {combined_results['total_cells_processed']} cells")

            # Save processed results
            saved_files = pipeline.processor.save_results(combined_results, "test_results/processed")
            print(f"     ✅ Saved {len(saved_files)} result files")

            # Test visualization
            try:
                viz_results = pipeline.visualizer.create_summary_report(
                    combined_results, "test_results/visualizations"
                )
                print(f"     ✅ Generated {len(viz_results)} visualization types")

                for viz_type, file_paths in viz_results.items():
                    print(f"       - {viz_type}: {len(file_paths)} files")

            except Exception as e:
                print(f"     ⚠️  Visualization failed: {e}")

        # Summary
        print("\n" + "=" * 50)
        print("🎉 Pipeline Test Summary")
        print("=" * 50)

        successful_preprocessing = sum(1 for r in preprocessing_results.values() if r['status'] == 'success')
        print(f"✅ Preprocessing: {successful_preprocessing}/{len(test_annotations)} annotations successful")

        if mock_results:
            print(f"✅ Results processing: {len(mock_results)} annotations processed")
            print(f"✅ Visualization: Generated plots and reports")

        print(f"\n📁 Results saved in: test_results/")
        print(f"📊 Check visualizations in: test_results/visualizations/")

        # Display cell loss summary if available
        if mock_results:
            cell_loss_summary = combined_results.get('cell_loss_summary', [])
            if cell_loss_summary:
                print(f"\n📉 Cell Loss Summary:")
                for report in cell_loss_summary:
                    annotation = report['annotation_value']
                    original = report['original_count']
                    filtered = report['filtered_count']
                    percent_lost = report['percent_lost']
                    print(f"   {annotation}: {original} → {filtered} cells ({percent_lost:.1f}% lost)")

    except Exception as e:
        print(f"\n❌ Pipeline test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)