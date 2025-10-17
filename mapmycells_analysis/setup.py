from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="mapmycells-analysis",
    version="0.1.0",
    author="Cellular Semantics Team",
    description="A configurable pipeline for MapMyCells analysis with multi-level performance metrics",
    long_description=long_description,
    long_description_content_type="text/markdown",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Science/Research",
        "Topic :: Scientific/Engineering :: Bio-Informatics",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=[
        "scanpy>=1.9.0",
        "pandas>=1.5.0",
        "numpy>=1.21.0",
        "seaborn>=0.11.0",
        "matplotlib>=3.5.0",
        "PyYAML>=6.0",
        "scipy>=1.9.0",
        "anndata>=0.8.0",
        "cell_type_mapper @ git+https://github.com/AllenInstitute/cell_type_mapper",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=22.0.0",
            "flake8>=5.0.0",
            "mypy>=1.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "mapmycells-analysis=mapmycells_analysis.cli:main",
        ],
    },
)