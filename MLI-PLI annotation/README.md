## MLI-PLI annotation

### Aim:

Map classically defined molecular layer and Purkinje layer interneurons onto types defined in the Whole Mouse Brain (WMB; Yao et al. 2023).

### Background:

Recent work in mice has mapped classically defined PLI and MLI types (defined by morphology, location, connectivity and electrophysiological activity) onto transcriptomically defined types (from analysis of single cell/single nucleus transcriptomics data). One study maps PLI types (Lugrao, Candelabrum and Globular) cleanly onto transcriptomic types  (Osorno et al. 2022). A second study (Kozareva et al. 2021) shows that 2 major transcriptomically defined MLI types do not map cleanly onto classically defined types, cerebellar stellate and basket cells. Instead MLI1 is split between cells with basket morphology (close to the Purkinje layer) and those with stellate morphology located more distally.  Distally located MLI2 also have stellate morphology whereas those close to the Purkinje layer have a distinct morphology.

### Methods:

Transcriptomic data for for both studies was downloaded from https://singlecell.broadinstitute.org/single_cell/study/SCP795/. For each interneuron cluster (MLI1, MLI2, PLI1, PLI2, PLI3), expression matrices were exported in H5AD format and uploaded to MapMyCells (RRID:SCR_024672) using default parameters. MapMyCells results output in csv format was then further processed by merging cluster labels from the original datasets (e.g. PLI1) onto cells in the csv using cell barcodes as a key. Finally, cells were filtered by bootstrap score (<0.8) and cells that did not meet this criteria were discarded.

The number of cells was obtained by grouping the dataset by cluster and target labels and counting the number of cells in each group. From these counts, two ratios were calculated to assess purity. The group purity (precision) represents the fraction of cells in a given cluster that map to a particular target, providing a measure of cluster purity. Conversely, the target purity (recall) represents the fraction of cells belonging to a target that are found in a given cluster, providing a measure of target purity and whether a target is concentrated in one cluster or dispersed across many. From these metrics, F1 score was calculated as their harmonic mean. Together, these metrics allow evaluation of how well clusters align with biological labels and highlight cases of clear mapping versus mixed composition.

For each MapMyCells assignment we compared predicted neurotransmitter profile against known neurotransmitter expression of each known cell type to ensure that they align with classical types.

Full analysis can be run and reviewed using Notebooks in https://github.com/Cellular-Semantics/cellular_semantics_notebooks/tree/main/MLI-PLI%20annotation/Notebook


### Results:

<img width="600" alt="image" src="https://github.com/user-attachments/assets/ed1f668f-a1dc-4124-9362-9fefb15576a0" />

_Figure 1:_ Stacked barplot showing the mapping of PLI1-3 onto whole mouse brain. The image depicts the number of cells for PLI1 (Candelabrum, Green), PLI2 (Globular, Orange) and PLI3 (Lugaro, Blue) mapped to each cluster (cluster bootstrap score >0.8) are shown. The results demonstrate the distribution of PLI cells across the clusters. PLI1 is the most abundant among the groups and making the biggest contribution of cells towards cluster 5178 CB PLI Gly-Gaba_1. The rest of PLI1 are spread on the clusters 5177 CB PLI Gly-Gaba_1 and 5185 CB PLI Gly-Gaba_4. PLI2 makes the most abundant contribution to cluster 5177 CB PLI Gly-Gaba_1 while also distributed on other clusters. Notably, cluster 5179 CB PLI Gly-Gaba_1 is mapped to only PLI2 cells. PLI3 cells are spread within clusters 5180 to 5183 with the highest number found on the former.

----

T-type (Osorno/Kozareva) | Classical Type | T-type (Yao WMB) | % group_purity | % target_purity | NT predictions (Yao WMB) | Notes
 -- | -- | -- | -- | -- | -- | --
PLI_1 | Candelabrum | [5178 CB PLI Gly-Gaba_1](https://knowledge.brain-map.org/abcatlas#AQIBQVA4Sk5ONUxZQUJHVk1HS1kxQgACUTFOQ1dXUEc2RlowRE5JWEpCUQADBAFGUzAwRFhWMFQ5UjFYOUZKNFFFAAIAAAFRWTVTOEtNTzVITEpVRjBQMDBLAAIAAAExNUJLNDdEQ0lPRjFTTExVVzlQAAIAAAFDQkdDMFUzMFZWOUpQUjYwVEpVAAICNTE3OCBDQiBQTEkgR2x5LUdhYmFfMQA1MTc5IENCIFBMSSBHbHktR2FiYV8xAAAEAQECgazGjoGWFSADg6S42IRYGE0ABQAGAQECQ0JHQzBVMzBWVjlKUFI2MFRKVQADfgAAAAQAAAhHNEk0R0ZKWEpCOUFUWjNQVFgxAAlMVkRCSkFXOEJJNVlTUzFRVUJHAAoACwFub25lAAJub25lAAMBBAEAAiMwMDAwMDAAA8gBAAUBAQIjMDAwMDAwAAPIAQAAAAFLOUpOMjNQMjRLUUNHSzlVNzVBAAJIU1laUFpXMTY2OVU4MjFCV1lQAAMEAUZTMDBEWFYwVDlSMVg5Rko0UUUAAgAAAVFZNVM4S01PNUhMSlVGMFAwMEsAAgAAATE1Qks0N0RDSU9GMVNMTFVXOVAAAgAAAUNCR0MwVTMwVlY5SlBSNjBUSlUAAgE1MTc5IENCIFBMSSBHbHktR2FiYV8xAAAEAQAChFC%2FH4OCCX8DhIzOT4TEPdkEMk5RVElFN1RBTVA4UFFBSE80UAAFga%2BmSoHprA6BoIFHgJLV6AYABwAABQAGAQECQ0JHQzBVMzBWVjlKUFI2MFRKVQADfgAAAAQAAAhWRk9GWVBGUUdSS1VEUVVaM0ZGAAlMVkRCSkFXOEJJNVlTUzFRVUJHAAoACwFUTE9LV0NMOTVSVTAzRDlQRVRHAAI3M0dWVERYREVHRTI3TTJYSk1UAAMBBAEAAiMwMDAwMDAAA8gBAAUBAQIjMDAwMDAwAAPIAQAAAAIDAA%3D%3D) | 94 | 95 | Gaba | NT consistent with classical work
PLI_2 | Globular | [5177 CB PLI Gly-Gaba_1](https://knowledge.brain-map.org/abcatlas#AQIBQVA4Sk5ONUxZQUJHVk1HS1kxQgACUTFOQ1dXUEc2RlowRE5JWEpCUQADBAFGUzAwRFhWMFQ5UjFYOUZKNFFFAAIAAAFRWTVTOEtNTzVITEpVRjBQMDBLAAIAAAExNUJLNDdEQ0lPRjFTTExVVzlQAAIBMTE0NCBDQiBQTEkgR2x5LUdhYmFfMQAAAUNCR0MwVTMwVlY5SlBSNjBUSlUAAgAABAEBAoGsxo6BlhUgA4OkuNiEWBhNAAUABgEBAkNCR0MwVTMwVlY5SlBSNjBUSlUAA34AAAAEAAAIRzRJNEdGSlhKQjlBVFozUFRYMQAJTFZEQkpBVzhCSTVZU1MxUVVCRwAKAAsBbm9uZQACbm9uZQADAQQBAAIjMDAwMDAwAAPIAQAFAQECIzAwMDAwMAADyAEAAAABSzlKTjIzUDI0S1FDR0s5VTc1QQACSFNZWlBaVzE2NjlVODIxQldZUAADBAFGUzAwRFhWMFQ5UjFYOUZKNFFFAAIAAAFRWTVTOEtNTzVITEpVRjBQMDBLAAIAAAExNUJLNDdEQ0lPRjFTTExVVzlQAAIAAAFDQkdDMFUzMFZWOUpQUjYwVEpVAAIBNTE3NyBDQiBQTEkgR2x5LUdhYmFfMQAABAEAAoRQvx%2BDggl%2FA4SMzk%2BExD3ZBDJOUVRJRTdUQU1QOFBRQUhPNFAABYGvpkqB6awOgaCBR4CS1egGAAcAAAUABgEBAkNCR0MwVTMwVlY5SlBSNjBUSlUAA34AAAAEAAAIVkZPRllQRlFHUktVRFFVWjNGRgAJTFZEQkpBVzhCSTVZU1MxUVVCRwAKAAsBVExPS1dDTDk1UlUwM0Q5UEVURwACNzNHVlREWERFR0UyN00yWEpNVAADAQQBAAIjMDAwMDAwAAPIAQAFAQECIzAwMDAwMAADyAEAAAACAwA%3D) | 83 | 93 | GABA-Glyc | NT consistent with classical work
PLI_3 | Lugaro | [1145 CB PLI Gly-Gaba_2](https://knowledge.brain-map.org/abcatlas#AQIBQVA4Sk5ONUxZQUJHVk1HS1kxQgACUTFOQ1dXUEc2RlowRE5JWEpCUQADBAFGUzAwRFhWMFQ5UjFYOUZKNFFFAAIAAAFRWTVTOEtNTzVITEpVRjBQMDBLAAIAAAExNUJLNDdEQ0lPRjFTTExVVzlQAAIAAAFDQkdDMFUzMFZWOUpQUjYwVEpVAAIBNTE4MCBDQiBQTEkgR2x5LUdhYmFfMgAABAEBAoGsxo6BlhUgA4OkuNiEWBhNAAUABgEBAkNCR0MwVTMwVlY5SlBSNjBUSlUAA34AAAAEAAAIRzRJNEdGSlhKQjlBVFozUFRYMQAJTFZEQkpBVzhCSTVZU1MxUVVCRwAKAAsBbm9uZQACbm9uZQADAQQBAAIjMDAwMDAwAAPIAQAFAQECIzAwMDAwMAADyAEAAAABSzlKTjIzUDI0S1FDR0s5VTc1QQACSFNZWlBaVzE2NjlVODIxQldZUAADBAFGUzAwRFhWMFQ5UjFYOUZKNFFFAAIAAAFRWTVTOEtNTzVITEpVRjBQMDBLAAIAAAExNUJLNDdEQ0lPRjFTTExVVzlQAAIAAAFDQkdDMFUzMFZWOUpQUjYwVEpVAAIBNTE4MCBDQiBQTEkgR2x5LUdhYmFfMgAABAEAAoRQvx%2BDggl%2FA4SMzk%2BExD3ZBDJOUVRJRTdUQU1QOFBRQUhPNFAABYGvpkqB6awOgaCBR4CS1egGAAcAAAUABgEBAkNCR0MwVTMwVlY5SlBSNjBUSlUAA34AAAAEAAAIVkZPRllQRlFHUktVRFFVWjNGRgAJTFZEQkpBVzhCSTVZU1MxUVVCRwAKAAsBVExPS1dDTDk1UlUwM0Q5UEVURwACNzNHVlREWERFR0UyN00yWEpNVAADAQQBAAIjMDAwMDAwAAPIAQAFAQECIzAwMDAwMAADyAEAAAACAwA%3D) |  0.94 |  0.98  | GABA-Glyc | NT consistent with classical work
MLI_1 | Mixed Basket & Stellate | [5188 CBX MLI Megf11 Gaba_1](https://knowledge.brain-map.org/abcatlas#AQIBQVA4Sk5ONUxZQUJHVk1HS1kxQgACUTFOQ1dXUEc2RlowRE5JWEpCUQADBAFGUzAwRFhWMFQ5UjFYOUZKNFFFAAIAAAFRWTVTOEtNTzVITEpVRjBQMDBLAAIAAAExNUJLNDdEQ0lPRjFTTExVVzlQAAIAAAFDQkdDMFUzMFZWOUpQUjYwVEpVAAIBNTE4OCBDQlggTUxJIE1lZ2YxMSBHYWJhXzEAAAQBAQKBrMaOgZYVIAODpLjYhFgYTQAFAAYBAQJDQkdDMFUzMFZWOUpQUjYwVEpVAAN%2BAAAABAAACEc0STRHRkpYSkI5QVRaM1BUWDEACUxWREJKQVc4Qkk1WVNTMVFVQkcACgALAW5vbmUAAm5vbmUAAwEEAQACIzAwMDAwMAADyAEABQEBAiMwMDAwMDAAA8gBAAAAAUs5Sk4yM1AyNEtRQ0dLOVU3NUEAAkhTWVpQWlcxNjY5VTgyMUJXWVAAAwQBRlMwMERYVjBUOVIxWDlGSjRRRQACAAABUVk1UzhLTU81SExKVUYwUDAwSwACAAABMTVCSzQ3RENJT0YxU0xMVVc5UAACAAABQ0JHQzBVMzBWVjlKUFI2MFRKVQACATUxODggQ0JYIE1MSSBNZWdmMTEgR2FiYV8xAAAEAQAChFC%2FH4OCCX8DhIzOT4TEPdkEMk5RVElFN1RBTVA4UFFBSE80UAAFga%2BmSoHprA6BoIFHgJLV6AYABwAABQAGAQECQ0JHQzBVMzBWVjlKUFI2MFRKVQADfgAAAAQAAAhWRk9GWVBGUUdSS1VEUVVaM0ZGAAlMVkRCSkFXOEJJNVlTUzFRVUJHAAoACwFUTE9LV0NMOTVSVTAzRDlQRVRHAAI3M0dWVERYREVHRTI3TTJYSk1UAAMBBAEAAiMwMDAwMDAAA8gBAAUBAQIjMDAwMDAwAAPIAQAAAAIDAA%3D%3D) | 99 | 99 | GABA | NT consistent with classical work
MLI_2 | Mixed Stellate & other | [5192 CBX MLI Cdh22 Gaba_1](https://knowledge.brain-map.org/abcatlas#AQIBQVA4Sk5ONUxZQUJHVk1HS1kxQgACUTFOQ1dXUEc2RlowRE5JWEpCUQADBAFGUzAwRFhWMFQ5UjFYOUZKNFFFAAIAAAFRWTVTOEtNTzVITEpVRjBQMDBLAAIAAAExNUJLNDdEQ0lPRjFTTExVVzlQAAIAAAFDQkdDMFUzMFZWOUpQUjYwVEpVAAIBNTE5MiBDQlggTUxJIENkaDIyIEdhYmFfMQAABAEBAoGsxo6BlhUgA4OkuNiEWBhNAAUABgEBAkNCR0MwVTMwVlY5SlBSNjBUSlUAA34AAAAEAAAIRzRJNEdGSlhKQjlBVFozUFRYMQAJTFZEQkpBVzhCSTVZU1MxUVVCRwAKAAsBbm9uZQACbm9uZQADAQQBAAIjMDAwMDAwAAPIAQAFAQECIzAwMDAwMAADyAEAAAABSzlKTjIzUDI0S1FDR0s5VTc1QQACSFNZWlBaVzE2NjlVODIxQldZUAADBAFGUzAwRFhWMFQ5UjFYOUZKNFFFAAIAAAFRWTVTOEtNTzVITEpVRjBQMDBLAAIAAAExNUJLNDdEQ0lPRjFTTExVVzlQAAIAAAFDQkdDMFUzMFZWOUpQUjYwVEpVAAIBNTE5MiBDQlggTUxJIENkaDIyIEdhYmFfMQAABAEAAoRQvx%2BDggl%2FA4SMzk%2BExD3ZBDJOUVRJRTdUQU1QOFBRQUhPNFAABYGvpkqB6awOgaCBR4CS1egGAAcAAAUABgEBAkNCR0MwVTMwVlY5SlBSNjBUSlUAA34AAAAEAAAIVkZPRllQRlFHUktVRFFVWjNGRgAJTFZEQkpBVzhCSTVZU1MxUVVCRwAKAAsBVExPS1dDTDk1UlUwM0Q5UEVURwACNzNHVlREWERFR0UyN00yWEpNVAADAQQBAAIjMDAwMDAwAAPIAQAFAQECIzAwMDAwMAADyAEAAAACAwA%3D) | 99 | 99 | GABA | NT consistent with classical work

_Table 1:_ Best mappings and alignment with neurotransmitter evidence

---

![Mapping heatmap](<https://github.com/Cellular-Semantics/cellular_semantics_notebooks/blob/main/MLI-PLI%20annotation/Results/Heatmaps_all_levels(1).png>)

_Figure 2:_ Heatmap showing the F1 score per level for PLI1, PLI2, PLI3, MLI1 and MLI2. The harmonic mean calculated from group_purity(precision) and target_purity(recall) is shown in the heatmap.  Note, some clusters are missing due to an filtering on bootstrap scores.  MLI1, MLI2 and PLI1 map cleanly to single clusters in the whole mouse brain datset. PLI3 is the only group mapped to the supertype 1145 CB PLI Gly-Gaba_2.


### Conclusion:

Our analysis demonstrates that classically defined interneuron subtypes can be mapped with varying degrees of fidelity onto transcriptomic clusters defined in the Whole Mouse Brain atlas. Candelabrum cells (PLI1) show a near one-to-one correspondence with cluster 5178 (GABA), supported by both high group purity (94%) and target purity (95%), and consistent neurotransmitter predictions. Globular cells (PLI2) map most strongly to cluster 5177 (GABA–Glyc), although their distribution across multiple clusters results in lower F1 scores, reflecting high precision but limited recall. Lugaro cells (PLI3) associate predominantly with cluster 5180 and supertype 1145 (GABA–Glyc), but their mapping is less homogeneous, suggesting more complex transcriptomic heterogeneity. In contrast, both MLI1 and MLI2 interneurons map with extremely high purity and recall to distinct WMB clusters (5188 and 5192 respectively), yielding nearly perfect F1 scores and confirming the presence of two robust transcriptomic classes.

Overall, these findings provide transcriptomic support for Candelabrum, Globular, and Lugaro interneurons as distinct PLI types, while clarifying the molecular identities of MLI1 and MLI2 subtypes. The integration of group purity, target purity, and F1 scores highlights where mappings are robust (PLI1, MLI1, MLI2) and where they remain ambiguous (PLI2, PLI3), offering a framework for reconciling classical morphological/electrophysiological cell definitions with transcriptomic taxonomy in the cerebellum. 

### References:

- Kozareva, Velina, Caroline Martin, Tomas Osorno, Stephanie Rudolph, Chong Guo, Charles Vanderburg, Naeem Nadaf, Aviv Regev, Wade G. Regehr, and Evan Macosko. 2021. “A Transcriptomic Atlas of Mouse Cerebellar Cortex Comprehensively Defines Cell Types.” Nature 598 (7879): 214–19. https://doi.org/10.1038/s41586-021-03220-z.
- Osorno, Tomas, Stephanie Rudolph, Tri Nguyen, Velina Kozareva, Naeem M. Nadaf, Aliya Norton, Evan Z. Macosko, Wei-Chung Allen Lee, and Wade G. Regehr. 2022. “Candelabrum Cells Are Ubiquitous Cerebellar Cortex Interneurons with Specialized Circuit Properties.” Nature Neuroscience 25 (6): 702–13. https://doi.org/10.1038/s41593-022-01057-x.
- Yao, Zizhen, Cindy T. J. van Velthoven, Michael Kunst, Meng Zhang, Delissa McMillen, Changkyu Lee, Won Jung, et al. 2023. “A High-Resolution Transcriptomic and Spatial Atlas of Cell Types in the Whole Mouse Brain.” Nature 624 (7991): 317–32. https://doi.org/10.1038/s41586-023-06812-z.

## Appendix


WMB cluster | Predicted NT 
-- | --
5177 CB PLI   Gly-Gaba_1 | GABA-Glyc
5178 CB PLI Gly-Gaba_1 | GABA
5179 CB PLI Gly-Gaba_1 | GABA-Glyc
5180 CB PLI Gly-Gaba_2 | GABA-Glyc
5181 CB PLI Gly-Gaba_2 | GABA-Glyc
5182 CB PLI Gly-Gaba_2 | GABA-Glyc
5183 CB PLI Gly-Gaba_3 | GABA-Glyc
5184 CB PLI Gly-Gaba_3 | GABA
5185 CB PLI Gly-Gaba_4 | GABA
5188 CBX MLI Megf11 Gaba_1 | GABA
5189 CBX MLI Megf11 Gaba_1 | GABA
5190 CBX MLI Megf11 Gaba_2 | GABA
5191 CBX MLI Megf11 Gaba_2 | GABA
5192 CBX MLI Cdh22 Gaba_1 | GABA

_Table S1:_ WMB cluster predicted NTs.  Candelabrum/PLI1 is GABA, Globular/PLI2 and Lugaro/PLI3 are GABA-Glyc so this potentially narrows down mappings if annotation transfer supports multiple candidates.

```
== PLI_1 ==
    level            best_target  group_purity  target_purity  n_cells  median_boot
    class             28 CB GABA      1.000000       0.025727     1175          1.0
  cluster 5178 CB PLI Gly-Gaba_1      0.936722       0.946541      903          1.0
 subclass    309 CB PLI Gly-Gaba      0.998213       0.462717     1117          1.0
supertype 1144 CB PLI Gly-Gaba_1      0.953195       0.575231     1059          1.0

== PLI_2 ==
    level            best_target  group_purity  target_purity  n_cells  median_boot
    class             28 CB GABA      1.000000       0.016050      733          1.0
  cluster 5177 CB PLI Gly-Gaba_1      0.829618       0.930357      521          1.0
 subclass    309 CB PLI Gly-Gaba      0.991736       0.298260      720          1.0
supertype 1144 CB PLI Gly-Gaba_1      0.974930       0.380228      700          1.0

== PLI_3 ==
    level            best_target  group_purity  target_purity  n_cells  median_boot
    class             28 CB GABA      0.998092       0.011451      523          1.0
  cluster 5180 CB PLI Gly-Gaba_2      0.487751       0.990950      219          1.0
 subclass    309 CB PLI Gly-Gaba      0.992424       0.217067      524          1.0
supertype 1145 CB PLI Gly-Gaba_2      0.939271       0.978903      464          1.0

== MLI1 ==
    level                best_target  group_purity  target_purity  n_cells  median_boot
    class                 28 CB GABA      1.000000       0.714633    32638          1.0
  cluster 5188 CBX MLI Megf11 Gaba_1      0.998978       0.999318    32254          1.0
 subclass    311 CBX MLI Megf11 Gaba      0.999908       0.997922    32659          1.0
supertype 1149 CBX MLI Megf11 Gaba_1      0.999082       0.996521    32653          1.0

== MLI2 ==
    level               best_target  group_purity  target_purity  n_cells  median_boot
    class                28 CB GABA      1.000000       0.232139    10602          1.0
  cluster 5192 CBX MLI Cdh22 Gaba_1      0.991864       0.999595     9875          1.0
 subclass    312 CBX MLI Cdh22 Gaba      0.988293       0.999595     9877          1.0
supertype 1151 CBX MLI Cdh22 Gaba_1      0.978492       0.998260    10327          1.0
```
_Table S2 _ - best predictions


