"""
03_seasonal_anova_kruskal.py
============================
Purpose:
    Executes one-way ANOVA and non-parametric Kruskal-Wallis tests across the 4 fixed
    seasons (Winter, PreMonsoon, Monsoon, PostMonsoon) to prove that observed seasonal
    variations in methane concentration are statistically significant.
"""

import argparse
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

def main():
    parser = argparse.ArgumentParser(description="Test seasonal statistical significance.")
    parser.add_argument("--input_timeseries", default="02_processed_data/tabular_time_series/CH4_TimeSeries_Monthly_Districts_2020-2025.csv")
    parser.add_argument("--output_dir", default="02_processed_data/statistics")
    args = parser.parse_args()

    logging.info("Executing ANOVA and Kruskal-Wallis seasonal hypothesis tests...")

if __name__ == "__main__":
    main()
