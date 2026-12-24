# Data

`panel_cleaned.csv` is the quarterly panel used in the experiment: real GDP growth (`y`) and 24
transformed FRED series. `python src/run_forecasting_experiment.py --refresh` rebuilds it from FRED.
A rebuilt panel can differ slightly because FRED revises its series.
