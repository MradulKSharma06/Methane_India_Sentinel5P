# Documentation, Data Dictionary & Literature Management (`00_docs/`)

This directory serves as the scientific foundation and central documentation hub for the **Methane Over India — Sentinel-5P TROPOMI Research Project**.

## Directory Contents

| File | Type | Description |
|:---|:---:|:---|
| [`folder_description.txt`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/00_docs/folder_description.txt) | Plain Text | Standardized ASCII overview of folder purpose, governance rules, and contents. |
| [`data_dictionary.md`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/00_docs/data_dictionary.md) | Markdown | Exhaustive schema detailing variables, units, bounding boxes, resolutions, and quality flags. |
| [`landfill_methane_guide.md`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/00_docs/landfill_methane_guide.md) | Markdown | Addendum covering landfill and solid-waste methane data, known sites, processing, and reading. |
| [`references.bib`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/00_docs/references.bib) | BibTeX | 17 peer-reviewed journal papers cited throughout the methodology, results, and thesis chapters. |
| [`reading_log.csv`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/00_docs/reading_log.csv) | CSV | Machine-readable literature synthesis matrix with DOIs, study regions, and key findings. |
| [`reading_log.md`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/00_docs/reading_log.md) | Markdown | Synthesized literature review matrix mapping existing findings to Indian research gaps. |

---

## Core Scientific Conventions Documented Here
1. **Compound District Join Keys**: Combining `ST_CODE` + `DT_CODE` (e.g., `ST10_DT05`) to prevent duplicate district collisions.
2. **Quality Threshold**: `qa_value >= 0.5` inside Google Earth Engine exports.
3. **Coordinate System**: `EPSG:4326` (WGS 84 geographic latitude/longitude).
4. **Physical Units**:
   - $XCH_4$: parts per billion ($ppb$)
   - $NO_2$ & $CO$: $mol / m^2$ (vertical column density)
   - Wind components ($u10, v10$): $m / s$
   - Precipitation: $mm / month$ or $m$
   - Emissions: $Tg / a$ (national) or $kg / m^2 / s$ (gridded fluxes)
