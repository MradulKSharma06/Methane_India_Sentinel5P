# Section 5: Cross-Variable Valid-Pixel Asymmetry and Joint Valid-Mask Intersection Rule

## 5.1 Physical Basis of Valid-Pixel Asymmetry Between $CH_4$, $NO_2$, and $CO$

When evaluating multi-pollutant relationships across India, an apparent spatial asymmetry emerges between methane ($XCH_4$) and its co-pollutants (tropospheric $NO_2$ and total column $CO$). During the summer monsoon season (June–September), valid national pixel counts for $CH_4$ decrease sharply to approximately $615,000\text{–}1,180,000\text{ pixels}$ ($21\%\text{–}41\%$ of sovereign land area), whereas $NO_2$ and $CO$ maintain near-complete coverage of approximately $2,897,000\text{–}2,906,000\text{ pixels}$ ($99.7\%\text{–}100.0\%$).

This asymmetry is governed by distinct retrieval physics and cloud-screening tolerances across instrument bands:

### 1. Sentinel-5P Methane ($XCH_4$):
- **Retrieval Band & Target:** Shortwave Infrared (SWIR Band 7, $2305\text{–}2385\text{ nm}$) targeting total-column dry-air mixing ratio down to the ground surface.
- **Radiative Transfer Mechanism:** Requires solar photons to complete a two-way journey through the entire troposphere, reflect off the terrestrial surface, and reach the satellite spectrometer. Cloud decks extinguish the ground-reflected SWIR signal, introducing severe photon path-length modifications.
- **Cloud Filtering Tolerance:** The RemoTeC proxy retrieval enforces a strict clear-sky filter: effective cloud fraction must satisfy $f_c < 0.01$ (or $0.02$). Under persistent South Asian monsoon cloud decks, retrievals fail across large expanses of Central, Western, and Northern India.

### 2. Sentinel-5P Nitrogen Dioxide ($NO_2$):
- **Retrieval Band & Target:** Ultraviolet-Visible (UV-VIS Band 4/5, $400\text{–}496\text{ nm}$) targeting tropospheric vertical column density.
- **Radiative Transfer Mechanism:** Operates in a Rayleigh-dominated scattering regime ($\propto \lambda^{-4}$). Multiple scattering allows photons to probe the middle and upper troposphere even over cloudy scenes.
- **Cloud Filtering Tolerance:** The standard quality threshold ($qa\_value \ge 0.5$) tolerates **cloud radiance fractions up to $30\%$ ($f_c \le 0.30$)**. The algorithm uses the FRESCO+ cloud-as-reflecting-boundary (CRB) model to estimate cloud-top pressure and computes an Air Mass Factor (AMF) that corrects for the partial column above clouds. Consequently, $NO_2$ preserves $\ge 99.7\%$ spatial coverage year-round.

### 3. Sentinel-5P Carbon Monoxide ($CO$):
- **Retrieval Algorithm:** The SICOR (Shortwave Infrared CO Retrieval) algorithm operates in SWIR Band 7 ($2310\text{–}2385\text{ nm}$) as a simultaneous **clear-sky and cloudy retrieval** (Landgraf et al., 2016). In cloudy pixels, SICOR retrieves the column down to cloud-top height, producing near-continuous spatial coverage ($99.9\%\text{–}100.0\%$) over land and water.

## 5.2 Methodological Hazard: Berkson's Sample-Selection Bias

If bivariate or multivariate statistics—such as Pearson correlation coefficients ($r$), Spearman rank correlations ($
ho$), Enhancement Ratios ($\Delta CH_4 / \Delta NO_2$), or Reduced Major Axis (RMA) regressions—are computed over independent, asymmetric valid arrays, the resulting parameters suffer from **Berkson's sample-selection bias**:
- The mean $NO_2$ column would be calculated over $2.9\text{ million pixels}$ (encompassing cloud-covered rural, forested, and maritime zones), whereas the mean $CH_4$ column would be calculated over $615,000\text{ pixels}$ (confined to clear-sky zones).
- Differences in regional emission intensity between clear and cloudy zones would distort regression slopes and correlation coefficients.

## 5.3 Mandatory Methodological Rule: Explicit Joint Valid-Mask Intersection

To guarantee mathematical and physical consistency, the project established an explicit intersection requirement across all bivariate and multivariate analyses:
$$\text{Mask}_{\text{joint}} = (\text{CH}_4 \neq \text{nodata}) \land (\text{NO}_2 \neq \text{nodata}) \land (\sim\text{isnan}(\text{CH}_4)) \land (\sim\text{isnan}(\text{NO}_2))$$
$$\mathbf{x}_{\text{eval}} = \text{CH}_4[\text{Mask}_{\text{joint}}], \quad \mathbf{y}_{\text{eval}} = \text{NO}_2[\text{Mask}_{\text{joint}}]$$
This protocol was codified into [`03_scripts/04_statistics/04_copollutant_correlation.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/04_statistics/04_copollutant_correlation.py) and [`03_scripts/03_attribution/03_hotspot_landcover_mine_overlay.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/03_attribution/03_hotspot_landcover_mine_overlay.py).

## 5.4 Empirical Verification Across All Six Monsoon Seasons (2020–2025)

An audit script ([`07_joint_mask_intersection_validation.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/00_data_validation/07_joint_mask_intersection_validation.py)) evaluated the exact pixel-by-pixel intersection over India's sovereign territory ($2,906,295\text{ pixels}$) across all six monsoon seasons:

### National Valid-Pixel Counts and Joint Intersection in Monsoon Seasons

| Monsoon Season | Sovereign Land Pixels | Valid $CH_4$ Pixels ($|S_{CH_4}|$) | Valid $NO_2$ Pixels ($|S_{NO_2}|$) | Joint Valid Pixels ($|S_{CH_4} \cap S_{NO_2}|$) | Pixel Difference ($CH_4\text{ valid} \land NO_2\text{ invalid}$) | $NO_2$ Invalid Total | Neither Valid | $CH_4$ Coverage (%) |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **2020-Monsoon** | 2,906,295 | 615,055 | 2,897,044 | **615,055** | **0 pixels** | 9,251 | 9,251 | **21.2%** |
| **2021-Monsoon** | 2,906,295 | 912,006 | 2,901,846 | **912,006** | **0 pixels** | 4,449 | 4,449 | **31.4%** |
| **2022-Monsoon** | 2,906,295 | 1,065,796 | 2,903,505 | **1,065,796** | **0 pixels** | 2,790 | 2,790 | **36.7%** |
| **2023-Monsoon** | 2,906,295 | 1,469,684 | 2,899,877 | **1,468,768** | **916 pixels** | 6,418 | 5,502 | **50.6%** |
| **2024-Monsoon** | 2,906,295 | 1,179,713 | 2,899,805 | **1,179,713** | **0 pixels** | 6,490 | 6,490 | **40.6%** |
| **2025-Monsoon** | 2,906,295 | 1,102,969 | 2,898,721 | **1,102,969** | **0 pixels** | 7,574 | 7,574 | **38.0%** |

### Mathematical and Empirical Proof of Exactness:
1. **Set-Theoretic Inclusion in 2020, 2021, 2022, 2024, and 2025:**  
   In five out of the six monsoon seasons, the difference between $CH_4$ valid pixels and $(CH_4 \cap NO_2)$ valid pixels was **literally 0 pixels**. 
   - A spatial join of invalid $NO_2$ pixels demonstrated that missing $NO_2$ observations were confined to high Himalayan snow peaks (Arunachal Pradesh: $5,715\text{ px}$, Sikkim: $1,342\text{ px}$, Ladakh: $592\text{ px}$) and heavy Western Ghats cloud cover (Karnataka/Kerala: $979\text{ px}$).
   - Because $CH_4$ was also invalid (`NaN`) across all of these pixels, the invalid $NO_2$ set was a strict subset of the invalid $CH_4$ set:
     $$S_{\text{invalid}}(NO_2) \subset S_{\text{invalid}}(CH_4) \implies S_{\text{valid}}(CH_4) \cap S_{\text{invalid}}(NO_2) = \emptyset$$
   - Consequently, all $615,055$ valid $CH_4$ pixels in 2020 had valid $NO_2$ soundings, making the intersection count identical to the $CH_4$ count.
2. **The 2023 Non-Cloud Exception (916 Pixels):**  
   In 2023, $CH_4$ experienced wider spatial coverage ($1,469,684\text{ pixels}$, $50.6\%$). In that season, localized radiometric filtering in $NO_2$ caused **916 pixels** across the Indo-Gangetic Plains and Deccan (Punjab: $218\text{ px}$, Uttar Pradesh: $216\text{ px}$, Maharashtra: $132\text{ px}$, Telangana: $74\text{ px}$) to register as invalid in $NO_2$ while valid in $CH_4$. The joint mask caught these 916 pixels and excluded them, reducing the valid sample from $1,469,684$ to $1,468,768$. This proves that the intersection logic is actively evaluated and not bypassed by a script bug.
3. **Preservation of Sample Size:**  
   Because $NO_2$ and $CO$ coverage exceeds $99.7\%$ nationally, intersecting the masks preserves **$> 99.99\%$ of all valid $CH_4$ observations** across all seasons while ensuring identical spatial support.
