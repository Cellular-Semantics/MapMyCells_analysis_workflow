"""
Tests for configuration system.
"""

import pytest
import tempfile
import yaml
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from mapmycells_analysis.config import Config, InputConfig, ProcessingConfig, OutputConfig, AdvancedConfig, create_default_config


class TestConfig:
    """Test configuration system."""

    def test_config_creation(self):
        """Test basic config creation."""
        config = Config(
            input=InputConfig(h5ad_path="test.h5ad"),
            processing=ProcessingConfig(),
            output=OutputConfig(),
            advanced=AdvancedConfig()
        )

        assert config.input.h5ad_path == "test.h5ad"
        assert config.input.annotation_column == "cluster"
        assert config.processing.bootstrap_threshold == 0.8
        assert config.output.report_cell_loss is True

    def test_config_from_dict(self):
        """Test config creation from dictionary."""
        config_dict = {
            "input": {
                "h5ad_path": "data.h5ad",
                "annotation_column": "cell_type"
            },
            "processing": {
                "bootstrap_threshold": 0.9
            },
            "output": {
                "results_dir": "custom_results"
            },
            "advanced": {
                "log_level": "DEBUG"
            }
        }

        config = Config.from_dict(config_dict)

        assert config.input.h5ad_path == "data.h5ad"
        assert config.input.annotation_column == "cell_type"
        assert config.processing.bootstrap_threshold == 0.9
        assert config.output.results_dir == "custom_results"
        assert config.advanced.log_level == "DEBUG"

    def test_config_yaml_roundtrip(self):
        """Test saving and loading config from YAML."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create config
            config = Config(
                input=InputConfig(h5ad_path="test.h5ad", annotation_column="cell_type"),
                processing=ProcessingConfig(bootstrap_threshold=0.9),
                output=OutputConfig(results_dir="test_results"),
                advanced=AdvancedConfig(log_level="DEBUG")
            )

            # Save to YAML
            yaml_path = Path(temp_dir) / "test_config.yaml"
            config.to_yaml(str(yaml_path))

            # Load from YAML
            loaded_config = Config.from_yaml(str(yaml_path))

            # Verify
            assert loaded_config.input.h5ad_path == "test.h5ad"
            assert loaded_config.input.annotation_column == "cell_type"
            assert loaded_config.processing.bootstrap_threshold == 0.9
            assert loaded_config.output.results_dir == "test_results"
            assert loaded_config.advanced.log_level == "DEBUG"

    def test_config_validation_valid(self):
        """Test validation with valid config."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create a temporary h5ad file
            h5ad_path = Path(temp_dir) / "test.h5ad"
            h5ad_path.touch()

            config = Config(
                input=InputConfig(h5ad_path=str(h5ad_path)),
                processing=ProcessingConfig(),
                output=OutputConfig(results_dir=str(Path(temp_dir) / "results")),
                advanced=AdvancedConfig()
            )

            # Should not raise any exception
            config.validate()

    def test_config_validation_invalid_file(self):
        """Test validation with nonexistent file."""
        config = Config(
            input=InputConfig(h5ad_path="nonexistent.h5ad"),
            processing=ProcessingConfig(),
            output=OutputConfig(),
            advanced=AdvancedConfig()
        )

        with pytest.raises(FileNotFoundError):
            config.validate()

    def test_config_validation_invalid_threshold(self):
        """Test validation with invalid bootstrap threshold."""
        with tempfile.TemporaryDirectory() as temp_dir:
            h5ad_path = Path(temp_dir) / "test.h5ad"
            h5ad_path.touch()

            config = Config(
                input=InputConfig(h5ad_path=str(h5ad_path)),
                processing=ProcessingConfig(bootstrap_threshold=1.5),  # Invalid
                output=OutputConfig(),
                advanced=AdvancedConfig()
            )

            with pytest.raises(ValueError, match="Bootstrap threshold must be between 0 and 1"):
                config.validate()

    def test_config_validation_invalid_format(self):
        """Test validation with invalid output format."""
        with tempfile.TemporaryDirectory() as temp_dir:
            h5ad_path = Path(temp_dir) / "test.h5ad"
            h5ad_path.touch()

            config = Config(
                input=InputConfig(h5ad_path=str(h5ad_path)),
                processing=ProcessingConfig(),
                output=OutputConfig(formats=["invalid_format"]),
                advanced=AdvancedConfig()
            )

            with pytest.raises(ValueError, match="Invalid output formats"):
                config.validate()

    def test_create_default_config(self):
        """Test default config creation."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create a temporary h5ad file
            h5ad_path = Path(temp_dir) / "test.h5ad"
            h5ad_path.touch()

            config_path = Path(temp_dir) / "config.yaml"

            config = create_default_config(str(h5ad_path), str(config_path))

            # Verify config
            assert config.input.h5ad_path == str(h5ad_path)
            assert config.processing.bootstrap_threshold == 0.8

            # Verify file was created
            assert config_path.exists()

            # Verify file contents
            with open(config_path, 'r') as f:
                saved_config = yaml.safe_load(f)

            assert saved_config['input']['h5ad_path'] == str(h5ad_path)
            assert saved_config['processing']['bootstrap_threshold'] == 0.8


if __name__ == "__main__":
    pytest.main([__file__])