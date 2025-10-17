"""
Data preprocessing module for MapMyCells analysis.
Handles h5ad loading in backed mode, cell subset extraction, and format conversion.
"""

import os
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Union
import warnings

import numpy as np
import pandas as pd
import anndata as ad
import scipy.sparse as sp

from .config import Config


logger = logging.getLogger(__name__)


class DataPreprocessor:
    """
    Preprocessor for h5ad data to prepare for MapMyCells analysis.

    Features:
    - Memory-efficient backed mode loading
    - Cell subset extraction based on annotations
    - Chunking for large datasets
    - MapMyCells-compatible format conversion
    """

    def __init__(self, config: Config):
        """Initialize preprocessor with configuration."""
        self.config = config
        self.setup_logging()

    def setup_logging(self) -> None:
        """Setup logging configuration."""
        logging.basicConfig(
            level=getattr(logging, self.config.advanced.log_level),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )

    def load_data(self) -> ad.AnnData:
        """
        Load h5ad file in backed mode if configured.

        Returns:
            AnnData object (backed or in-memory)
        """
        h5ad_path = Path(self.config.input.h5ad_path)
        logger.info(f"Loading data from {h5ad_path}")

        if self.config.input.backed_mode:
            logger.info("Loading in backed mode for memory efficiency")
            try:
                adata = ad.read_h5ad(h5ad_path, backed='r')
                logger.info(f"Loaded {adata.n_obs} cells, {adata.n_vars} genes in backed mode")
            except Exception as e:
                logger.warning(f"Failed to load in backed mode: {e}")
                logger.info("Falling back to in-memory loading")
                adata = ad.read_h5ad(h5ad_path)
        else:
            adata = ad.read_h5ad(h5ad_path)
            logger.info(f"Loaded {adata.n_obs} cells, {adata.n_vars} genes in memory")

        return adata

    def get_available_annotations(self, adata: ad.AnnData) -> List[str]:
        """Get available annotation values in the specified column."""
        annotation_col = self.config.input.annotation_column

        if annotation_col not in adata.obs.columns:
            raise KeyError(f"Annotation column '{annotation_col}' not found in obs. "
                          f"Available columns: {list(adata.obs.columns)}")

        unique_annotations = adata.obs[annotation_col].unique()
        logger.info(f"Found {len(unique_annotations)} unique annotations in '{annotation_col}': {unique_annotations}")

        return sorted(unique_annotations)

    def extract_subset(self, adata: ad.AnnData, annotation_value: str) -> ad.AnnData:
        """
        Extract subset of cells with specific annotation value.

        Args:
            adata: Input AnnData object
            annotation_value: Value to filter by

        Returns:
            Subset AnnData object
        """
        annotation_col = self.config.input.annotation_column

        # Create boolean mask
        mask = adata.obs[annotation_col] == annotation_value
        n_cells = mask.sum()

        if n_cells == 0:
            raise ValueError(f"No cells found with annotation '{annotation_value}' in column '{annotation_col}'")

        logger.info(f"Extracting {n_cells} cells with annotation '{annotation_value}'")

        # Extract subset
        # Note: For backed mode, we need to be careful about modifications
        if adata.isbacked:
            # For backed mode, we can't modify obs directly, so we create a copy
            subset = adata[mask].copy()
        else:
            subset = adata[mask].copy()

        return subset

    def prepare_for_mapmycells(self, adata: ad.AnnData, annotation_value: str) -> ad.AnnData:
        """
        Prepare AnnData object for MapMyCells submission.

        Following the preprocessing approach from the original notebooks:
        - Use raw counts if available
        - Ensure sparse CSR format
        - Clean metadata to minimal required fields

        Args:
            adata: Input AnnData object
            annotation_value: Annotation value (for logging)

        Returns:
            Cleaned AnnData object ready for MapMyCells
        """
        logger.info(f"Preparing {annotation_value} data for MapMyCells")

        # Create a copy to avoid modifying original
        export_adata = adata.copy()

        # Use raw counts if available
        if export_adata.raw is not None:
            logger.info("Using raw counts from .raw")
            export_adata.X = export_adata.raw.X.copy()
            # Clear raw to save memory
            export_adata.raw = None

        # Ensure sparse CSR format for MapMyCells
        if not sp.issparse(export_adata.X):
            logger.info("Converting to sparse CSR matrix")
            export_adata.X = sp.csr_matrix(export_adata.X)
        elif not isinstance(export_adata.X, sp.csr_matrix):
            logger.info("Converting sparse matrix to CSR format")
            export_adata.X = export_adata.X.tocsr()

        # Verify counts are integers (required by MapMyCells)
        if sp.issparse(export_adata.X):
            X_sample = export_adata.X[:5, :5].toarray()
        else:
            X_sample = export_adata.X[:5, :5]

        if not np.allclose(X_sample, np.round(X_sample)):
            logger.warning("Expression data does not appear to be raw counts - MapMyCells expects count data")

        # Clean obs - keep only essential columns
        essential_obs_cols = ["cell_id"]
        if "cell_id" not in export_adata.obs.columns:
            export_adata.obs["cell_id"] = export_adata.obs_names

        # Keep original annotation for later merging
        original_col = self.config.input.annotation_column
        if original_col not in essential_obs_cols:
            essential_obs_cols.append(original_col)

        # Filter to essential columns, keeping others if they exist
        available_cols = [col for col in essential_obs_cols if col in export_adata.obs.columns]
        export_adata.obs = export_adata.obs[available_cols]

        # Clean var - keep only essential columns
        essential_var_cols = ["gene_id"]
        if "gene_id" not in export_adata.var.columns:
            if "features" in export_adata.var.columns:
                export_adata.var["gene_id"] = export_adata.var["features"].astype(str)
            else:
                export_adata.var["gene_id"] = export_adata.var_names

        available_var_cols = [col for col in essential_var_cols if col in export_adata.var.columns]
        export_adata.var = export_adata.var[available_var_cols]

        # Remove any _index columns that might cause issues
        for df_name in ["obs", "var"]:
            df = getattr(export_adata, df_name)
            if "_index" in df.columns:
                logger.info(f"Removing _index column from {df_name}")
                setattr(export_adata, df_name, df.drop(columns=["_index"]))

        logger.info(f"Prepared data: {export_adata.n_obs} cells, {export_adata.n_vars} genes")
        return export_adata

    def check_file_size(self, adata: ad.AnnData) -> Tuple[float, bool]:
        """
        Estimate file size and check if chunking is needed.

        Args:
            adata: AnnData object

        Returns:
            Tuple of (estimated_size_gb, needs_chunking)
        """
        # Rough estimation based on number of cells and genes
        # Assuming ~4 bytes per float64 value, with sparsity
        n_cells, n_genes = adata.shape

        # Estimate sparsity from a sample if possible
        if hasattr(adata, 'X') and adata.X is not None:
            if sp.issparse(adata.X):
                # Sample sparsity from a subset
                sample_size = min(1000, n_cells)
                sample_X = adata.X[:sample_size]
                sparsity = 1 - (sample_X.nnz / (sample_X.shape[0] * sample_X.shape[1]))
            else:
                # For dense arrays, estimate sparsity as 0.9 (typical for scRNA-seq)
                sparsity = 0.9
        else:
            sparsity = 0.9  # Conservative estimate

        # Estimate size: cells * genes * bytes_per_value * (1 - sparsity) + metadata overhead
        estimated_size_bytes = n_cells * n_genes * 4 * (1 - sparsity) + n_cells * 100  # 100 bytes per cell for metadata
        estimated_size_gb = estimated_size_bytes / (1024**3)

        needs_chunking = estimated_size_gb > self.config.processing.max_file_size_gb

        logger.info(f"Estimated file size: {estimated_size_gb:.2f} GB")
        if needs_chunking:
            logger.info(f"File size exceeds limit ({self.config.processing.max_file_size_gb} GB), chunking required")

        return estimated_size_gb, needs_chunking

    def create_chunks(self, adata: ad.AnnData) -> List[ad.AnnData]:
        """
        Split AnnData into chunks based on chunk_size configuration.

        Args:
            adata: Input AnnData object

        Returns:
            List of AnnData chunks
        """
        n_cells = adata.n_obs
        chunk_size = self.config.processing.chunk_size
        n_chunks = (n_cells + chunk_size - 1) // chunk_size  # Ceiling division

        logger.info(f"Creating {n_chunks} chunks from {n_cells} cells (chunk size: {chunk_size})")

        chunks = []
        for i in range(n_chunks):
            start_idx = i * chunk_size
            end_idx = min((i + 1) * chunk_size, n_cells)

            logger.info(f"Creating chunk {i+1}/{n_chunks}: cells {start_idx}-{end_idx-1}")

            if adata.isbacked:
                chunk = adata[start_idx:end_idx].copy()
            else:
                chunk = adata[start_idx:end_idx].copy()

            chunks.append(chunk)

        return chunks

    def save_for_mapmycells(self, adata: ad.AnnData, output_path: str, annotation_value: str) -> str:
        """
        Save AnnData in format suitable for MapMyCells.

        Args:
            adata: Prepared AnnData object
            output_path: Base output path
            annotation_value: Annotation value (for filename)

        Returns:
            Path to saved file
        """
        output_dir = Path(output_path)
        output_dir.mkdir(parents=True, exist_ok=True)

        filename = f"{annotation_value}_for_MapMyCells.h5ad"
        full_path = output_dir / filename

        logger.info(f"Saving to {full_path}")
        adata.write_h5ad(full_path, compression="gzip")

        # Verify the saved file
        try:
            test_load = ad.read_h5ad(full_path)
            logger.info(f"Successfully saved and verified: {test_load.n_obs} cells, {test_load.n_vars} genes")
            del test_load  # Free memory
        except Exception as e:
            logger.error(f"Error verifying saved file: {e}")
            raise

        return str(full_path)

    def process_annotation(self, annotation_value: str, output_dir: Optional[str] = None) -> Union[str, List[str]]:
        """
        Process a single annotation value through the full preprocessing pipeline.

        Args:
            annotation_value: Annotation value to process
            output_dir: Output directory (uses config default if None)

        Returns:
            Path to saved file, or list of paths if chunked
        """
        if output_dir is None:
            output_dir = self.config.output.results_dir

        logger.info(f"Processing annotation: {annotation_value}")

        # Load data
        adata = self.load_data()

        # Extract subset
        subset = self.extract_subset(adata, annotation_value)

        # Check if chunking is needed
        estimated_size, needs_chunking = self.check_file_size(subset)

        if needs_chunking:
            logger.info(f"Chunking required for {annotation_value}")
            chunks = self.create_chunks(subset)

            saved_paths = []
            for i, chunk in enumerate(chunks):
                prepared_chunk = self.prepare_for_mapmycells(chunk, f"{annotation_value}_chunk_{i+1}")
                chunk_output_dir = Path(output_dir) / "chunks"
                saved_path = self.save_for_mapmycells(
                    prepared_chunk,
                    chunk_output_dir,
                    f"{annotation_value}_chunk_{i+1}"
                )
                saved_paths.append(saved_path)

            return saved_paths
        else:
            # Process as single file
            prepared = self.prepare_for_mapmycells(subset, annotation_value)
            saved_path = self.save_for_mapmycells(prepared, output_dir, annotation_value)
            return saved_path

    def process_all_annotations(self, output_dir: Optional[str] = None) -> Dict[str, Union[str, List[str]]]:
        """
        Process all available annotations in the dataset.

        Args:
            output_dir: Output directory (uses config default if None)

        Returns:
            Dictionary mapping annotation values to saved file paths
        """
        if output_dir is None:
            output_dir = self.config.output.results_dir

        # Load data to get available annotations
        adata = self.load_data()
        annotations = self.get_available_annotations(adata)
        del adata  # Free memory after getting annotations

        results = {}
        for annotation_value in annotations:
            try:
                saved_paths = self.process_annotation(annotation_value, output_dir)
                results[annotation_value] = saved_paths
                logger.info(f"Successfully processed {annotation_value}")
            except Exception as e:
                logger.error(f"Failed to process {annotation_value}: {e}")
                results[annotation_value] = None

        return results