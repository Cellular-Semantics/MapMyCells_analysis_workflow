"""
Main pipeline orchestrator for MapMyCells analysis.
Coordinates data preprocessing, mapping, results processing, and visualization.
"""

import logging
import time
from pathlib import Path
from typing import Dict, List, Optional, Any, Union

import pandas as pd

from .config import Config
from .preprocessor import DataPreprocessor
from .client import MapMyCellsClient
from .processor import ResultsProcessor
from .visualization import VisualizationEngine


logger = logging.getLogger(__name__)


class MapMyCellsPipeline:
    """
    Main pipeline for MapMyCells analysis.

    Orchestrates the complete workflow from h5ad input to final visualizations:
    1. Data preprocessing and chunking
    2. MapMyCells mapping
    3. Results processing and metrics calculation
    4. Visualization generation
    """

    def __init__(self, config: Config):
        """Initialize pipeline with configuration."""
        self.config = config
        self.setup_logging()

        # Initialize components
        self.preprocessor = DataPreprocessor(config)
        self.client = MapMyCellsClient(config)
        self.processor = ResultsProcessor(config)
        self.visualizer = VisualizationEngine(config)

        # Track pipeline state
        self.results = {}
        self.start_time = None
        self.end_time = None

    def setup_logging(self) -> None:
        """Setup logging configuration."""
        logging.basicConfig(
            level=getattr(logging, self.config.advanced.log_level),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )

    @classmethod
    def from_config(cls, config_path: str) -> "MapMyCellsPipeline":
        """
        Create pipeline from configuration file.

        Args:
            config_path: Path to YAML configuration file

        Returns:
            Initialized pipeline
        """
        config = Config.from_yaml(config_path)
        config.validate()
        return cls(config)

    def run(self, annotations: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Run the complete analysis pipeline.

        Args:
            annotations: List of specific annotations to process (processes all if None)

        Returns:
            Dictionary with complete pipeline results
        """
        self.start_time = time.time()
        logger.info("Starting MapMyCells analysis pipeline")

        try:
            # Step 1: Data preprocessing
            logger.info("Step 1: Data preprocessing")
            preprocessing_results = self._run_preprocessing(annotations)
            self.results['preprocessing'] = preprocessing_results

            # Step 2: MapMyCells mapping
            logger.info("Step 2: MapMyCells mapping")
            mapping_results = self._run_mapping(preprocessing_results)
            self.results['mapping'] = mapping_results

            # Step 3: Results processing
            logger.info("Step 3: Results processing and metrics calculation")
            processing_results = self._run_processing(mapping_results)
            self.results['processing'] = processing_results

            # Step 4: Visualization
            logger.info("Step 4: Visualization generation")
            visualization_results = self._run_visualization(processing_results)
            self.results['visualization'] = visualization_results

            self.end_time = time.time()
            total_time = self.end_time - self.start_time

            # Create summary
            summary = self._create_pipeline_summary(total_time)
            self.results['summary'] = summary

            logger.info(f"Pipeline completed successfully in {total_time:.2f} seconds")
            return self.results

        except Exception as e:
            self.end_time = time.time()
            logger.error(f"Pipeline failed: {e}")
            self.results['error'] = str(e)
            raise

    def _run_preprocessing(self, annotations: Optional[List[str]] = None) -> Dict[str, Any]:
        """Run data preprocessing step."""
        logger.info("Loading and preprocessing data")

        # Load data to get available annotations
        adata = self.preprocessor.load_data()
        available_annotations = self.preprocessor.get_available_annotations(adata)

        # Determine which annotations to process
        if annotations is None:
            target_annotations = available_annotations
            logger.info(f"Processing all {len(target_annotations)} annotations")
        else:
            # Validate requested annotations
            invalid_annotations = set(annotations) - set(available_annotations)
            if invalid_annotations:
                raise ValueError(f"Invalid annotations: {invalid_annotations}. "
                               f"Available: {available_annotations}")
            target_annotations = annotations
            logger.info(f"Processing {len(target_annotations)} requested annotations")

        del adata  # Free memory

        # Process each annotation
        preprocessing_results = {}
        for annotation in target_annotations:
            logger.info(f"Preprocessing annotation: {annotation}")
            try:
                # Create output directory for this annotation
                annotation_dir = Path(self.config.output.results_dir) / "preprocessed" / annotation

                # Process annotation (returns file path or list of chunk paths)
                processed_paths = self.preprocessor.process_annotation(annotation, str(annotation_dir))
                preprocessing_results[annotation] = {
                    'status': 'success',
                    'output_paths': processed_paths if isinstance(processed_paths, list) else [processed_paths],
                    'is_chunked': isinstance(processed_paths, list)
                }
                logger.info(f"Successfully preprocessed {annotation}")

            except Exception as e:
                logger.error(f"Failed to preprocess {annotation}: {e}")
                preprocessing_results[annotation] = {
                    'status': 'failed',
                    'error': str(e)
                }

        return {
            'target_annotations': target_annotations,
            'available_annotations': available_annotations,
            'results': preprocessing_results,
            'n_successful': sum(1 for r in preprocessing_results.values() if r['status'] == 'success'),
            'n_failed': sum(1 for r in preprocessing_results.values() if r['status'] == 'failed')
        }

    def _run_mapping(self, preprocessing_results: Dict[str, Any]) -> Dict[str, Any]:
        """Run MapMyCells mapping step."""
        logger.info("Running MapMyCells mapping")

        mapping_results = {}
        successful_preprocessing = {
            annotation: result for annotation, result in preprocessing_results['results'].items()
            if result['status'] == 'success'
        }

        for annotation, prep_result in successful_preprocessing.items():
            logger.info(f"Mapping annotation: {annotation}")
            try:
                output_paths = prep_result['output_paths']
                annotation_mapping_results = []

                for i, h5ad_path in enumerate(output_paths):
                    logger.info(f"Processing file {i+1}/{len(output_paths)}: {h5ad_path}")

                    # Create output directory for mapping results
                    mapping_output_dir = Path(self.config.output.results_dir) / "mapping" / annotation
                    if len(output_paths) > 1:
                        mapping_output_dir = mapping_output_dir / f"chunk_{i+1}"

                    # Run mapping
                    mapping_result = self.client.run_mapping(h5ad_path, str(mapping_output_dir))
                    annotation_mapping_results.append(mapping_result)

                mapping_results[annotation] = {
                    'status': 'success',
                    'results': annotation_mapping_results,
                    'is_chunked': len(output_paths) > 1
                }

            except Exception as e:
                logger.error(f"Failed to map {annotation}: {e}")
                mapping_results[annotation] = {
                    'status': 'failed',
                    'error': str(e)
                }

        return {
            'results': mapping_results,
            'n_successful': sum(1 for r in mapping_results.values() if r['status'] == 'success'),
            'n_failed': sum(1 for r in mapping_results.values() if r['status'] == 'failed')
        }

    def _run_processing(self, mapping_results: Dict[str, Any]) -> Dict[str, Any]:
        """Run results processing and metrics calculation step."""
        logger.info("Processing results and calculating metrics")

        processing_results = {}
        successful_mapping = {
            annotation: result for annotation, result in mapping_results['results'].items()
            if result['status'] == 'success'
        }

        # Process each annotation's results
        annotation_results = {}
        for annotation, mapping_result in successful_mapping.items():
            logger.info(f"Processing results for annotation: {annotation}")
            try:
                # Handle chunked vs non-chunked results
                if mapping_result['is_chunked']:
                    # For chunked results, we would need to combine them
                    # This is a simplified approach - in practice, you might want
                    # to merge the CSV files before processing
                    logger.warning(f"Chunked results for {annotation} - using first chunk only (placeholder)")
                    mapping_info = mapping_result['results'][0]
                else:
                    mapping_info = mapping_result['results'][0]

                # Find the CSV results file
                result_files = mapping_info.get('result_files', [])
                csv_files = [f for f in result_files if f.endswith('.csv')]

                if not csv_files:
                    raise ValueError(f"No CSV results file found for {annotation}")

                # Process the results
                csv_path = csv_files[0]
                annotation_result = self.processor.process_annotation_results(csv_path, annotation)
                annotation_results[annotation] = annotation_result

            except Exception as e:
                logger.error(f"Failed to process results for {annotation}: {e}")
                annotation_results[annotation] = {
                    'status': 'failed',
                    'error': str(e)
                }

        # Combine all annotation results
        if annotation_results:
            # Filter successful results
            successful_annotation_results = {
                k: v for k, v in annotation_results.items()
                if 'status' not in v or v.get('status') != 'failed'
            }

            if successful_annotation_results:
                combined_results = self.processor.combine_annotation_results(successful_annotation_results)

                # Save results
                processing_output_dir = Path(self.config.output.results_dir) / "processed"
                saved_files = self.processor.save_results(combined_results, str(processing_output_dir))

                processing_results = {
                    'status': 'success',
                    'combined_results': combined_results,
                    'saved_files': saved_files,
                    'annotation_results': annotation_results,
                    'n_annotations_processed': len(successful_annotation_results)
                }
            else:
                processing_results = {
                    'status': 'failed',
                    'error': 'No successful annotation results to combine'
                }
        else:
            processing_results = {
                'status': 'failed',
                'error': 'No annotation results to process'
            }

        return processing_results

    def _run_visualization(self, processing_results: Dict[str, Any]) -> Dict[str, Any]:
        """Run visualization generation step."""
        logger.info("Generating visualizations")

        if processing_results['status'] != 'success':
            logger.warning("Skipping visualization due to processing errors")
            return {'status': 'skipped', 'reason': 'Processing failed'}

        try:
            # Create visualizations
            viz_output_dir = Path(self.config.output.results_dir) / "visualizations"
            saved_plots = self.visualizer.create_summary_report(
                processing_results['combined_results'],
                str(viz_output_dir)
            )

            return {
                'status': 'success',
                'saved_plots': saved_plots,
                'output_dir': str(viz_output_dir)
            }

        except Exception as e:
            logger.error(f"Failed to generate visualizations: {e}")
            return {
                'status': 'failed',
                'error': str(e)
            }

    def _create_pipeline_summary(self, total_time: float) -> Dict[str, Any]:
        """Create pipeline execution summary."""
        summary = {
            'execution_time_seconds': total_time,
            'config': {
                'h5ad_path': self.config.input.h5ad_path,
                'annotation_column': self.config.input.annotation_column,
                'bootstrap_threshold': self.config.processing.bootstrap_threshold,
                'mapmycells_target': self.config.processing.mapmycells_target,
                'output_dir': self.config.output.results_dir
            },
            'steps': {}
        }

        # Summarize each step
        for step_name in ['preprocessing', 'mapping', 'processing', 'visualization']:
            if step_name in self.results:
                step_result = self.results[step_name]
                if isinstance(step_result, dict):
                    if 'n_successful' in step_result and 'n_failed' in step_result:
                        summary['steps'][step_name] = {
                            'status': 'success' if step_result['n_failed'] == 0 else 'partial',
                            'n_successful': step_result['n_successful'],
                            'n_failed': step_result['n_failed']
                        }
                    elif 'status' in step_result:
                        summary['steps'][step_name] = {
                            'status': step_result['status']
                        }

        return summary

    def get_metrics_summary(self) -> Optional[pd.DataFrame]:
        """Get metrics summary DataFrame from results."""
        if 'processing' in self.results and self.results['processing']['status'] == 'success':
            combined_results = self.results['processing']['combined_results']
            return combined_results.get('metrics_summary')
        return None

    def get_cell_loss_summary(self) -> Optional[List[Dict[str, Any]]]:
        """Get cell loss summary from results."""
        if 'processing' in self.results and self.results['processing']['status'] == 'success':
            combined_results = self.results['processing']['combined_results']
            return combined_results.get('cell_loss_summary')
        return None

    def save_pipeline_report(self, output_path: str) -> str:
        """
        Save a comprehensive pipeline report.

        Args:
            output_path: Path for the report file

        Returns:
            Path to saved report
        """
        import json
        from datetime import datetime

        report = {
            'timestamp': datetime.now().isoformat(),
            'pipeline_version': '0.1.0',
            'config': self.config.__dict__,
            'results_summary': self.results.get('summary', {}),
            'execution_details': {
                k: v for k, v in self.results.items()
                if k not in ['processing']  # Exclude large data structures
            }
        }

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2, default=str)

        logger.info(f"Pipeline report saved to {output_path}")
        return str(output_path)