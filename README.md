# Forecasting U.S. GDP Growth

**[Read the written research paper (PDF)](reports/Final%20Project%20Econ%20424.pdf)** · **[Portfolio](https://sites.google.com/view/thuccao)**

Do 24 macroeconomic series and shrinkage methods forecast U.S. GDP growth better than simple rules?
Six models are compared one and four quarters ahead, in a pseudo out-of-sample exercise that runs
from 2015Q1 to 2026Q1 (45 forecasts per horizon).

## Answer

**Not better than the historical average.** The larger models look strong against a random walk, but
that benchmark is weak because GDP growth reverts to its mean. The naive mean is as good or better at
both horizons.

| Model | MSFE, 1 quarter | Relative to random walk | MSFE, 4 quarters | Relative to random walk |
|---|---:|---:|---:|---:|
| **Naive mean** | **3.05** | **0.39** | **3.03** | **0.47** |
| Random walk | 7.77 | 1.00 | 6.43 | 1.00 |
| Random walk with drift | 7.82 | 1.01 | 6.62 | 1.03 |
| PCA diffusion index (3 factors) | 5.62 | 0.72 | 3.15 | 0.49 |
| Ridge | 7.88 | 1.01 | 3.03 | 0.47 |
| Lasso | 9.73 | 1.25 | 3.05 | 0.47 |

- **Four quarters ahead**, Ridge cuts the error by about 53% against the random walk, and so does the
  naive mean.
- **One quarter ahead**, only the diffusion index beats the random walk among the larger models.
  Ridge ties with it and Lasso is worse.
- **2020 dominates the errors.** Without 2020 targets the one-quarter MSFE falls from 3.05 to 0.17 for
  the naive mean, and it still leads. See `results/results_table_excluding_2020.csv`.

![Relative MSFE](figures/03_relative_msfe.png)
![Forecasts four quarters ahead](figures/04_forecasts_h4.png)

## Method

- **Target:** quarterly log growth of real GDP (`GDPC1`).
- **Predictors:** 24 FRED series on output, jobs, prices, interest rates, money, housing, sentiment and
  oil, averaged to quarters and transformed to be stationary.
- **Design:** expanding window. At each quarter the scaler, the principal components and the penalty
  parameters are re-estimated with data available up to the forecast origin.
- **Forecasts:** direct *h*-step regressions, so errors do not accumulate.
- **Factors:** the first three components explain 63% of the panel's variance.

![Scree plot](figures/02_scree.png)

## Limitations

- The data are today's revised values, not the figures published at the time. A real-time exercise
  would need ALFRED vintages.
- No lags of GDP growth are included, and no formal test of equal forecast accuracy is reported.
- 45 forecasts per horizon is a small sample, and COVID-19 weighs heavily on it.

## Run it

```bash
git clone https://github.com/DuyThucCao/gdp-growth-forecasting.git
cd gdp-growth-forecasting
pip install -r requirements.txt

python src/run_forecasting_experiment.py             # reproduces the table from the saved panel
python src/run_forecasting_experiment.py --refresh   # downloads the panel from FRED again
```

## Repository

```text
src/run_forecasting_experiment.py    full experiment
notebooks/FinalProject_GDP.ipynb     course notebook with the same logic
data/panel_cleaned.csv               target and 24 transformed predictors
results/                             scores, forecasts, errors
figures/                             charts
reports/                             written paper (Economics 424, Rutgers University)
```

## License

MIT
