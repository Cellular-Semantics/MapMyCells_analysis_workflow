You are an expert bioinformatician and Python coder.  
Your job is to extract re-usable python code from the rather 
messy notebooks here.  Code should be test-driven with real tests 
using small example files. It must be well documented.

First goal: Support MapMyCells analysis --> Multi level heatmaps with F1,
Precision and recall.  See heat map example in MLI-PLI annotation README.md figure 2
and trace this back to the notebooks in the same folder.

Analysis pipeline should assume h5ad file is already generated (an agent driven 
approach will be used upstream to convert heterogeneous input files).  It should 
support breaking up input files into separate chunks based on annotation of cells in 
`ad.obs`, sending data to MapMyCells and processing the results into report.

The pipeline should support configuration of MapMyCells target.  It should set default
filtering of confidence (see current scripts), but optionally allow that to be tuned.

Before you start, it would help to research MapMyCells 
- see https://portal.brain-map.org/atlases-and-data/bkp/mapmycells and links within.

Please generate a plan before proceeding.  The plan should include critiques 
of the pipeline - brittleness, any missing elements, potential issues 
with the approach/analysis.