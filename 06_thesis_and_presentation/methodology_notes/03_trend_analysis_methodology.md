# Methodological Note 03: Non-Parametric Temporal Trends, Seasonal Mann-Kendall, and Bootstrap Confidence Intervals

**Study Title:** Spatial-Temporal Methane Dynamics, Sectoral Attribution, and Terrain-Transport Bias Over India (2020–2025)  
**Target Chapter:** Chapter 3: Research Methodology (Section 3.4: Decadal Trend Detection and Uncertainty Quantification)  
**Status:** ✅ Validated Method with Mandatory Block-Bootstrap Confidence Interval Estimation  

---

## 1. Mathematical Formulation

### 1.1 Theil-Sen Robust Median Slope Estimator
Parametric Ordinary Least Squares (OLS) regression assumes normally distributed residuals, constant variance, and zero outlier contamination—assumptions severely violated by satellite time series. To determine the true multi-annual growth rate ($\text{ppb/year}$), the non-parametric **Theil-Sen robust estimator** is formulated as the median of all pairwise slopes across $n$ time steps:

$$\beta_{\text{TS}} = \text{median} \left\{ \frac{x_j - x_i}{j - i} : 1 \le i < j \le n \right\}$$

where $x_i$ and $x_j$ denote observed $\text{XCH}_4$ mixing ratios at temporal indices $i$ and $j$.
* **Robustness Characteristic:** The Theil-Sen estimator has a high asymptotic breakdown point of $\approx 29.3\%$, meaning that nearly one-third of the satellite observations can be missing, cloud-corrupted, or extreme episodic spikes without biasing the estimated trajectory.

### 1.2 Hirsch-Slack Seasonal Mann-Kendall (SMK) Test
The Indian methane signal exhibits a massive annual cyclical oscillation driven by monsoon weather and Kharif agricultural cycles. To test whether monotonic long-term growth is statistically significant while strictly controlling for the 4-season cycle, we implement the **Hirsch-Slack Seasonal Mann-Kendall (SMK) test**:

1. For each distinct season $m \in \{1, 2, 3, 4\}$ across $Y$ years, compute the seasonal Mann-Kendall score $S_m$:
   $$S_m = \sum_{k=1}^{Y-1} \sum_{j=k+1}^Y \text{sgn}(x_{jm} - x_{km})$$
   where the sign function is defined as:
   $$\text{sgn}(\theta) = \begin{cases} +1 & \text{if } \theta > 0 \\ 0 & \text{if } \theta = 0 \\ -1 & \text{if } \theta < 0 \end{cases}$$

2. Compute the variance of $S_m$, correcting for ties in values:
   $$\text{Var}(S_m) = \frac{Y(Y - 1)(2Y + 5) - \sum_{t} t(t - 1)(2t + 5)}{18}$$

3. Aggregate the individual seasonal statistics into a global non-parametric test statistic:
   $$S_{\text{total}} = \sum_{m=1}^4 S_m, \qquad \text{Var}(S_{\text{total}}) = \sum_{m=1}^4 \text{Var}(S_m)$$

4. Calculate the standardized continuity-corrected test statistic $Z_{\text{SMK}}$:
   $$Z_{\text{SMK}} = \begin{cases} \frac{S_{\text{total}} - 1}{\sqrt{\text{Var}(S_{\text{total}})}} & \text{if } S_{\text{total}} > 0 \\ 0 & \text{if } S_{\text{total}} = 0 \\ \frac{S_{\text{total}} + 1}{\sqrt{\text{Var}(S_{\text{total}})}} & \text{if } S_{\text{total}} < 0 \end{cases}$$
   Statistical significance is established if $|Z_{\text{SMK}}| > 1.96$ ($p < 0.05$) or $|Z_{\text{SMK}}| > 2.58$ ($p < 0.01$).

---

## 2. Scientific Rationale for the Indian Context

Detecting long-term atmospheric greenhouse gas trends over India using optical satellite sounders requires handling two major structural disruptions:
1. **Severe Seasonal Data Gaps during the Indian Summer Monsoon:** Thick monsoon cloud decks during July and August routinely cause data loss in Level-2/Level-3 optical retrievals over Central and Northern India. Standard OLS fits across unevenly sampled time series produce false, distorted slope lines.
2. **Episodic Autumn Pyrogenic Spikes:** Post-monsoon (October–November) agricultural residue burning in northwestern states (Punjab and Haryana) injects sharp, localized methane peaks that skew standard least-squares regressions upwards.

By operating solely on ranks rather than absolute values and taking pairwise medians within seasons, Theil-Sen and SMK evaluate whether 2024–2025 values are systematically higher than 2020–2021 values *within the same season*, insulating the long-term trend from monsoon cloud dropouts and episodic stubble burning anomalies.

---

## 3. Methodological Requirement: Block-Bootstrap Confidence Intervals

### 3.1 The Single-Estimate Flaw
Reporting a single point estimate (e.g., *"National methane increased by $8.4\text{ ppb/year}$"*) is statistically incomplete and scientifically indefensible in peer-reviewed atmospheric literature. Because time series exhibit serial autocorrelation and climate variability (such as ENSO / Indian Ocean Dipole shifts), an analytical slope requires a rigorous confidence interval.

### 3.2 Implemented Protocol: Moving Block Bootstrap
To preserve the temporal autocorrelation structure of the atmospheric measurements while deriving robust uncertainties:

1. Divide the 72-month (or 24-season) time series into overlapping temporal blocks of length $L = 4$ seasons (1 complete annual cycle).
2. Generate $B = 2,000$ synthetic bootstrap time series by randomly resampling blocks with replacement.
3. For each bootstrap realization $b \in \{1, \dots, B\}$, compute the Theil-Sen estimator $\beta_{\text{TS}}^{(b)}$.
4. Derive the empirical non-parametric $95\%$ Confidence Interval as the $2.5^{\text{th}}$ and $97.5^{\text{th}}$ percentiles of the bootstrap distribution:
   $$\text{CI}_{95\%} = \left[ \beta_{\text{TS}}^{(0.025)}, \; \beta_{\text{TS}}^{(0.975)} \right]$$

Headline growth rates in the thesis must strictly be reported in the format:  
$$\beta_{\text{TS}} \; [\text{CI}_{2.5\%} \text{ to } \text{CI}_{97.5\%}] \quad \text{ppb/year}$$

---

## 4. Key References

1. **Theil, H. (1950).** *A rank-invariant method of linear and polynomial regression analysis, I, II, III.* Proceedings of the Royal Netherlands Academy of Sciences, 53, 386–392, 521–525, 1397–1412.
2. **Sen, P. K. (1968).** *Estimates of the regression coefficient based on Kendall's tau.* Journal of the American Statistical Association, 63(324), 1379–1389. https://doi.org/10.1080/01621459.1968.10480934
3. **Hirsch, R. M., Slack, J. R., & Smith, R. A. (1982).** *Techniques of trend analysis for monthly water quality data.* Water Resources Research, 18(1), 107–121. https://doi.org/10.1029/WR018i001p00107
4. **de Gouw, J. A., Veefkind, J. P., Roosenbrand, E., & Dix, B. (2020).** *Daily loss of nitrogen dioxide during COVID-19 lockdowns over Paris, London, Milan and Madrid.* Scientific Reports, 10(1), 21323. https://doi.org/10.1038/s41598-020-78484-9

---

## 5. Empirical Results & Artifact Placeholders

*This section will be populated upon execution of `03_scripts/02_preprocessing/04_extract_zonal_timeseries.py`.*

* **Table 3.4.1:** Nationwide and Zonal Theil-Sen Growth Slopes ($\text{ppb/year}$), $95\%$ Block-Bootstrap CIs, and Hirsch-Slack SMK $Z$-Scores across India's 6 Geopolitical Zones.
* **Figure 3.4.1:** Gridded Pixel-Level Theil-Sen Trend Map ($\text{ppb/year}$) over India (2020–2025) with Hatching Indicating Significance at $p < 0.05$.
* **Figure 3.4.2:** Aggregate Monthly Time Series with Theil-Sen Trend Line and Shaded 95% Bootstrap Confidence Envelope.
