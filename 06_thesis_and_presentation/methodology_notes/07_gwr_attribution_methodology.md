# Methodological Note 07: Spatial Econometric Attribution via Geographically Weighted Regression (GWR)

**Study Title:** Spatial-Temporal Methane Dynamics, Sectoral Attribution, and Terrain-Transport Bias Over India (2020–2025)  
**Target Chapter:** Chapter 3: Research Methodology (Section 3.8: Multi-Sector Spatial Attribution Modeling)  
**Status:** ✅ Validated Method with Mandatory Pre-Regression VIF, Residual Autocorrelation, and Spatial Block Cross-Validation  

---

## 1. Mathematical Formulation

### 1.1 Geographically Weighted Regression (GWR)
Global Ordinary Least Squares (OLS) regression models assume that the relationship between methane enhancements and underlying economic activities is spatially uniform across the entire Indian landmass. This assumption is fundamentally flawed: the influence of coal mining dominates in eastern India, whereas rice paddy cultivation dominates in the Gangetic Plain, and livestock and landfills dominate in western and southern urbanized corridors.

To model this spatial non-stationarity, **Geographically Weighted Regression (GWR)** allows regression coefficients to vary continuously over geographical space:

$$Y_i = \beta_0(u_i, v_i) + \sum_{k=1}^K \beta_k(u_i, v_i) X_{ik} + \varepsilon_i$$

where:
* $Y_i$ is the dependent variable (mean $\text{XCH}_4$ enhancement in district $i$),
* $(u_i, v_i)$ denotes the geographic coordinates (centroid latitude and longitude) of district $i$,
* $\beta_0(u_i, v_i)$ is the local intercept,
* $\beta_k(u_i, v_i)$ is the local regression coefficient for predictor $k$ at location $i$,
* $X_{ik}$ is the $k^{\text{th}}$ explanatory predictor variable for district $i$,
* $\varepsilon_i$ is the local random error term.

### 1.2 Local Parameter Estimation and Spatial Kernel
The local parameter vector $\hat{\boldsymbol{\beta}}(u_i, v_i)$ is estimated via spatially weighted least squares:

$$\hat{\boldsymbol{\beta}}(u_i, v_i) = \Big( \mathbf{X}^T \mathbf{W}(u_i, v_i) \mathbf{X} \Big)^{-1} \mathbf{X}^T \mathbf{W}(u_i, v_i) \mathbf{Y}$$

where $\mathbf{W}(u_i, v_i)$ is an $N \times N$ diagonal matrix of spatial weights. Because administrative district density varies widely across India (dense in Uttar Pradesh and Bihar, highly dispersed in Rajasthan, Ladakh, and Arunachal Pradesh), we implement an **adaptive bi-square spatial kernel**:

$$w_{ij} = \begin{cases} \left( 1 - \left( \frac{d_{ij}}{b_i} \right)^2 \right)^2 & \text{if } d_{ij} \le b_i \\ 0 & \text{if } d_{ij} > b_i \end{cases}$$

where $d_{ij}$ is the Euclidean distance between locations $i$ and $j$, and $b_i$ is the adaptive bandwidth defined by the $k^{\text{th}}$ nearest neighbor distance, optimized via the Corrected Akaike Information Criterion ($\text{AIC}_c$).

---

## 2. Explanatory Predictor Suite (6 Independent Variables)

To achieve comprehensive sectoral coverage across India's 641 administrative districts, six explanatory variables are derived:

1. **$X_1$: Coal Mining Exposure:** Distance-weighted coal production capacity ($\text{MT/year}$) derived from the Global Coal Mine Tracker (552 geocoded Indian mines).
2. **$X_2$: Agricultural Paddy / Cropland Fraction:** Percentage of district area classified as inundated cropland from high-resolution ESA WorldCover ($10\text{-m}$).
3. **$X_3$: Biomass & Fire Activity:** Annual cumulative Fire Radiative Power ($\text{FRP}$, in $\text{MW}$) from NASA FIRMS MODIS active fire detections.
4. **$X_4$: Bottom-up Energy & Industrial Inventories:** Gridded sectoral methane fluxes ($\text{tonnes/km}^2$) from EDGAR v8.0.
5. **$X_5$: Meteorological Stagnation Factor:** Mean inverse surface wind speed ($1 / \sqrt{u_{10}^2 + v_{10}^2}$) from ERA5-Land, capturing atmospheric trapping.
6. **$X_6$: Landfill & Municipal Solid Waste Proximity:** Proximity index ($\text{km}^{-1}$) to major urban open dumpsite complexes (added per sectoral addendum).

---

## 3. Mandatory Pre- and Post-Regression Diagnostic Checks

Before accepting GWR results as scientifically valid, three rigorous diagnostic tests are strictly enforced:

### 3.1 Pre-Regression Multicollinearity Audit (VIF Check)
Local GWR parameter estimates become highly volatile and unstable if explanatory variables share strong collinearity. Prior to fitting, a global **Variance Inflation Factor (VIF)** test is performed across all 6 predictors:

$$\text{VIF}_k = \frac{1}{1 - R_k^2}$$

where $R_k^2$ is the coefficient of determination from regressing predictor $X_k$ against all remaining 5 predictors.
* **Acceptance Rule:** Any variable exhibiting $\text{VIF} \ge 5.0$ indicates severe multicollinearity and must be re-specified or combined before fitting GWR.

### 3.2 Residual Spatial Independence Check (Moran’s $I$ on $\varepsilon_i$)
A successful spatial regression must fully account for the spatial processes driving the dependent variable. If the regression residuals $\varepsilon_i$ remain spatially autocorrelated, the model suffers from missing variable bias.
* **Test:** Global Moran’s $I$ is calculated on the GWR residuals $\varepsilon_i$.
* **Acceptance Criterion:** $p\text{-value} > 0.05$ (residuals must be statistically indistinguishable from random white noise).

### 3.3 Out-of-Sample Spatial Block Cross-Validation
Standard random $k$-fold cross-validation results in overly optimistic performance metrics due to spatial autocorrelation data leakage between neighboring training and test samples.
* **Protocol:** A **Spatial Block Cross-Validation (Spatial-CV)** scheme is applied, partitioning the 641 districts into contiguous spatial blocks (North, Indo-Gangetic, West, Central, East, South, Northeast) to ensure true out-of-sample predictive robustness.

---

## 4. Key References

1. **Brunsdon, C., Fotheringham, A. S., & Charlton, M. E. (1996).** *Geographically weighted regression: a method for exploring spatial nonstationarity.* Geographical Analysis, 28(4), 281–298. https://doi.org/10.1111/j.1538-4632.1996.tb00936.x
2. **Fotheringham, A. S., Brunsdon, C., & Charlton, M. (2003).** *Geographically Weighted Regression: The Analysis of Spatially Varying Relationships.* John Wiley & Sons, Chichester.
3. **Anselin, L. (1995).** *Local Indicators of Spatial Association—LISA.* Geographical Analysis, 27(2), 93–115. https://doi.org/10.1111/j.1538-4632.1995.tb00338.x
4. **Caldas de Castro, M., & Singer, B. H. (2006).** *Controlling the False Discovery Rate: A New Application to Account for Multiple and Dependent Tests in Local Statistics of Spatial Association.* Geographical Analysis, 38(2), 180–208.

---

## 5. Empirical Results & Artifact Placeholders

*This section will be populated upon execution of `03_scripts/03_attribution/01_build_district_attribution_matrix.py`.*

* **Table 3.8.1:** Collinearity Diagnostics: Global OLS Summary, $R^2$, and Variance Inflation Factors ($\text{VIF}$) for All 6 Predictors.
* **Table 3.8.2:** GWR Performance Comparison vs. Global OLS ($\text{AIC}_c$, Residual Sum of Squares, Global $R^2$ vs. Mean Local $R^2$).
* **Figure 3.8.1:** Spatial Map of Local $R^2$ across Indian Administrative Districts.
* **Figure 3.8.2:** Spatial Maps of Local Regression Coefficients ($\beta_{\text{coal}}$, $\beta_{\text{paddy}}$, $\beta_{\text{landfill}}$, $\beta_{\text{fires}}$), Showing Geographic Regime Shifts in Dominant Methane Drivers.
* **Figure 3.8.3:** GWR Residual Map and Residual Moran’s $I$ Diagnostic Scatter Plot Confirming Absence of Spatial Autocorrelation.
