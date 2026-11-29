# Data Validation and Robustness Scripts (`03_scripts/00_data_validation/`)

This directory contains the complete, permanent suite of standalone verification scripts that audit, validate, and certify all satellite observations, meteorological models, spatial boundaries, and auxiliary inventories used in this thesis.

Every script in this suite runs without modification from the repository root, executes deterministically, and prints the exact empirical metrics reported in the thesis Data Validation and Quality Assurance Appendix.

## Verification Script Index

| Script Name | What It Proves / Audits | One-Line Empirical Result |
|:---|:---|:---|
| [`01_qa_value_verification.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/00_data_validation/01_qa_value_verification.py) | S5P Level 3 $CH_4$ quality filtering ($qa\_value > 0.5$) and empirical mixing ratio distribution | Confirmed L3 $CH_4$ pre-filters $qa \le 0.5$ to NaN during HARP ingestion; $\ge 99.98\%$ of valid pixels lie within $1,750	ext{–}2,150	ext{ ppb}$. |
| [`02_boundary_and_resolution_audit.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/00_data_validation/02_boundary_and_resolution_audit.py) | Sovereign territorial boundary integrity and grid resolution harmonization | Official SOI boundary reaches $37.08^\circ	ext{N}$ (eliminating FAO GAUL $33.17^\circ	ext{N}$ cut); single certified $0.01^\circ$ grid ($3034 	imes 2925$) verified. |
| [`03_structural_sweep_all_files.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/00_data_validation/03_structural_sweep_all_files.py) | Batch structural sweep across all 174 raw GeoTIFF files | 100% pass on CRS (`EPSG:4326`), shape, and band counts across all 174 files; 41 raw range flags audited. |
| [`04_multistate_masking_validation.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/00_data_validation/04_multistate_masking_validation.py) | Multi-state geometric polygon masking audit | Fixed `rasterio.mask.mask()` fill bug; $NO_2$, $CO$, and ERA5 achieve 100% exact pixel match with polygon cells across 4 test states with 0 halo cells. |
| [`05_precipitation_correction_validation.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/00_data_validation/05_precipitation_correction_validation.py) | ERA5 precipitation $\sim 12.5	imes$ accumulation bias diagnosis and IMD LPA validation | Derived triangular accumulation inflation ($300/24 = 12.5	imes$); verified re-exported `MONTHLY_AGGR` rasters match IMD normals across all 24 seasons. |
| [`06_himalayan_coverage_audit.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/00_data_validation/06_himalayan_coverage_audit.py) | High-Himalayan structural $CH_4$ retrieval deficit and Stage 3 coverage threshold | Sikkim has $<0.3\%$ valid $CH_4$ coverage in all 24 seasons (65/72 months strictly 0 px); formal $\ge 20\%$ exclusion threshold codified. |
| [`07_joint_mask_intersection_validation.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/00_data_validation/07_joint_mask_intersection_validation.py) | Valid-pixel asymmetry between $CH_4$ vs $NO_2/CO$ and joint-mask intersection rule | Proved difference is 0 px in 5 of 6 monsoons ($S_{	ext{invalid}}(NO_2) \subset S_{	ext{invalid}}(CH_4)$) and caught 916 non-cloud pixels in 2023; preserves $>99.99\%$ $CH_4$. |
| [`08_source_provenance_arithmetic_checks.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/00_data_validation/08_source_provenance_arithmetic_checks.py) | Official auxiliary dataset provenance and mathematical reconciliation | 100% reconciliation ($\Delta = 0$) across all 36 States/UTs for all 6 livestock metrics; 101/101 Ramsar wetland sites verified. |

## Instructions for Execution
To reproduce any check on demand:
```powershell
python 03_scripts/00_data_validation/<script_name>.py
```
