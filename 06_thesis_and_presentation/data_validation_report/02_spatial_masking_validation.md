# Section 2: Spatial Polygon Masking and Multi-State Boundary Validation

## 2.1 Diagnosis of the Initial Spatial Masking Discrepancy

During initial pipeline tests executed over the state of Jharkhand, an audit of valid pixel counts revealed an inconsistency between the satellite layers. While seasonal $CH_4$ and ERA5-Land arrays contained $66,152$ valid pixels (representing approximately $42\%$ of the bounding rectangle, consistent with Jharkhand's geometric polygon), the corresponding seasonal $NO_2$ and $CO$ composites contained exactly $157,296$ valid pixels. 

An inspection of the array dimensions demonstrated that $157,296$ was the total cell count of the rectangular bounding box ($379 \times 415 = 157,296$). Consequently, $100\%$ of the bounding box had been classified as "valid," indicating that the polygon extraction operation had failed to mask pixels situated outside the sovereign administrative polygon.

Diagnostic tracing of the script code identified a two-fold root cause:
1. **Unassigned Nodata Fill in Masking:**  
   The spatial clipping call was executed via `rasterio.mask.mask(src, shapes, crop=True)`. Because the raw Sentinel-5P Level 3 GeoTIFF files possessed no declared `nodata` tag in their file metadata, the `mask` function defaulted to filling all array cells located outside the polygon geometry with a numeric value of $0.0$.
2. **Non-Inclusive Physical Filter:**  
   In the subsequent physical filtering stage, the script applied a lower-bound threshold of `data < 0.0` to identify invalid radiometric noise. Because the outside-polygon fill values were exactly $0.0$, the condition `data < 0.0` evaluated to `False`. As a result, the fill-zeros were preserved as valid observations. The extracted raster thus retained a halo of extraneous pixels belonging to neighboring states (Bihar, West Bengal, Odisha, Chhattisgarh) and coastal water bodies.

## 2.2 The Production Masking Architecture

To eliminate this vulnerability, the spatial extraction routine was restructured in [`03_scripts/02_preprocessing/02_clip_resample_rasters.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/02_preprocessing/02_clip_resample_rasters.py) to enforce explicit, fail-safe masking parameters:
1. **Mandatory Nodata Declaration:**  
   All clipping operations now explicitly specify:
   $$\text{rasterio.mask.mask}(src, geom, crop=True, nodata=-9999.0, filled=True)$$
   This guarantees that every pixel whose center lies outside the polygon boundary is overwritten with $-9999.0$.
2. **Inclusive Range Filtering:**  
   The physical range validation was modified to enforce strict positive-value filtering:
   - For $NO_2$ and $CO$: a pixel is valid if and only if `(data != -9999.0) & (~np.isnan(data)) & (data > 0.0)`.
   - For $CH_4$: a pixel is valid if and only if `(data != -9999.0) & (~np.isnan(data)) & (data >= 1600.0) & (data <= 2400.0)`.
   - For ERA5: outside pixels are assigned `nodata = -9999.0`, with valid physical wind speeds bounded by $[-50.0, 50.0]\text{ m/s}$ and precipitation bounded by $[0.0, 10.0]\text{ m}$.

## 2.3 Multi-State Empirical Validation

To certify that the corrected masking routine functioned with mathematical precision across complex, non-convex geographical geometries, an audit script ([`04_multistate_masking_validation.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/00_data_validation/04_multistate_masking_validation.py)) evaluated four administrative regions of varying spatial scale and coastal/topographic complexity:
1. **Chandigarh:** An ultra-small landlocked Union Territory ($114\text{ km}^2$).
2. **Goa:** A small coastal state situated along the Arabian Sea backed by the Western Ghats escarpment ($3,702\text{ km}^2$).
3. **Odisha:** A large, elongated maritime state fronting the Bay of Bengal ($155,707\text{ km}^2$).
4. **Sikkim:** A high-altitude Himalayan mountain state characterized by extreme terrain relief ($7,096\text{ km}^2$).

### Multi-State Masking Audit Results

| State / Union Territory | Geometry Type | True Polygon Land Cells | Bounding Box Total Pixels | Outside Masked Pixels | $NO_2$ Valid Pixels | $CO$ Valid Pixels | ERA5 Valid Pixels | $CH_4$ Valid Pixels | Masking Result |
|:---|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Chandigarh** | Small Landlocked UT | **109** | 224 | 115 ($51.3\%$) | **109** | **109** | **109** | **109** | **Exact 100% Match** |
| **Goa** | Coastal / Mountain Escarpment | **3,059** | 6,097 | 3,038 ($49.8\%$) | **3,059** | **3,059** | **3,059** | **2,985** | **Exact 100% Match** |
| **Odisha** | Extensive Maritime Coastline | **134,815** | 291,447 | 156,632 ($53.7\%$) | **134,815** | **134,815** | **134,815** | **117,548** | **Exact 100% Match** |
| **Sikkim** | High Glaciated Himalayan | **6,489** | 9,752 | 3,263 ($33.5\%$) | **6,489** | **6,489** | **6,489** | **0** | **Exact 100% Match** |

The results established that in every administrative unit tested:
- The valid cell counts for $NO_2$, $CO$, and ERA5 matched the true polygon land pixel count down to the single pixel ($100.000\%$ agreement).
- Every bounding box pixel situated outside the sovereign land boundary was masked to $-9999.0$.
- In coastal states (Goa and Odisha), all oceanic cells within the rectangular envelope were eliminated, proving that marine pixels cannot infiltrate terrestrial statistics.
- In Sikkim, the total land area ($6,489\text{ pixels}$) was captured for $NO_2$, $CO$, and ERA5, while $CH_4$ reported $0$ valid pixels due to the RemoTeC snow-albedo quality filter.
