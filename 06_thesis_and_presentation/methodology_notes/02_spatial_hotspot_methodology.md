# Methodological Note 02: Spatial Autocorrelation, Local Getis-Ord Gi*, and Multiple Testing FDR Correction

**Study Title:** Spatial-Temporal Methane Dynamics, Sectoral Attribution, and Terrain-Transport Bias Over India (2020–2025)  
**Target Chapter:** Chapter 3: Research Methodology (Section 3.3: Spatial Point-Pattern Statistics and Hotspot Extraction)  
**Status:** ✅ Validated Method with Mandatory False Discovery Rate (FDR) Correction  

---

## 1. Mathematical Formulation

### 1.1 Global Spatial Autocorrelation (Moran’s $I$)
To evaluate whether spatial enhancements of $\text{XCH}_4$ across Indian districts or raster grids are statistically clustered, dispersed, or randomly distributed, Global Moran’s $I$ is formulated as:

$$I = \frac{N}{S_0} \frac{\sum_{i=1}^N \sum_{j=1}^N w_{ij} (x_i - \bar{x}) (x_j - \bar{x})}{\sum_{i=1}^N (x_i - \bar{x})^2}$$

where:
* $N$ is the total number of spatial observation units (e.g., 641 Census 2011 districts or gridded cells),
* $x_i$ and $x_j$ are the observed $\text{XCH}_4$ values at locations $i$ and $j$, with national mean $\bar{x}$,
* $w_{ij}$ is the spatial weight between units $i$ and $j$ derived from an inverse-distance decay matrix ($w_{ij} = d_{ij}^{-\alpha}$) or row-standardized Queen contiguity,
* $S_0$ is the sum of all spatial weights: $S_0 = \sum_{i=1}^N \sum_{j=1}^N w_{ij}$.

The statistical significance of $I$ is evaluated using standardized $Z$-scores under the randomization assumption:

$$Z_I = \frac{I - \mathbb{E}[I]}{\sqrt{\text{Var}(I)}}, \quad \text{where } \mathbb{E}[I] = -\frac{1}{N - 1}$$

### 1.2 Local Getis-Ord $G_i^*$ Spatial Clustering
While Moran’s $I$ confirms global spatial clustering, the Local Getis-Ord $G_i^*$ statistic pinpoints the exact geographic coordinates of statistically significant high-value clusters (hotspots):

$$G_i^* = \frac{\sum_{j=1}^N w_{ij} x_j - \bar{X} \sum_{j=1}^N w_{ij}}{S \sqrt{\frac{N \sum_{j=1}^N w_{ij}^2 - \left( \sum_{j=1}^N w_{ij} \right)^2}{N - 1}}}$$

where:
$$\bar{X} = \frac{1}{N} \sum_{j=1}^N x_j, \qquad S = \sqrt{\frac{\sum_{j=1}^N x_j^2}{N} - (\bar{X})^2}$$

Standard significance thresholds:
* $G_i^* \ge +1.96 \implies \text{Statistically significant hotspot at } 95\% \text{ confidence } (p < 0.05)$.
* $G_i^* \ge +2.58 \implies \text{Severe super-emitter hotspot cluster at } 99\% \text{ confidence } (p < 0.01)$.

---

## 2. Scientific Rationale for the Indian Context

Detecting methane hotspots across India using satellite data presents unique spatial challenges:
1. **Sensor Glint and Surface Albedo Artifacts:** Regions with high SWIR surface albedo (such as the white salt plains of the Great Rann of Kutch in Gujarat or the hyper-arid Thar Desert in Rajasthan) occasionally produce high single-pixel retrieval noise or isolated retrieval artifacts.
2. **True Structural Point and Area Emitters:** Legitimate methane emissions originate from concentrated industrial and biogenic landscapes, such as:
   * Open-cast coalfield venting in the Chota Nagpur Plateau (Jharia, Bokaro, Raniganj, Korba),
   * Dense, continuous rice paddy basins in the Indo-Gangetic Plain and Godavari-Krishna deltas,
   * Mega-landfill complexes in urban periphery zones (Ghazipur and Bhalswa in Delhi; Deonar in Mumbai; Pirana in Ahmedabad).

Evaluating individual pixels in isolation risks misidentifying random single-pixel sensor noise as an emission source. The $G_i^*$ statistic requires that a pixel must not only have a high $\text{XCH}_4$ value itself, but must also be surrounded by a statistically cohesive neighborhood of elevated values, thereby filtering out isolated sensor glitches and confirming true geographical plumes.

---

## 3. Methodological Caveat & Correction: Multiple Testing False Discovery Rate (FDR)

### 3.1 The Multiple Testing Problem
When computing $G_i^*$ across 641 administrative districts or tens of thousands of satellite grid cells, hundreds of hypothesis tests are executed simultaneously. Under a nominal critical threshold of $\alpha = 0.05$, a standard uncorrected testing procedure will produce approximately 5 false-positive hotspots per 100 tests entirely by random chance. In a 641-district dataset, over 30 districts would be falsely categorized as methane hotspots.

### 3.2 Implemented Correction: Benjamini-Hochberg FDR
To prevent false-positive hotspot inflation, we implement the **False Discovery Rate (FDR) correction** formulated for spatial association statistics by *Caldas de Castro & Singer (2006)*:

1. Order the $M$ individual local $p$-values calculated from $G_i^*$ in ascending order:
   $$p_{(1)} \le p_{(2)} \le \dots \le p_{(M)}$$
2. Determine the largest integer $k$ such that:
   $$p_{(k)} \le \frac{k}{M} \cdot q^*$$
   where $q^*$ is the user-specified maximum acceptable False Discovery Rate (set strictly to $q^* = 0.05$).
3. Reject the null hypothesis only for all tests $i = 1, 2, \dots, k$. Any pixel or district with $i > k$ is designated non-significant, regardless of whether its raw $p$-value was $< 0.05$.

---

## 4. Key References

1. **Getis, A., & Ord, J. K. (1992).** *The Analysis of Spatial Association by Use of Distance Statistics.* Geographical Analysis, 24(3), 189–206. https://doi.org/10.1111/j.1538-4632.1992.tb00261.x
2. **Anselin, L. (1995).** *Local Indicators of Spatial Association—LISA.* Geographical Analysis, 27(2), 93–115. https://doi.org/10.1111/j.1538-4632.1995.tb00338.x
3. **Caldas de Castro, M., & Singer, B. H. (2006).** *Controlling the False Discovery Rate: A New Application to Account for Multiple and Dependent Tests in Local Statistics of Spatial Association.* Geographical Analysis, 38(2), 180–208. https://doi.org/10.1111/j.0016-7363.2006.00682.x
4. **Pandey, S., et al. (2019).** *Satellite observations reveals extreme methane emissions from a gas blow out in the Ohio.* Proceedings of the National Academy of Sciences, 116(52), 26376–26381. https://doi.org/10.1073/pnas.1908712116

---

## 5. Empirical Results & Artifact Placeholders

*This section will be populated upon execution of `03_scripts/02_preprocessing/03_compute_ch4_anomalies.py`.*

* **Table 3.3.1:** Seasonal Global Moran’s $I$, Expected Value $\mathbb{E}[I]$, Variance, and $Z$-Score across India (2020–2025).
* **Table 3.3.2:** Top 20 Confirmed Methane Hotspots Ranked by FDR-Adjusted $G_i^*$ Significance (District Name, State, Lat/Lon, Raw $p$-value, FDR $q$-value).
* **Figure 3.3.1:** National Spatial Maps of Raw $G_i^*$ vs. FDR-Corrected Significant Hotspot Polygons across the 4 Meteorological Seasons.
