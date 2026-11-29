# Section 4: High-Himalayan Structural Coverage Limitation and Stage 3 Zonal Protocol

## 4.1 Empirical Finding: Persistent Absence of Usable Methane Retrievals in Sikkim

During the multi-state masking validation, the high-altitude Himalayan state of Sikkim presented a unique data pattern: while $NO_2$, $CO$, and ERA5-Land achieved complete spatial coverage matching the state's sovereign land area down to the single pixel ($6,489$ out of $6,489\text{ pixels}$), the corresponding Sentinel-5P $XCH_4$ raster contained exactly $0$ valid pixels.

To evaluate whether this absence of data was an isolated anomaly of a single seasonal composite or a persistent structural phenomenon, an audit script ([`06_himalayan_coverage_audit.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/00_data_validation/06_himalayan_coverage_audit.py)) analyzed the entire multi-year archive over Sikkim:
1. **Seasonal Archive (All 24 Seasons, 2019–2024):**  
   - In all six **Monsoon** seasons (2020–2025), valid pixels were strictly **0 out of 6,489** ($0.000\%$).
   - In all six **Pre-Monsoon** seasons (2020–2025), valid pixels were strictly **0 out of 6,489** ($0.000\%$).
   - In **Winter**, valid pixel counts ranged from $0$ to $4$ pixels (mean: $1.3\text{ pixels}$, $0.02\%$ coverage; 4 out of 6 years had strictly $0\text{ pixels}$).
   - In **Post-Monsoon**, valid pixel counts ranged from $0$ to $19$ pixels (mean: $4.8\text{ pixels}$, $0.07\%$ coverage; peak: $19\text{ pixels} = 0.293\%$ in 2022; 3 out of 6 years had strictly $0\text{ pixels}$).
2. **Monthly Archive (72 Monthly Composites, 2019–2024):**  
   - **65 out of 72 monthly composites ($90.3\%$)** contained strictly **zero valid pixels** over Sikkim.
   - Across the remaining 7 months (confined to late autumn/winter months in select years), the absolute maximum valid pixel count observed was $19\text{ pixels}$, leaving $> 99.7\%$ of the state unobserved even under the clearest atmospheric conditions.

## 4.2 Cross-Himalayan Regional Context

To determine whether this retrieval deficit was restricted to Sikkim or reflected a broader physiographic constraint across the Himalayan mountain system, the audit examined all six Himalayan states and union territories during 2024:

| State / Union Territory | Sovereign Polygon Pixels | Winter Valid (%) | PreMonsoon Valid (%) | Monsoon Valid (%) | PostMonsoon Valid (%) | Observational Status |
|:---|:---:|:---:|:---:|:---:|:---|
| **Sikkim** | 6,489 | **0.00%** | **0.00%** | **0.00%** | **0.05%** | **Structurally Blind ($<0.3\%$)** |
| **Ladakh** | 165,308 | **1.11%** | **0.14%** | **3.34%** | **3.35%** | **Near-Total Blind ($<3.5\%$)** |
| **Arunachal Pradesh** | 75,372 | **9.01%** | **6.87%** | **5.14%** | **8.38%** | **Severely Deficient ($<10\%$)** |
| **Himachal Pradesh** | 53,134 | **16.47%** | **15.16%** | **12.87%** | **16.70%** | **Partially Observed (Valleys/Foothills)** |
| **Uttarakhand** | 50,017 | **18.51%** | **17.93%** | **15.87%** | **18.53%** | **Partially Observed (Valleys/Foothills)** |
| **Jammu & Kashmir** | 53,169 | **20.88%** | **21.27%** | **20.27%** | **22.16%** | **Moderately Observed ($\sim 21\%$)** |

The regional comparison demonstrated that spatial coverage is inversely correlated with glaciated surface area and terrain ruggedness. In the high-altitude cold desert of Ladakh ($165,308\text{ pixels}$), valid coverage never exceeded $3.35\%$. In Himachal Pradesh and Uttarakhand, valid coverage stabilized between $13\%$ and $19\%$, concentrated in low-elevation southern valleys while the Great Himalayan snow crest was masked out.

## 4.3 Physical and Spectroscopic Retrieval Mechanisms

The absence of valid $CH_4$ retrievals in high-relief Himalayan terrain is not an operational failure of data processing, but the direct consequence of three radiative transfer constraints governing the TROPOMI RemoTeC algorithm (Lorente et al., 2021; Hu et al., 2018):
1. **Surface Albedo Collapse in the Shortwave Infrared (SWIR Band 7):**  
   TROPOMI retrieves the dry-air methane column ($XCH_4$) in the SWIR spectral window ($2305\text{–}2385\text{ nm}$) using backscattered solar radiation. While snow and glacial ice exhibit high surface reflectance in visible wavelengths ($\sim 0.8$), water ice is a strong absorber in the $2.3\,\mu\text{m}$ SWIR band, resulting in surface albedo values below $0.01$. The RemoTeC algorithm enforces an explicit quality threshold requiring $A_{\text{SWIR}} \ge 0.02$. Pixels below this threshold provide insufficient backscattered photons, leading to signal-to-noise ratios that fail convergence criteria ($qa\_value < 0.5$).
2. **Topographic Violation of 1D Radiative Transfer Assumptions:**  
   Sikkim exhibits extreme topographic relief, transitioning from an elevation of $280\text{ m}$ in the Teesta River gorge to $8,586\text{ m}$ at Mount Kangchenjunga over a horizontal span of only $60\text{ km}$. The RemoTeC radiative transfer model assumes a plane-parallel, one-dimensional atmospheric column based on a digital elevation model. In steep terrain, intra-pixel slope gradients, valley shadows, and multi-scattered diffuse radiation invalidate plane-parallel optical path calculations, resulting in high radiance residual errors ($\chi^2 > 5$).
3. **Orographic Cloud Caps and Strict Clear-Sky Thresholds:**  
   Moist air masses deflected upward by the Himalayan escarpment induce persistent sub-pixel orographic cloud formations. Because RemoTeC requires clear-sky scenes with cloud fractions $f_c < 0.01$ ($1\%$), even minor cloud condensation triggers data masking.

## 4.4 Methodological Protocol: Minimum Valid Coverage Threshold ($\ge 20\%$)

Permitting administrative units with near-zero data coverage to enter downstream statistical models introduces two distinct analytical hazards:
1. **Micro-Valley Sampling Bias:** In an administrative entity of $7,096\text{ km}^2$, computing a mean from $4$ isolated pixels sampled in an anomalous low-elevation river valley misrepresents regional atmospheric trends.
2. **Matrix Singularity in Spatial Regressions:** Near-zero or entirely `NaN` polygons destabilize spatial weight matrices ($W_{ij}$) in Geographically Weighted Regression (GWR) and spatial lag modeling.

To eliminate this vulnerability, the zonal timeseries extraction script ([`03_scripts/02_preprocessing/04_extract_zonal_timeseries.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/02_preprocessing/04_extract_zonal_timeseries.py)) enforces a formal **$20\%$ Minimum Spatial Coverage Rule**:
$$\text{Coverage Fraction} = rac{N_{\text{valid\_pixels}}}{N_{\text{polygon\_pixels}}} \ge 0.20 \quad (20\%)$$
Any administrative state or district failing this threshold is tagged with:
$$\text{status} = \text{'EXCLUDED\_BELOW\_COVERAGE\_THRESHOLD'}$$
Its summary statistics (`mean`, `median`) are assigned `NaN`, systematically excluding it from Sen's slope trend analyses, Kruskal-Wallis seasonal testing, and spatial econometric models.

## 4.5 Citable Thesis Methodology Limitation Statement

> *"High-relief glaciated sectors of the Trans-Himalayan and Eastern Himalayan ranges—specifically the State of Sikkim and the Union Territory of Ladakh—are structurally unobservable by Sentinel-5P TROPOMI Level 3 $XCH_4$ products due to fundamental radiative transfer constraints of the RemoTeC proxy algorithm. These constraints include low surface albedo ($A_{2.3\mu m} < 0.02$) over snow and ice, intra-pixel topographic relief that invalidates one-dimensional plane-parallel optical path assumptions, and strict clear-sky filtering ($f_c < 0.01$). Administrative units exhibiting less than $20\%$ valid spatial coverage are systematically flagged and excluded from zonal trend evaluations and spatial econometric models to prevent sample-selection bias."*
