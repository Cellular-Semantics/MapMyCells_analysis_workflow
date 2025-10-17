# MapMyCells Analysis Pipeline - Implementation Plan

## Overview

Extract reusable Python code from MapMyCells analysis notebooks to create a configurable, test-driven pipeline for multi-level heatmap analysis with F1, precision, and recall metrics.

## Current State Analysis

### Existing Implementation
- Manual preprocessing notebooks that extract cell clusters (PLI, MLI1, MLI2) from h5ad files
- Bootstrap confidence filtering (>0.8 threshold)
- Manual calculation of group_purity (precision), target_purity (recall), and F1 scores
- Multi-level heatmap visualization showing performance across taxonomy levels (class, subclass, supertype, cluster)

### MapMyCells Integration
- Uses Allen Institute's `cell_type_mapper` Python package
- Supports programmatic access via GitHub repository
- Outputs CSV and JSON files with bootstrap confidence scores
- Multiple taxonomy levels and algorithms available

## Proposed Pipeline Architecture

### Core Components

1. **Data Preprocessor** (`mapmycells_preprocessor.py`)
   - Extract cell subsets based on `obs` annotations
   - Convert to MapMyCells-compatible format (sparse CSR, cleaned metadata)
   - Handle file size limits (2GB/150K cells)
   - Use backed mode loading to limit memory usage

2. **MapMyCells Client** (`mapmycells_client.py`)
   - Configurable interface to cell_type_mapper
   - Support for local and online processing
   - Confidence threshold configuration (default 0.8)
   - Multiple taxonomy targets

3. **Results Processor** (`results_processor.py`)
   - Merge MapMyCells output with original annotations
   - Calculate purity metrics (precision, recall, F1)
   - Multi-level taxonomy analysis
   - Report cell loss through confidence filtering (absolute numbers and percentages)

4. **Visualization Engine** (`visualization.py`)
   - Multi-level heatmaps with F1, precision, recall
   - Configurable color schemes and annotations
   - Export capabilities (PNG, PDF, SVG)

5. **Pipeline Orchestrator** (`pipeline.py`)
   - Configuration-driven workflow
   - Chunking support for large datasets
   - Progress tracking and logging

### Configuration System

```yaml
# config.yaml
input:
  h5ad_path: "data/input.h5ad"
  annotation_column: "cluster"  # Column in obs for splitting
  backed_mode: true  # Use backed mode for memory efficiency

processing:
  chunk_size: 100000  # Max cells per chunk
  bootstrap_threshold: 0.8
  mapmycells_target: "WMB-taxonomy-v1"

output:
  results_dir: "results/"
  formats: ["png", "pdf"]
  report_cell_loss: true

advanced:
  algorithms: ["correlation", "hierarchical"]
  parallel_processing: true
```

## Critical Issues & Future Tickets

### HIGH PRIORITY ISSUES

#### Issue #1: File Size Limitations
**Problem:** MapMyCells 2GB/150K cell limit requires chunking
**Impact:** Large datasets cannot be processed without splitting
**Solution:** Implement robust chunking and reassembly logic
**Priority:** High

#### Issue #2: Bootstrap Filtering Dependency
**Problem:** Hard-coded 0.8 threshold may not be optimal for all datasets
**Impact:** Missing cells after filtering could skew results
**Solution:** Make threshold configurable, report cell loss statistics
**Priority:** High

#### Issue #3: Memory Management
**Problem:** Large h5ad files can exceed memory limits
**Impact:** Pipeline fails on large datasets
**Solution:** Use backed mode loading, streaming processing
**Priority:** High

### MEDIUM PRIORITY ISSUES

#### Issue #4: Manual Taxonomy Level Handling
**Problem:** Current approach doesn't handle variable taxonomy depths
**Impact:** Brittle string parsing for taxonomy levels
**Solution:** Dynamic taxonomy level detection and robust parsing
**Priority:** Medium

#### Issue #5: Error Handling
**Problem:** No robust handling of MapMyCells API failures
**Impact:** Pipeline fails silently or with cryptic errors
**Solution:** Comprehensive error handling and user-friendly messages
**Priority:** Medium

#### Issue #6: Reproducibility
**Problem:** No version tracking for MapMyCells taxonomies
**Impact:** Results may not be reproducible across time
**Solution:** Version tracking and compatibility checking
**Priority:** Medium

### LOW PRIORITY ISSUES

#### Issue #7: Input Data Validation
**Problem:** Missing validation for input data format
**Impact:** Pipeline may fail with unclear error messages
**Solution:** Comprehensive input validation with clear error messages
**Priority:** Low

## Test Strategy

### Unit Tests
- Small synthetic datasets (100-1000 cells)
- Edge cases: empty groups, single cells, missing annotations
- Configuration validation

### Integration Tests
- Real cerebellar interneuron data (subset)
- Cross-validation with existing results
- Performance benchmarks

### Test Data
- Small example h5ad files (~1MB each)
- Known ground truth mappings
- Edge case scenarios

## Implementation Phases

### Phase 1: Core Infrastructure ✅
1. Data preprocessor with chunking support
2. MapMyCells client wrapper
3. Basic metrics calculation
4. Configuration system

### Phase 2: Analysis Engine
1. Multi-level taxonomy analysis
2. Results aggregation across chunks
3. Statistical validation
4. Performance optimization

### Phase 3: Visualization & Reporting
1. Interactive heatmaps
2. Summary statistics with cell loss reporting
3. Export capabilities
4. Documentation generation

### Phase 4: Production Features
1. Parallel processing
2. Cloud storage integration
3. Monitoring and logging
4. API endpoints

## Quality Assurance

### Documentation Requirements
- API documentation with examples
- Tutorial notebooks
- Configuration guide
- Troubleshooting manual

### Testing Requirements
- >90% code coverage
- Performance benchmarks
- Integration with CI/CD
- Automated regression testing

### Validation Strategy
- Reproduce MLI-PLI results exactly
- Cross-validate with manual calculations
- Performance comparison with notebooks

## Critical Success Factors

1. **Maintain Scientific Accuracy** - Results must match existing analysis
2. **Handle Scale** - Support datasets from 1K to 1M+ cells
3. **Configuration Flexibility** - Easy parameter tuning without code changes
4. **Robust Error Handling** - Graceful failure modes and recovery
5. **Clear Documentation** - Enable adoption by other researchers
6. **Memory Efficiency** - Use backed mode loading to handle large datasets
7. **Transparency** - Report cell loss through filtering for scientific rigor

## Notes

- Prefer backed mode loading for h5ad files to limit memory usage
- May not be compatible with obs edits in backed mode
- Cell loss reporting (absolute numbers and percentages) is essential for scientific transparency
- Taxonomy level handling can be made more robust in future iterations