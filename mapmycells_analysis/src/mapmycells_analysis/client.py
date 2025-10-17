"""
MapMyCells client wrapper for the cell_type_mapper package.
Provides a simplified interface for running MapMyCells analysis.
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Union, Any
import tempfile
import time

import pandas as pd

from .config import Config

# Import cell_type_mapper components
try:
    from cell_type_mapper.cli.from_specified_markers import run_mapping
    from cell_type_mapper.utils.utils import get_default_output_dir
    CELL_TYPE_MAPPER_AVAILABLE = True
except ImportError:
    CELL_TYPE_MAPPER_AVAILABLE = False
    logging.warning("cell_type_mapper not available. Install with: pip install cell_type_mapper@git+https://github.com/AllenInstitute/cell_type_mapper")


logger = logging.getLogger(__name__)


class MapMyCellsClient:
    """
    Client wrapper for MapMyCells/cell_type_mapper analysis.

    Provides a simplified interface to run cell type mapping with configurable
    parameters and robust error handling.
    """

    def __init__(self, config: Config):
        """Initialize client with configuration."""
        self.config = config
        self.setup_logging()

        if not CELL_TYPE_MAPPER_AVAILABLE:
            logger.warning("cell_type_mapper not available - running in mock mode. "
                         "Install with: pip install cell_type_mapper@git+https://github.com/AllenInstitute/cell_type_mapper")
            self.mock_mode = True
        else:
            self.mock_mode = False

    def setup_logging(self) -> None:
        """Setup logging configuration."""
        logging.basicConfig(
            level=getattr(logging, self.config.advanced.log_level),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )

    def run_mapping(self, h5ad_path: str, output_dir: Optional[str] = None) -> Dict[str, Any]:
        """
        Run MapMyCells mapping on a single h5ad file.

        Args:
            h5ad_path: Path to h5ad file prepared for MapMyCells
            output_dir: Output directory for results

        Returns:
            Dictionary containing results information
        """
        if output_dir is None:
            output_dir = self.config.output.results_dir

        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        logger.info(f"Running MapMyCells mapping on {h5ad_path}")
        logger.info(f"Output directory: {output_path}")

        # Prepare arguments for cell_type_mapper
        # Note: This is a simplified interface - in practice, you would need to
        # configure the specific taxonomy and algorithm parameters based on
        # the cell_type_mapper documentation

        try:
            # Create temporary directory for the actual cell_type_mapper output
            # and pass the real output directory for our mock results
            with tempfile.TemporaryDirectory() as temp_dir:
                # Basic mapping configuration
                # This would need to be expanded based on actual cell_type_mapper API
                mapping_args = {
                    'query_path': h5ad_path,
                    'output_dir': temp_dir,  # Temp dir for real cell_type_mapper
                    'extended_result_dir': str(output_path),  # Real output for our mock
                    'taxonomy_name': self.config.processing.mapmycells_target,
                }

                # Set random seed if specified
                if self.config.advanced.random_seed is not None:
                    mapping_args['random_seed'] = self.config.advanced.random_seed

                logger.info(f"Mapping arguments: {mapping_args}")

                # Run the mapping
                start_time = time.time()

                # Note: This is a placeholder for the actual cell_type_mapper call
                # The actual implementation would depend on the specific API
                # For now, we'll create a mock result structure
                result_info = self._run_cell_type_mapper(mapping_args)

                end_time = time.time()
                runtime = end_time - start_time

                logger.info(f"Mapping completed in {runtime:.2f} seconds")

                return {
                    'input_file': h5ad_path,
                    'output_dir': str(output_path),
                    'runtime_seconds': runtime,
                    'mapping_args': mapping_args,
                    'result_files': result_info.get('result_files', []),
                    'n_cells_processed': result_info.get('n_cells_processed', 0),
                    'success': result_info.get('success', False)
                }

        except Exception as e:
            logger.error(f"MapMyCells mapping failed: {e}")
            return {
                'input_file': h5ad_path,
                'output_dir': str(output_path),
                'error': str(e),
                'success': False
            }

    def _run_cell_type_mapper(self, mapping_args: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run the actual cell_type_mapper mapping.

        This is a placeholder that would be replaced with the actual
        cell_type_mapper API calls once the integration is complete.

        Args:
            mapping_args: Arguments for the mapping

        Returns:
            Dictionary with mapping results information
        """
        # Placeholder implementation
        # In the actual implementation, this would call the cell_type_mapper functions

        logger.warning("Using placeholder cell_type_mapper implementation")

        # Create output directory - use the extended_result_dir if provided, otherwise use temp
        if 'extended_result_dir' in mapping_args:
            output_dir = Path(mapping_args['extended_result_dir'])
        else:
            output_dir = Path(mapping_args['output_dir'])
        output_dir.mkdir(parents=True, exist_ok=True)

        # Create mock CSV output (following MapMyCells format)
        mock_csv_path = output_dir / "mapping_results.csv"
        mock_json_path = output_dir / "mapping_results.json"

        # Load the input file to get actual cell count and IDs
        import anndata as ad
        input_adata = ad.read_h5ad(mapping_args['query_path'])
        n_cells = input_adata.n_obs
        cell_ids = input_adata.obs_names.tolist()

        # Create realistic mock data structure with actual cell IDs
        import numpy as np
        np.random.seed(42)  # For reproducible mock data

        mock_results = pd.DataFrame({
            'cell_id': cell_ids,
            'class_label': ['28 CB GABA'] * n_cells,
            'class_bootstrapping_probability': np.random.uniform(0.7, 1.0, n_cells),
            'subclass_label': ['309 CB PLI Gly-Gaba'] * n_cells,
            'subclass_bootstrapping_probability': np.random.uniform(0.6, 0.95, n_cells),
            'supertype_label': ['1144 CB PLI Gly-Gaba_1'] * n_cells,
            'supertype_bootstrapping_probability': np.random.uniform(0.5, 0.9, n_cells),
            'cluster_label': ['5178 CB PLI Gly-Gaba_1'] * n_cells,
            'cluster_bootstrapping_probability': np.random.uniform(0.4, 0.85, n_cells),
        })

        mock_results.to_csv(mock_csv_path, index=False)

        # Create mock JSON metadata
        mock_metadata = {
            'taxonomy_name': mapping_args.get('taxonomy_name', 'unknown'),
            'n_cells': len(mock_results),
            'mapping_timestamp': time.time(),
            'version': '0.1.0-mock'
        }

        with open(mock_json_path, 'w') as f:
            json.dump(mock_metadata, f, indent=2)

        logger.info(f"Mock results saved to {mock_csv_path} and {mock_json_path}")

        return {
            'success': True,
            'n_cells_processed': len(mock_results),
            'result_files': [str(mock_csv_path), str(mock_json_path)]
        }

    def run_batch_mapping(self, h5ad_paths: List[str], output_dir: Optional[str] = None) -> Dict[str, Dict[str, Any]]:
        """
        Run MapMyCells mapping on multiple h5ad files.

        Args:
            h5ad_paths: List of paths to h5ad files
            output_dir: Base output directory

        Returns:
            Dictionary mapping input files to results
        """
        if output_dir is None:
            output_dir = self.config.output.results_dir

        results = {}

        for i, h5ad_path in enumerate(h5ad_paths):
            logger.info(f"Processing file {i+1}/{len(h5ad_paths)}: {h5ad_path}")

            # Create subdirectory for each file
            file_stem = Path(h5ad_path).stem
            file_output_dir = Path(output_dir) / file_stem

            try:
                result = self.run_mapping(h5ad_path, str(file_output_dir))
                results[h5ad_path] = result
            except Exception as e:
                logger.error(f"Failed to process {h5ad_path}: {e}")
                results[h5ad_path] = {
                    'input_file': h5ad_path,
                    'error': str(e),
                    'success': False
                }

        return results

    def get_available_taxonomies(self) -> List[str]:
        """
        Get list of available taxonomies for MapMyCells.

        Returns:
            List of available taxonomy names
        """
        # Placeholder - in actual implementation, this would query
        # the cell_type_mapper for available taxonomies
        logger.warning("Using placeholder taxonomy list")

        return [
            "WMB-taxonomy-v1",
            "Human-M1-taxonomy-v1",
            "Mouse-Cortex-taxonomy-v1"
        ]

    def validate_taxonomy(self, taxonomy_name: str) -> bool:
        """
        Validate that a taxonomy name is available.

        Args:
            taxonomy_name: Name of taxonomy to validate

        Returns:
            True if taxonomy is available
        """
        available = self.get_available_taxonomies()
        is_valid = taxonomy_name in available

        if not is_valid:
            logger.warning(f"Taxonomy '{taxonomy_name}' not found. Available: {available}")

        return is_valid

    def load_mapping_results(self, results_dir: str) -> Optional[pd.DataFrame]:
        """
        Load mapping results from a directory.

        Args:
            results_dir: Directory containing mapping results

        Returns:
            DataFrame with mapping results, or None if not found
        """
        results_path = Path(results_dir)

        # Look for CSV results file
        csv_files = list(results_path.glob("*.csv"))
        if not csv_files:
            logger.error(f"No CSV results found in {results_path}")
            return None

        # Use the first CSV file found
        csv_path = csv_files[0]
        logger.info(f"Loading mapping results from {csv_path}")

        try:
            results = pd.read_csv(csv_path)
            logger.info(f"Loaded {len(results)} cell mappings")
            return results
        except Exception as e:
            logger.error(f"Failed to load results from {csv_path}: {e}")
            return None

    def get_mapping_summary(self, results_df: pd.DataFrame) -> Dict[str, Any]:
        """
        Generate summary statistics from mapping results.

        Args:
            results_df: DataFrame with mapping results

        Returns:
            Dictionary with summary statistics
        """
        if results_df is None or len(results_df) == 0:
            return {'error': 'No results to summarize'}

        summary = {
            'total_cells': len(results_df),
            'taxonomy_levels': []
        }

        # Analyze each taxonomy level
        for level in ['class', 'subclass', 'supertype', 'cluster']:
            label_col = f'{level}_label'
            bootstrap_col = f'{level}_bootstrapping_probability'

            if label_col in results_df.columns and bootstrap_col in results_df.columns:
                level_summary = {
                    'level': level,
                    'unique_labels': results_df[label_col].nunique(),
                    'mean_bootstrap_score': results_df[bootstrap_col].mean(),
                    'min_bootstrap_score': results_df[bootstrap_col].min(),
                    'cells_above_threshold': (results_df[bootstrap_col] >= self.config.processing.bootstrap_threshold).sum()
                }
                summary['taxonomy_levels'].append(level_summary)

        return summary