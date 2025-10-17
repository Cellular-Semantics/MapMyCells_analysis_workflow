"""
Configuration system for MapMyCells analysis pipeline.
"""

import yaml
from pathlib import Path
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field


@dataclass
class InputConfig:
    """Input data configuration."""
    h5ad_path: str
    annotation_column: str = "cluster"
    backed_mode: bool = True


@dataclass
class ProcessingConfig:
    """Processing configuration."""
    chunk_size: int = 100000
    bootstrap_threshold: float = 0.8
    mapmycells_target: str = "WMB-taxonomy-v1"
    max_file_size_gb: float = 2.0


@dataclass
class OutputConfig:
    """Output configuration."""
    results_dir: str = "results"
    formats: List[str] = field(default_factory=lambda: ["png", "pdf"])
    report_cell_loss: bool = True
    save_intermediate: bool = True


@dataclass
class AdvancedConfig:
    """Advanced configuration options."""
    algorithms: List[str] = field(default_factory=lambda: ["correlation"])
    parallel_processing: bool = False
    random_seed: Optional[int] = 42
    log_level: str = "INFO"


@dataclass
class Config:
    """Main configuration class."""
    input: InputConfig
    processing: ProcessingConfig
    output: OutputConfig
    advanced: AdvancedConfig

    @classmethod
    def from_yaml(cls, config_path: str) -> "Config":
        """Load configuration from YAML file."""
        config_path = Path(config_path)
        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")

        with open(config_path, 'r') as f:
            config_dict = yaml.safe_load(f)

        return cls.from_dict(config_dict)

    @classmethod
    def from_dict(cls, config_dict: Dict[str, Any]) -> "Config":
        """Create configuration from dictionary."""
        input_config = InputConfig(**config_dict.get("input", {}))
        processing_config = ProcessingConfig(**config_dict.get("processing", {}))
        output_config = OutputConfig(**config_dict.get("output", {}))
        advanced_config = AdvancedConfig(**config_dict.get("advanced", {}))

        return cls(
            input=input_config,
            processing=processing_config,
            output=output_config,
            advanced=advanced_config
        )

    def to_yaml(self, output_path: str) -> None:
        """Save configuration to YAML file."""
        config_dict = {
            "input": {
                "h5ad_path": self.input.h5ad_path,
                "annotation_column": self.input.annotation_column,
                "backed_mode": self.input.backed_mode,
            },
            "processing": {
                "chunk_size": self.processing.chunk_size,
                "bootstrap_threshold": self.processing.bootstrap_threshold,
                "mapmycells_target": self.processing.mapmycells_target,
                "max_file_size_gb": self.processing.max_file_size_gb,
            },
            "output": {
                "results_dir": self.output.results_dir,
                "formats": self.output.formats,
                "report_cell_loss": self.output.report_cell_loss,
                "save_intermediate": self.output.save_intermediate,
            },
            "advanced": {
                "algorithms": self.advanced.algorithms,
                "parallel_processing": self.advanced.parallel_processing,
                "random_seed": self.advanced.random_seed,
                "log_level": self.advanced.log_level,
            }
        }

        with open(output_path, 'w') as f:
            yaml.dump(config_dict, f, default_flow_style=False, indent=2)

    def validate(self) -> None:
        """Validate configuration parameters."""
        # Input validation
        h5ad_path = Path(self.input.h5ad_path)
        if not h5ad_path.exists():
            raise FileNotFoundError(f"Input h5ad file not found: {h5ad_path}")

        if not h5ad_path.suffix == ".h5ad":
            raise ValueError(f"Input file must be .h5ad format: {h5ad_path}")

        # Processing validation
        if not 0.0 <= self.processing.bootstrap_threshold <= 1.0:
            raise ValueError(f"Bootstrap threshold must be between 0 and 1: {self.processing.bootstrap_threshold}")

        if self.processing.chunk_size <= 0:
            raise ValueError(f"Chunk size must be positive: {self.processing.chunk_size}")

        # Output validation
        output_dir = Path(self.output.results_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        valid_formats = {"png", "pdf", "svg", "eps"}
        invalid_formats = set(self.output.formats) - valid_formats
        if invalid_formats:
            raise ValueError(f"Invalid output formats: {invalid_formats}. Valid formats: {valid_formats}")

        # Advanced validation
        valid_algorithms = {"correlation", "hierarchical"}
        invalid_algorithms = set(self.advanced.algorithms) - valid_algorithms
        if invalid_algorithms:
            raise ValueError(f"Invalid algorithms: {invalid_algorithms}. Valid algorithms: {valid_algorithms}")

        valid_log_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        if self.advanced.log_level not in valid_log_levels:
            raise ValueError(f"Invalid log level: {self.advanced.log_level}. Valid levels: {valid_log_levels}")


def create_default_config(h5ad_path: str, output_path: str = "config.yaml") -> Config:
    """Create a default configuration file."""
    config = Config(
        input=InputConfig(h5ad_path=h5ad_path),
        processing=ProcessingConfig(),
        output=OutputConfig(),
        advanced=AdvancedConfig()
    )

    config.to_yaml(output_path)
    return config