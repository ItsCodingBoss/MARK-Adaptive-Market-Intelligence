# MARK — Adaptive Market Intelligence

A research system for predicting the next-day direction of the **NIFTY 50** index, built around one rule: every model has to beat a simple baseline on data it has never seen, or it doesn't get promoted.

![NIFTY 50 closing price, 2011 to 2026](docs/images/nifty50_price_trend.png)

## Problem

Can technical features computed from daily price data predict whether NIFTY 50 will close higher tomorrow than today?

This is a hard problem on purpose. Daily index returns are close to random, so the interesting work is in honest evaluation: building a pipeline that can tell a real edge from noise.

## Data

- **Source:** Yahoo Finance (`^NSEI`), daily OHLCV, October 2011 to October 2026
- **Ingestion:** incremental download with a 7-day overlap, duplicate removal and atomic file writes (`src/mark/data_engine/`)
- **Validation:** invalid and duplicate dates, impossible OHLC relationships and zero or negative prices are caught before any file is saved
- **Target:** `target_up = 1` if the next trading day's close is higher than today's close, otherwise `0`

Raw and processed data are not committed (see `.gitignore`); the ingestion script rebuilds them.

## Approach

1. **Feature engineering** (`src/mark/feature_engine/feature_engineering.py`), 10 features:
   daily, 5-day and 10-day returns; 10- and 20-day moving averages; 10- and 20-day volatility; 14-day RSI; and price distance from each moving average.
2. **Chronological split** (no shuffling, so the model never sees the future):

   | Split | Rows | Period |
   |---|---:|---|
   | Train | 2,563 | 2011-11-03 to 2022-04-27 |
   | Validation | 548 | 2022-04-28 to 2024-07-19 |
   | Test (held back) | 550 | 2024-07-22 to 2026-10-08 |

   The last row of each split is dropped so a target can't leak across the boundary. The test period stays untouched until model selection is finished.
3. **Baselines first:** a majority-class baseline (always predict the most common training class, which is UP) and a class-frequency probability baseline.
4. **Model:** Logistic Regression with standard scaling (`src/mark/prediction_engine/`), evaluated with accuracy, balanced accuracy, precision, recall, F1, Brier score and log loss.

## Results (validation set, experiment EXP-001)

| Metric | Majority baseline | Logistic Regression |
|---|---:|---:|
| Accuracy | 56.20% | 57.30% |
| Balanced accuracy | 50.00%* | 52.26% |
| Brier score (lower is better) | 0.24680 | 0.24545 |
| Log loss (lower is better) | 0.68675 | 0.68405 |

\*Always predicting one class gives 50% balanced accuracy by definition. The Brier score and log loss baselines use the training class frequencies.

**What this means:** the model is only about 1 point better than always guessing UP. It predicted UP on 91% of validation days, and its probabilities for real UP days and real DOWN days overlap almost completely (median 53.8% vs 53.0%). A threshold sweep raised balanced accuracy to 55.7% at a 0.55 cutoff, but that was tuned on a single validation period, so I didn't adopt it.

**Decision:** keep Logistic Regression as the reference model; don't promote it. Full write-up: [`experiments/reports/EXP-001_logistic_regression_baseline.md`](experiments/reports/EXP-001_logistic_regression_baseline.md).

## How to run

The scripts currently expect the project at `~/MARK`.

```bash
git clone https://github.com/ItsCodingBoss/MARK-Adaptive-Market-Intelligence.git ~/MARK
cd ~/MARK
python -m venv .venv && source .venv/bin/activate
pip install pandas numpy scikit-learn yfinance matplotlib
pip install -e .

python -m mark.data_engine.ingestion_coordinator      # download NIFTY 50 data
python -m mark.data_engine.clean_nifty_data           # clean and validate
python -m mark.feature_engine.feature_engineering     # build features and splits
python -m mark.prediction_engine.logistic_regression_model   # train and evaluate
```

Exploratory analysis (return distribution, volatility regimes, feature correlations) is in [`notebooks/01_data_exploration.ipynb`](notebooks/01_data_exploration.ipynb).

## Project structure

```
src/mark/
├── data_engine/          # ingestion, cleaning, validation
├── feature_engine/       # technical features, target, chronological split
├── prediction_engine/    # baselines, logistic regression, evaluation, thresholds
├── visualization_engine/ # price charts
└── security_engine/      # file checks for incoming data (in progress)
experiments/reports/      # one write-up per experiment
notebooks/                # exploratory data analysis
```

## Next steps

1. Audit target alignment and check for data leakage
2. Study how results change across market regimes (calm vs high-volatility periods)
3. Train Random Forest on the same split and compare against the same baselines
4. Only then evaluate the chosen model once on the held-back test period

## Long-term vision

MARK is designed around a loop: **Predict → Evaluate → Investigate → Experiment → Learn → Improve**. The goal is a system that records why its predictions succeed or fail, tests new hypotheses against evidence, and keeps what it learns, rather than a single model tuned to look good on one chart.

## Tech stack

Python · Pandas · NumPy · scikit-learn · yfinance · Matplotlib · Jupyter · Git
