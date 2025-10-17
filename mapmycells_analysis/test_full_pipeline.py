#!/usr/bin/env python3
"""
Test the full MapMyCells analysis pipeline with the provided test data.
"""

import sys
import time
from pathlib import Path

# Ensure we can import our package
sys.path.insert(0, str(Path(__file__).parent / "src"))

from mapmycells_analysis import MapMyCellsPipeline


def main():
    """Test the full pipeline with the provided test data."""
    print("🚀 Testing FULL MapMyCells Analysis Pipeline")
    print("=" * 60)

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

        # Run the full pipeline on a subset of annotations
        print("\n2. Running full pipeline...")
        start_time = time.time()

        # Select specific annotations for testing (avoid 'low quality')
        test_annotations = ['CT', 'ET', 'IT', 'Pvalb', 'Sst']
        print(f"   - Processing annotations: {test_annotations}")

        # Run full pipeline
        results = pipeline.run(annotations=test_annotations)

        end_time = time.time()
        total_time = end_time - start_time

        print(f"\n✅ Full pipeline completed in {total_time:.2f} seconds")

        # Display results summary
        print("\n3. Pipeline Results Summary:")
        print("-" * 40)

        summary = results.get('summary', {})
        if summary:
            print(f"   - Total execution time: {summary.get('execution_time_seconds', 0):.2f}s")

            # Step-by-step summary
            steps = summary.get('steps', {})
            for step_name, step_info in steps.items():
                status = step_info.get('status', 'unknown')
                if 'n_successful' in step_info:
                    successful = step_info['n_successful']
                    failed = step_info['n_failed']
                    print(f"   - {step_name}: {status} ({successful} successful, {failed} failed)")
                else:
                    print(f"   - {step_name}: {status}")

        # Display preprocessing results
        preprocessing = results.get('preprocessing', {})
        if preprocessing:
            print(f"\n   📊 Preprocessing Details:")
            preprocessing_results = preprocessing.get('results', {})
            for annotation, result in preprocessing_results.items():
                status = result.get('status', 'unknown')
                if status == 'success':
                    paths = result.get('output_paths', [])
                    is_chunked = result.get('is_chunked', False)
                    chunk_info = f" ({len(paths)} chunks)" if is_chunked else ""
                    print(f"      {annotation}: ✅ {status}{chunk_info}")
                else:
                    error = result.get('error', 'Unknown error')
                    print(f"      {annotation}: ❌ {status} - {error}")

        # Display cell loss information
        cell_loss_summary = pipeline.get_cell_loss_summary()
        if cell_loss_summary:
            print(f"\n   📉 Cell Loss Summary:")
            total_original = sum(report['original_count'] for report in cell_loss_summary)
            total_filtered = sum(report['filtered_count'] for report in cell_loss_summary)
            total_lost = total_original - total_filtered
            total_percent_lost = (total_lost / total_original) * 100 if total_original > 0 else 0

            print(f"      Total: {total_original} → {total_filtered} cells ({total_percent_lost:.1f}% lost)")
            for report in cell_loss_summary:
                annotation = report['annotation_value']
                original = report['original_count']
                filtered = report['filtered_count']
                percent_lost = report['percent_lost']
                print(f"      {annotation}: {original} → {filtered} cells ({percent_lost:.1f}% lost)")

        # Display metrics summary
        metrics_summary = pipeline.get_metrics_summary()
        if metrics_summary is not None and not metrics_summary.empty:
            print(f"\n   📈 Performance Metrics:")
            print(f"      Total annotation-level combinations: {len(metrics_summary)}")

            # Best F1 scores by annotation
            best_f1_scores = metrics_summary.groupby('annotation_value')['f1_score'].max()
            mean_f1 = best_f1_scores.mean()
            print(f"      Average best F1 score: {mean_f1:.3f}")

            print(f"      Best F1 scores by annotation:")
            for annotation, f1_score in best_f1_scores.items():
                print(f"        {annotation}: {f1_score:.3f}")

            # Show best mappings
            print(f"\n      Best mappings by annotation:")
            best_mappings = metrics_summary.loc[metrics_summary.groupby('annotation_value')['f1_score'].idxmax()]
            for _, row in best_mappings.iterrows():
                annotation = row['annotation_value']
                level = row['level']
                target = row['best_target']
                f1_score = row['f1_score']
                precision = row['group_purity']
                recall = row['target_purity']
                n_cells = row['n_cells']
                print(f"        {annotation} → {target} ({level})")
                print(f"          F1: {f1_score:.3f}, Precision: {precision:.3f}, Recall: {recall:.3f}, Cells: {int(n_cells)}")

        # Display visualization results
        viz_results = results.get('visualization', {})
        if viz_results and viz_results.get('status') == 'success':
            print(f"\n   🎨 Generated Visualizations:")
            saved_plots = viz_results.get('saved_plots', {})
            for plot_type, file_paths in saved_plots.items():
                print(f"      {plot_type}: {len(file_paths)} files")
                for file_path in file_paths:
                    print(f"        📁 {file_path}")

        # Display output file locations
        print(f"\n4. Output Files:")
        print("-" * 20)
        results_dir = Path(config.output.results_dir)
        if results_dir.exists():
            print(f"   📁 Main results directory: {results_dir}")

            # List key output directories
            subdirs = ['preprocessed', 'mapping', 'processed', 'visualizations']
            for subdir in subdirs:
                subdir_path = results_dir / subdir
                if subdir_path.exists():
                    files = list(subdir_path.rglob('*.*'))
                    print(f"   📁 {subdir}/: {len(files)} files")

        # Save a comprehensive report
        report_path = pipeline.save_pipeline_report("test_results/full_pipeline_report.json")
        print(f"\n   📄 Detailed report saved: {report_path}")

        print("\n" + "=" * 60)
        print("🎉 FULL PIPELINE TEST COMPLETED SUCCESSFULLY!")
        print("=" * 60)

        return True

    except Exception as e:
        print(f"\n❌ Full pipeline test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)