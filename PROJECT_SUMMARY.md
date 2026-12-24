# Project Summary

## Research Question

Can higher-dimensional macroeconomic forecasting methods improve U.S. real GDP growth forecasts relative to simple benchmark models?

## Business and Economic Relevance

GDP forecasts are used by policymakers, investors, analysts, and businesses to understand where the economy may be headed. This project tests whether a broad panel of macroeconomic indicators can improve forecast accuracy compared with simple rules such as a historical mean or random walk.

## Data

- Target variable: Real Gross Domestic Product, `GDPC1`, from FRED
- Frequency: quarterly
- Transformation: log-difference growth rate
- Predictor panel: 20+ public macroeconomic indicators from FRED
- Categories: output, labor market, prices, interest rates, money, housing, energy, and sentiment
- Evaluation period: pseudo out-of-sample forecasts from 2015 onward

## Modeling Workflow

1. Download and clean public macroeconomic time series from FRED.
2. Transform predictors to improve stationarity.
3. Aggregate monthly and daily predictors to quarterly frequency.
4. Standardize predictors before PCA and shrinkage models.
5. Estimate six forecasting models with an expanding training window.
6. Evaluate forecast accuracy using MSFE, MAE, and relative MSFE.

## Main Finding

Four quarters ahead, the PCA diffusion index, Ridge and Lasso roughly halve the error of a random walk. One quarter ahead, only the diffusion index improves on it. At both horizons the naive mean is as good or better, so the extra predictors bring no clear gain over the historical average.
