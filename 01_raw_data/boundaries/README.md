# Administrative Spatial Boundaries (`01_raw_data/boundaries/`)

Contains official Census 2011 administrative vector boundaries for spatial clipping, zonal extraction, and district-level attribution joins.

## Subdirectories
- `Country/`: National boundary polygon of India.
- `States/`: State-level boundaries with standardized 2-digit `ST_CODE`.
- `Districts/`: District boundaries with compound key schema (`COMP_KEY = ST_CODE + '_' + DT_CODE`).
