"""
Results processing module for MapMyCells analysis.
Handles merging results with original annotations, calculating metrics, and cell loss reporting.
"""

import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any
import warnings

import numpy as np
import pandas as pd

from .config import Config


logger = logging.getLogger(__name__)


class CellLossReport:
    """Container for cell loss statistics."""

    def __init__(self, annotation_value: str, original_count: int, filtered_count: int, threshold: float):
        self.annotation_value = annotation_value
        self.original_count = original_count
        self.filtered_count = filtered_count
        self.threshold = threshold

    @property
    def cells_lost(self) -> int:
        """Number of cells lost through filtering."""
        return self.original_count - self.filtered_count

    @property
    def percent_lost(self) -> float:
        """Percentage of cells lost through filtering."""
        if self.original_count == 0:
            return 0.0
        return (self.cells_lost / self.original_count) * 100

    @property
    def percent_retained(self) -> float:
        """Percentage of cells retained after filtering."""
        return 100.0 - self.percent_lost

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for reporting."""
        return {
            'annotation_value': self.annotation_value,
            'original_count': self.original_count,
            'filtered_count': self.filtered_count,
            'cells_lost': self.cells_lost,
            'percent_lost': self.percent_lost,
            'percent_retained': self.percent_retained,
            'threshold': self.threshold
        }


class ResultsProcessor:
    """
    Processor for MapMyCells results with metrics calculation.

    Features:
    - Merge MapMyCells output with original annotations
    - Bootstrap confidence filtering with loss reporting
    - Calculate precision, recall, and F1 metrics at multiple taxonomy levels
    - Generate summary statistics and reports
    """

    def __init__(self, config: Config):
        """Initialize processor with configuration."""
        self.config = config
        self.setup_logging()

    def setup_logging(self) -> None:
        """Setup logging configuration."""
        logging.basicConfig(
            level=getattr(logging, self.config.advanced.log_level),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )

    def load_mapping_results(self, results_path: str) -> pd.DataFrame:
        """
        Load MapMyCells results from CSV file.

        Args:
            results_path: Path to CSV results file

        Returns:
            DataFrame with mapping results
        """
        results_path = Path(results_path)
        if not results_path.exists():
            raise FileNotFoundError(f"Results file not found: {results_path}")

        logger.info(f"Loading mapping results from {results_path}")

        try:
            results = pd.read_csv(results_path)
            logger.info(f"Loaded {len(results)} cell mappings")

            # Validate required columns
            self._validate_results_format(results)

            return results
        except Exception as e:
            logger.error(f"Failed to load results: {e}")
            raise

    def _validate_results_format(self, results: pd.DataFrame) -> None:
        """
        Validate that results DataFrame has expected MapMyCells format.

        Args:
            results: Results DataFrame to validate
        """
        required_base_cols = ['cell_id']
        taxonomy_levels = ['class', 'subclass', 'supertype', 'cluster']

        # Check for cell_id column
        if 'cell_id' not in results.columns:
            raise ValueError("Results must contain 'cell_id' column")

        # Check for taxonomy level columns
        for level in taxonomy_levels:
            label_col = f'{level}_label'
            bootstrap_col = f'{level}_bootstrapping_probability'

            if label_col not in results.columns:
                logger.warning(f"Missing expected column: {label_col}")
            if bootstrap_col not in results.columns:
                logger.warning(f"Missing expected column: {bootstrap_col}")

        logger.info("Results format validation completed")

    def merge_with_annotations(self, results: pd.DataFrame, annotation_value: str) -> pd.DataFrame:
        """
        Merge MapMyCells results with original annotation information.

        Args:
            results: MapMyCells results DataFrame
            annotation_value: Original annotation value for these cells

        Returns:
            Merged DataFrame with original annotations
        """
        logger.info(f"Merging results with annotation '{annotation_value}'")

        # Add original annotation column
        annotation_col = self.config.input.annotation_column
        results[f'original_{annotation_col}'] = annotation_value

        logger.info(f"Added original annotation column: original_{annotation_col}")

        return results

    def apply_bootstrap_filtering(self, results: pd.DataFrame, annotation_value: str) -> Tuple[pd.DataFrame, CellLossReport]:
        """
        Apply bootstrap confidence filtering and generate loss report.

        Args:
            results: Results DataFrame
            annotation_value: Annotation value for reporting

        Returns:
            Tuple of (filtered_results, cell_loss_report)
        """
        threshold = self.config.processing.bootstrap_threshold
        original_count = len(results)

        logger.info(f"Applying bootstrap filtering with threshold {threshold}")

        # Find taxonomy levels and apply filtering
        taxonomy_levels = ['class', 'subclass', 'supertype', 'cluster']
        filtered_results = results.copy()

        for level in taxonomy_levels:
            bootstrap_col = f'{level}_bootstrapping_probability'

            if bootstrap_col in filtered_results.columns:
                level_mask = filtered_results[bootstrap_col] >= threshold
                cells_above_threshold = level_mask.sum()
                cells_below_threshold = (~level_mask).sum()

                logger.info(f"{level}: {cells_above_threshold} cells above threshold, "
                           f"{cells_below_threshold} cells below threshold")

                # For now, we apply the filter at the most specific level (cluster)
                # This matches the original notebook approach
                if level == 'cluster':
                    filtered_results = filtered_results[level_mask].copy()

        filtered_count = len(filtered_results)

        # Generate cell loss report
        loss_report = CellLossReport(
            annotation_value=annotation_value,
            original_count=original_count,
            filtered_count=filtered_count,
            threshold=threshold
        )

        logger.info(f"Filtering complete: {original_count} -> {filtered_count} cells "
                   f"({loss_report.percent_lost:.1f}% lost)")

        return filtered_results, loss_report

    def calculate_purity_metrics(self, results: pd.DataFrame, annotation_value: str) -> Dict[str, Dict[str, float]]:
        """
        Calculate group purity (precision), target purity (recall), and F1 metrics.

        Following the original notebook methodology:
        - Group purity = fraction of cells in annotation group that map to specific target
        - Target purity = fraction of cells in target that come from annotation group
        - F1 = harmonic mean of group and target purity

        Args:
            results: Filtered results DataFrame
            annotation_value: Original annotation value

        Returns:
            Dictionary with metrics for each taxonomy level
        """
        logger.info(f"Calculating purity metrics for {annotation_value}")

        annotation_col = f'original_{self.config.input.annotation_column}'
        if annotation_col not in results.columns:
            raise ValueError(f"Original annotation column not found: {annotation_col}")

        taxonomy_levels = ['class', 'subclass', 'supertype', 'cluster']
        metrics = {}

        for level in taxonomy_levels:
            label_col = f'{level}_label'
            bootstrap_col = f'{level}_bootstrapping_probability'

            if label_col not in results.columns:
                logger.warning(f"Skipping {level}: missing {label_col}")
                continue

            level_metrics = self._calculate_level_metrics(
                results, annotation_value, annotation_col, label_col, level
            )

            if level_metrics:
                metrics[level] = level_metrics

        logger.info(f"Calculated metrics for {len(metrics)} taxonomy levels")
        return metrics

    def _calculate_level_metrics(
        self,
        results: pd.DataFrame,
        annotation_value: str,
        annotation_col: str,
        label_col: str,
        level: str
    ) -> Optional[Dict[str, float]]:
        """
        Calculate metrics for a single taxonomy level.

        Args:
            results: Results DataFrame
            annotation_value: Original annotation value
            annotation_col: Original annotation column name
            label_col: Target label column name
            level: Taxonomy level name

        Returns:
            Dictionary with metrics or None if calculation fails
        """
        try:
            # Filter to cells from this annotation group
            group_cells = results[results[annotation_col] == annotation_value]
            n_group_cells = len(group_cells)

            if n_group_cells == 0:
                logger.warning(f"No cells found for annotation '{annotation_value}' at {level}")
                return None

            # Find the best target (most common mapping for this group)
            target_counts = group_cells[label_col].value_counts()
            if len(target_counts) == 0:
                logger.warning(f"No target mappings found for '{annotation_value}' at {level}")
                return None

            best_target = target_counts.index[0]
            n_group_to_target = target_counts.iloc[0]

            # Calculate group purity (precision)
            group_purity = n_group_to_target / n_group_cells

            # Calculate target purity (recall)
            target_cells = results[results[label_col] == best_target]
            n_target_cells = len(target_cells)
            n_target_from_group = len(target_cells[target_cells[annotation_col] == annotation_value])

            if n_target_cells == 0:
                target_purity = 0.0
            else:
                target_purity = n_target_from_group / n_target_cells

            # Calculate F1 score
            if group_purity + target_purity == 0:
                f1_score = 0.0
            else:
                f1_score = 2 * (group_purity * target_purity) / (group_purity + target_purity)

            # Calculate median bootstrap score for this mapping
            group_to_target_cells = group_cells[group_cells[label_col] == best_target]
            bootstrap_col = f'{level}_bootstrapping_probability'

            if bootstrap_col in group_to_target_cells.columns:
                median_boot = group_to_target_cells[bootstrap_col].median()
            else:
                median_boot = np.nan

            return {
                'best_target': best_target,
                'group_purity': group_purity,
                'target_purity': target_purity,
                'f1_score': f1_score,
                'n_cells': n_group_to_target,
                'median_boot': median_boot
            }

        except Exception as e:
            logger.error(f"Error calculating metrics for {level}: {e}")
            return None

    def process_annotation_results(self, results_path: str, annotation_value: str) -> Dict[str, Any]:
        """
        Process results for a single annotation through the full pipeline.

        Args:
            results_path: Path to MapMyCells results CSV
            annotation_value: Original annotation value

        Returns:
            Dictionary with processed results and metrics
        """
        logger.info(f"Processing results for annotation '{annotation_value}'")

        # Load results
        results = self.load_mapping_results(results_path)

        # Merge with annotations
        merged_results = self.merge_with_annotations(results, annotation_value)

        # Apply filtering and get loss report
        filtered_results, loss_report = self.apply_bootstrap_filtering(merged_results, annotation_value)

        # Calculate metrics
        metrics = self.calculate_purity_metrics(filtered_results, annotation_value)

        return {
            'annotation_value': annotation_value,
            'original_results': merged_results,
            'filtered_results': filtered_results,
            'cell_loss_report': loss_report,
            'metrics': metrics,
            'n_cells_original': len(merged_results),
            'n_cells_filtered': len(filtered_results)
        }

    def combine_annotation_results(self, annotation_results: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """
        Combine results from multiple annotations into summary format.

        Args:
            annotation_results: Dictionary mapping annotation values to their results

        Returns:
            Combined results with summary statistics
        """
        logger.info(f"Combining results from {len(annotation_results)} annotations")

        # Combine all filtered results
        all_filtered_results = []
        all_loss_reports = []
        all_metrics = {}

        for annotation_value, result in annotation_results.items():
            if result and 'filtered_results' in result:
                all_filtered_results.append(result['filtered_results'])
                all_loss_reports.append(result['cell_loss_report'])

                # Collect metrics
                if 'metrics' in result:
                    all_metrics[annotation_value] = result['metrics']

        # Combine DataFrames
        if all_filtered_results:
            combined_results = pd.concat(all_filtered_results, ignore_index=True)
        else:
            combined_results = pd.DataFrame()

        # Create summary metrics table (matching original notebook format)
        metrics_summary = self._create_metrics_summary(all_metrics)

        # Create cell loss summary
        loss_summary = [report.to_dict() for report in all_loss_reports]

        return {
            'combined_results': combined_results,
            'metrics_summary': metrics_summary,
            'cell_loss_summary': loss_summary,
            'annotation_results': annotation_results,
            'total_cells_processed': len(combined_results)
        }

    def _create_metrics_summary(self, all_metrics: Dict[str, Dict[str, Dict[str, float]]]) -> pd.DataFrame:
        """
        Create summary metrics table in format matching original notebooks.

        Args:
            all_metrics: Nested dictionary with metrics for each annotation and level

        Returns:
            DataFrame with summary metrics
        """
        summary_rows = []

        for annotation_value, annotation_metrics in all_metrics.items():
            for level, level_metrics in annotation_metrics.items():
                row = {
                    'annotation_value': annotation_value,
                    'level': level,
                    'best_target': level_metrics.get('best_target', ''),
                    'group_purity': level_metrics.get('group_purity', np.nan),
                    'target_purity': level_metrics.get('target_purity', np.nan),
                    'f1_score': level_metrics.get('f1_score', np.nan),
                    'n_cells': level_metrics.get('n_cells', 0),
                    'median_boot': level_metrics.get('median_boot', np.nan)
                }
                summary_rows.append(row)

        if summary_rows:
            summary_df = pd.DataFrame(summary_rows)
            # Sort by annotation and level for consistency
            level_order = ['class', 'subclass', 'supertype', 'cluster']
            summary_df['level_order'] = summary_df['level'].map({level: i for i, level in enumerate(level_order)})
            summary_df = summary_df.sort_values(['annotation_value', 'level_order']).drop('level_order', axis=1)
        else:
            summary_df = pd.DataFrame()

        return summary_df

    def save_results(self, processed_results: Dict[str, Any], output_dir: str) -> Dict[str, str]:
        """
        Save processed results to files.

        Args:
            processed_results: Results from combine_annotation_results
            output_dir: Output directory

        Returns:
            Dictionary mapping result types to saved file paths
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        saved_files = {}

        # Save combined results
        if 'combined_results' in processed_results and not processed_results['combined_results'].empty:
            combined_path = output_path / "combined_mapping_results.csv"
            processed_results['combined_results'].to_csv(combined_path, index=False)
            saved_files['combined_results'] = str(combined_path)
            logger.info(f"Saved combined results to {combined_path}")

        # Save metrics summary
        if 'metrics_summary' in processed_results and not processed_results['metrics_summary'].empty:
            metrics_path = output_path / "metrics_summary.csv"
            processed_results['metrics_summary'].to_csv(metrics_path, index=False)
            saved_files['metrics_summary'] = str(metrics_path)
            logger.info(f"Saved metrics summary to {metrics_path}")

        # Save cell loss report
        if 'cell_loss_summary' in processed_results:
            loss_df = pd.DataFrame(processed_results['cell_loss_summary'])
            loss_path = output_path / "cell_loss_report.csv"
            loss_df.to_csv(loss_path, index=False)
            saved_files['cell_loss_report'] = str(loss_path)
            logger.info(f"Saved cell loss report to {loss_path}")

        return saved_files