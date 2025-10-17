"""
Visualization module for MapMyCells analysis results.
Creates multi-level heatmaps showing F1, precision, and recall metrics.
"""

import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any, Union
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import seaborn as sns
from matplotlib.figure import Figure
from matplotlib.axes import Axes

from .config import Config


logger = logging.getLogger(__name__)


class VisualizationEngine:
    """
    Visualization engine for MapMyCells analysis results.

    Features:
    - Multi-level heatmaps matching Figure 2 from the original analysis
    - Configurable color schemes and formatting
    - Support for F1, precision, and recall metrics
    - Export to multiple formats (PNG, PDF, SVG)
    """

    def __init__(self, config: Config):
        """Initialize visualization engine with configuration."""
        self.config = config
        self.setup_logging()
        self.setup_plotting()

    def setup_logging(self) -> None:
        """Setup logging configuration."""
        logging.basicConfig(
            level=getattr(logging, self.config.advanced.log_level),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )

    def setup_plotting(self) -> None:
        """Setup matplotlib and seaborn plotting parameters."""
        # Set style for publication-quality figures
        sns.set_style("whitegrid")
        plt.rcParams.update({
            'font.size': 10,
            'axes.titlesize': 12,
            'axes.labelsize': 10,
            'xtick.labelsize': 9,
            'ytick.labelsize': 9,
            'legend.fontsize': 9,
            'figure.titlesize': 14,
            'figure.dpi': 150,
            'savefig.dpi': 300,
            'savefig.bbox': 'tight'
        })

    def create_heatmap_data(self, metrics_summary: pd.DataFrame, metric: str = 'f1_score') -> pd.DataFrame:
        """
        Create data matrix for heatmap visualization.

        Args:
            metrics_summary: Summary metrics DataFrame
            metric: Metric to visualize ('f1_score', 'group_purity', 'target_purity')

        Returns:
            DataFrame formatted for heatmap with annotations as rows and levels as columns
        """
        if metrics_summary.empty:
            logger.warning("Empty metrics summary provided")
            return pd.DataFrame()

        # Validate metric column exists
        if metric not in metrics_summary.columns:
            available_metrics = [col for col in metrics_summary.columns if 'purity' in col or 'f1' in col]
            raise ValueError(f"Metric '{metric}' not found. Available metrics: {available_metrics}")

        # Pivot to create matrix format
        try:
            heatmap_data = metrics_summary.pivot(
                index='annotation_value',
                columns='level',
                values=metric
            )

            # Ensure consistent column order matching taxonomy hierarchy
            level_order = ['class', 'subclass', 'supertype', 'cluster']
            available_levels = [level for level in level_order if level in heatmap_data.columns]
            heatmap_data = heatmap_data[available_levels]

            logger.info(f"Created heatmap data: {heatmap_data.shape[0]} annotations × {heatmap_data.shape[1]} levels")
            return heatmap_data

        except Exception as e:
            logger.error(f"Failed to create heatmap data: {e}")
            return pd.DataFrame()

    def plot_single_metric_heatmap(
        self,
        metrics_summary: pd.DataFrame,
        metric: str = 'f1_score',
        title: Optional[str] = None,
        figsize: Tuple[int, int] = (10, 6),
        cmap: str = 'RdYlBu_r',
        vmin: float = 0.0,
        vmax: float = 1.0
    ) -> Tuple[Figure, Axes]:
        """
        Create a heatmap for a single metric.

        Args:
            metrics_summary: Summary metrics DataFrame
            metric: Metric to visualize
            title: Plot title (auto-generated if None)
            figsize: Figure size (width, height)
            cmap: Colormap name
            vmin: Minimum value for color scale
            vmax: Maximum value for color scale

        Returns:
            Tuple of (figure, axes)
        """
        # Create heatmap data
        heatmap_data = self.create_heatmap_data(metrics_summary, metric)

        if heatmap_data.empty:
            raise ValueError("Cannot create heatmap from empty data")

        # Create figure
        fig, ax = plt.subplots(figsize=figsize)

        # Create heatmap
        sns.heatmap(
            heatmap_data,
            annot=True,
            fmt='.3f',
            cmap=cmap,
            vmin=vmin,
            vmax=vmax,
            cbar_kws={'label': metric.replace('_', ' ').title()},
            ax=ax
        )

        # Formatting
        if title is None:
            title = f"{metric.replace('_', ' ').title()} by Annotation and Taxonomy Level"

        ax.set_title(title)
        ax.set_xlabel('Taxonomy Level')
        ax.set_ylabel('Annotation Value')

        # Rotate x-axis labels for better readability
        plt.setp(ax.get_xticklabels(), rotation=45, ha='right')
        plt.setp(ax.get_yticklabels(), rotation=0)

        plt.tight_layout()

        return fig, ax

    def plot_multi_metric_heatmap(
        self,
        metrics_summary: pd.DataFrame,
        metrics: List[str] = ['f1_score', 'group_purity', 'target_purity'],
        figsize: Tuple[int, int] = (15, 6),
        cmap: str = 'RdYlBu_r'
    ) -> Tuple[Figure, List[Axes]]:
        """
        Create side-by-side heatmaps for multiple metrics.

        Args:
            metrics_summary: Summary metrics DataFrame
            metrics: List of metrics to visualize
            figsize: Figure size (width, height)
            cmap: Colormap name

        Returns:
            Tuple of (figure, list_of_axes)
        """
        n_metrics = len(metrics)
        fig, axes = plt.subplots(1, n_metrics, figsize=figsize, sharey=True)

        if n_metrics == 1:
            axes = [axes]

        for i, metric in enumerate(metrics):
            # Create heatmap data
            heatmap_data = self.create_heatmap_data(metrics_summary, metric)

            if heatmap_data.empty:
                logger.warning(f"No data available for metric: {metric}")
                continue

            # Create heatmap
            sns.heatmap(
                heatmap_data,
                annot=True,
                fmt='.3f',
                cmap=cmap,
                vmin=0.0,
                vmax=1.0,
                cbar_kws={'label': metric.replace('_', ' ').title()},
                ax=axes[i]
            )

            # Formatting
            axes[i].set_title(metric.replace('_', ' ').title())
            axes[i].set_xlabel('Taxonomy Level')

            if i == 0:
                axes[i].set_ylabel('Annotation Value')
            else:
                axes[i].set_ylabel('')

            # Rotate labels
            plt.setp(axes[i].get_xticklabels(), rotation=45, ha='right')
            plt.setp(axes[i].get_yticklabels(), rotation=0)

        plt.tight_layout()
        return fig, axes

    def plot_combined_heatmap(
        self,
        metrics_summary: pd.DataFrame,
        primary_metric: str = 'f1_score',
        figsize: Tuple[int, int] = (12, 8),
        cmap: str = 'RdYlBu_r'
    ) -> Tuple[Figure, Axes]:
        """
        Create a combined heatmap showing primary metric with additional annotations.

        This replicates the style from Figure 2 of the original analysis.

        Args:
            metrics_summary: Summary metrics DataFrame
            primary_metric: Primary metric for color coding
            figsize: Figure size (width, height)
            cmap: Colormap name

        Returns:
            Tuple of (figure, axes)
        """
        # Create heatmap data for primary metric
        heatmap_data = self.create_heatmap_data(metrics_summary, primary_metric)

        if heatmap_data.empty:
            raise ValueError("Cannot create combined heatmap from empty data")

        # Create figure
        fig, ax = plt.subplots(figsize=figsize)

        # Create base heatmap
        sns.heatmap(
            heatmap_data,
            annot=False,  # We'll add custom annotations
            cmap=cmap,
            vmin=0.0,
            vmax=1.0,
            cbar_kws={'label': primary_metric.replace('_', ' ').title()},
            ax=ax
        )

        # Add custom annotations with F1 scores
        for i, annotation in enumerate(heatmap_data.index):
            for j, level in enumerate(heatmap_data.columns):
                value = heatmap_data.iloc[i, j]
                if not pd.isna(value):
                    # Add F1 score as main text
                    ax.text(j + 0.5, i + 0.5, f'{value:.3f}',
                           ha='center', va='center', fontweight='bold', fontsize=10)

                    # Add cell count as smaller text (if available)
                    cell_count_data = self.create_heatmap_data(metrics_summary, 'n_cells')
                    if not cell_count_data.empty and annotation in cell_count_data.index and level in cell_count_data.columns:
                        n_cells = cell_count_data.loc[annotation, level]
                        if not pd.isna(n_cells):
                            ax.text(j + 0.5, i + 0.7, f'n={int(n_cells)}',
                                   ha='center', va='center', fontsize=8, alpha=0.7)

        # Formatting
        ax.set_title(f'Multi-level Taxonomy Analysis\n{primary_metric.replace("_", " ").title()} Scores')
        ax.set_xlabel('Taxonomy Level')
        ax.set_ylabel('Annotation Value')

        # Rotate labels
        plt.setp(ax.get_xticklabels(), rotation=45, ha='right')
        plt.setp(ax.get_yticklabels(), rotation=0)

        plt.tight_layout()
        return fig, ax

    def plot_cell_loss_summary(self, cell_loss_summary: List[Dict[str, Any]], figsize: Tuple[int, int] = (10, 6)) -> Tuple[Figure, Axes]:
        """
        Create visualization of cell loss through bootstrap filtering.

        Args:
            cell_loss_summary: List of cell loss report dictionaries
            figsize: Figure size (width, height)

        Returns:
            Tuple of (figure, axes)
        """
        if not cell_loss_summary:
            raise ValueError("No cell loss data provided")

        # Convert to DataFrame
        loss_df = pd.DataFrame(cell_loss_summary)

        # Create figure
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=figsize)

        # Plot 1: Absolute cell counts
        x_pos = np.arange(len(loss_df))
        width = 0.35

        ax1.bar(x_pos - width/2, loss_df['original_count'], width, label='Original', alpha=0.8)
        ax1.bar(x_pos + width/2, loss_df['filtered_count'], width, label='After Filtering', alpha=0.8)

        ax1.set_xlabel('Annotation Value')
        ax1.set_ylabel('Cell Count')
        ax1.set_title('Cell Counts Before and After Bootstrap Filtering')
        ax1.set_xticks(x_pos)
        ax1.set_xticklabels(loss_df['annotation_value'], rotation=45, ha='right')
        ax1.legend()

        # Plot 2: Percentage retained
        colors = ['red' if pct < 70 else 'orange' if pct < 90 else 'green' for pct in loss_df['percent_retained']]

        bars = ax2.bar(x_pos, loss_df['percent_retained'], color=colors, alpha=0.7)
        ax2.axhline(y=80, color='red', linestyle='--', alpha=0.5, label='80% threshold')

        ax2.set_xlabel('Annotation Value')
        ax2.set_ylabel('Percentage Retained (%)')
        ax2.set_title('Cell Retention Rates')
        ax2.set_xticks(x_pos)
        ax2.set_xticklabels(loss_df['annotation_value'], rotation=45, ha='right')
        ax2.set_ylim(0, 100)

        # Add percentage labels on bars
        for bar, pct in zip(bars, loss_df['percent_retained']):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height + 1,
                    f'{pct:.1f}%', ha='center', va='bottom', fontsize=9)

        plt.tight_layout()
        return fig, (ax1, ax2)

    def save_figure(self, fig: Figure, output_path: str, formats: Optional[List[str]] = None) -> List[str]:
        """
        Save figure to multiple formats.

        Args:
            fig: Matplotlib figure
            output_path: Base output path (without extension)
            formats: List of formats to save (uses config default if None)

        Returns:
            List of saved file paths
        """
        if formats is None:
            formats = self.config.output.formats

        output_base = Path(output_path)
        output_base.parent.mkdir(parents=True, exist_ok=True)

        saved_files = []

        for fmt in formats:
            try:
                file_path = output_base.with_suffix(f'.{fmt}')
                fig.savefig(file_path, format=fmt, bbox_inches='tight', dpi=300)
                saved_files.append(str(file_path))
                logger.info(f"Saved figure to {file_path}")
            except Exception as e:
                logger.error(f"Failed to save figure in {fmt} format: {e}")

        return saved_files

    def create_summary_report(
        self,
        processed_results: Dict[str, Any],
        output_dir: str
    ) -> Dict[str, List[str]]:
        """
        Create comprehensive visualization report.

        Args:
            processed_results: Results from ResultsProcessor.combine_annotation_results
            output_dir: Output directory for plots

        Returns:
            Dictionary mapping plot types to saved file paths
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        saved_plots = {}

        metrics_summary = processed_results.get('metrics_summary')
        cell_loss_summary = processed_results.get('cell_loss_summary')

        # Create F1 score heatmap (main result)
        if metrics_summary is not None and not metrics_summary.empty:
            try:
                fig, ax = self.plot_combined_heatmap(metrics_summary, 'f1_score')
                f1_files = self.save_figure(fig, str(output_path / "f1_heatmap"))
                saved_plots['f1_heatmap'] = f1_files
                plt.close(fig)
            except Exception as e:
                logger.error(f"Failed to create F1 heatmap: {e}")

            # Create multi-metric comparison
            try:
                fig, axes = self.plot_multi_metric_heatmap(metrics_summary)
                multi_files = self.save_figure(fig, str(output_path / "multi_metric_heatmap"))
                saved_plots['multi_metric_heatmap'] = multi_files
                plt.close(fig)
            except Exception as e:
                logger.error(f"Failed to create multi-metric heatmap: {e}")

        # Create cell loss visualization
        if cell_loss_summary:
            try:
                fig, axes = self.plot_cell_loss_summary(cell_loss_summary)
                loss_files = self.save_figure(fig, str(output_path / "cell_loss_summary"))
                saved_plots['cell_loss_summary'] = loss_files
                plt.close(fig)
            except Exception as e:
                logger.error(f"Failed to create cell loss plot: {e}")

        logger.info(f"Created {len(saved_plots)} visualization types")
        return saved_plots