# Model results: summary for the dashboard and the slides

*Participant 1, from `notebooks/04_modeling.ipynb` and `notebooks/05_evaluation.ipynb`. All numbers below are
saved in `reports/tables/04_*`, `05_*` and `05_summary.json`.*

## Final model

**XGBoost** (606 trees of depth 2, learning rate 0.03), trained on orders bought before 2018-04-15 and chosen on
the validation period (2018-04-15 to 2018-06-20). It is tied with Random Forest on validation (PR-AUC 0.372
against 0.371). XGBoost was chosen because it overfits much less: its PR-AUC gap between training orders and
held-out orders from the same period is 0.002, against 0.047 for Random Forest. It also gives exact SHAP
explanations for each order.

## Model comparison

Validation was used to choose the model; the test split (14,410 orders from 2018-06-21 to 2018-08-29,
1,376 bad reviews = 9.5%) was scored once at the end.

| model | val PR-AUC | test PR-AUC | test ROC-AUC | test recall, top 10% | test precision, top 10% | test lift |
|---|---|---|---|---|---|---|
| **XGBoost (final)** | **0.372** | **0.327** | **0.717** | **36.0%** | **34.4%** | **3.6** |
| Random Forest | 0.371 | 0.333 | 0.719 | 36.4% | 34.8% | 3.6 |
| Logistic regression | 0.334 | 0.299 | 0.705 | 35.6% | 34.0% | 3.6 |
| SVM (RBF) | 0.322 | 0.289 | 0.687 | 35.0% | 33.4% | 3.5 |
| Baseline: ranking by delay days | 0.252 | 0.223 | 0.572 | 23.7% | 22.6% | 2.4 |
| Rule "bad if late" (flags only 4.2% of orders) | | | | 20.0%\* | 45.5%\* | 4.8\* |

\* at the 4.2% of test orders the rule flags, not at 10%.

Random Forest is slightly ahead on test (5 more caught orders out of 1,376). The final model was fixed on
validation before the test was opened, and a difference that small is noise: the two ensembles perform the same.

## Headline numbers (test)

* **PR-AUC 0.327** (a random ranking would score 0.095, the share of bad reviews).
* **Checking the 10% of orders with the highest risk (1,441 orders) reaches 36.0% of the unhappy customers
  (496 of 1,376).** 34.4% of the checked orders are real bad reviews, 3.6 times more than in a random 10%.
* Ranking by delay reaches 23.7%: the model finds about half as many again (+52%) for the same amount of work.
* Other budgets: top 5% of orders → 27.0% of bad reviews (precision 51.5%), top 20% → 48.6%, top 30% → 58.4%.

## Confusion matrix (test, top 10% flagged)

| | not flagged | flagged |
|---|---|---|
| **good review** | 12,089 correctly not flagged | 945 false alarms |
| **bad review** | 880 missed | 496 caught |

54% of the caught unhappy customers had a late order, against 1% of the missed ones: the model catches delivery
problems; the bad reviews it misses come from orders delivered on time (wrong, defective or poor-quality product,
see `06_error_analysis`).

## Risk deciles (test)

| risk decile | 1 (top 10%) | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| share of bad reviews | 34.4% | 12.0% | 9.4% | 8.3% | 7.9% | 5.5% | 4.4% | 5.4% | 3.5% | 4.6% |
| mean predicted risk | 37.6% | 13.6% | 9.9% | 8.5% | 7.5% | 6.8% | 6.2% | 5.7% | 5.1% | 4.2% |

The predicted risk is close to the real share of bad reviews, so `risk_score` can be read as a probability.

## What drives the risk (XGBoost, mean |SHAP| on test)

| # | variable | mean \|SHAP\| | effect |
|---|---|---|---|
| 1 | `actual_days` (days from purchase to delivery) | 0.32 | longer → riskier |
| 2 | `delay_days` (delivered minus promised date) | 0.28 | from the first day late the risk jumps; after a week the odds of a bad review are about 8 times higher |
| 3 | `n_items` | 0.22 | several items → riskier |
| 4 | `seller_hist_rating` (seller's past rating) | 0.17 | lower rating → riskier |
| 5 | `customer_lng` | 0.06 | location |
| 6 | `n_sellers` | 0.04 | rare, but an order from several sellers adds about +1 to the log-odds |
| 7 | `is_late` | 0.04 | late → riskier |
| 8 | `seller_lat` | 0.04 | location |
| 9 | `handling_days` (payment approval to hand-over to carrier) | 0.04 | longer → riskier |
| 10 | `log_freight_total` | 0.03 | higher freight → slightly riskier |

Customer state (0.020) and product category (0.010) matter little once delivery time and seller history are known.
Logistic regression agrees: `is_late`, `actual_days`, `n_items`, `transit_days`, `delay_days`, `n_sellers` raise
the risk, `seller_hist_rating` lowers it. Full table: `reports/tables/05_feature_importance.csv`.

## Files

| file | what it is |
|---|---|
| `data/processed/predictions_test_dashboard.csv` | **for Power BI**: one row per test order, final model only (columns below) |
| `data/processed/predictions_test.csv` | for `06_error_analysis`: `order_id`, `y_true`, one score column per model (`baseline_delay_days`, `logreg`, `random_forest`, `xgboost`, `svm`; the SVM column is a decision value, not a probability) |
| `reports/tables/05_test_metrics.csv` | model comparison on test (table above) |
| `reports/tables/05_confusion_matrix_test.csv`, `05_test_deciles.csv`, `05_test_budgets.csv` | confusion matrix, deciles, budgets |
| `reports/tables/05_feature_importance_by_variable.csv` | mean \|SHAP\| per variable |
| `reports/tables/05_summary.json` | all headline numbers in one file |

Columns of `predictions_test_dashboard.csv`:

| column | meaning |
|---|---|
| `order_id`, `purchase_date` | order and purchase date (2018-06-21 to 2018-08-29) |
| `customer_state`, `seller_state`, `main_category` | customer state, state of the main seller, main product category |
| `n_sellers`, `is_late`, `delay_days`, `seller_hist_rating` | number of sellers, late flag, delivered minus promised date in days (negative = early), seller's rating before this order |
| `review_score`, `bad_review` | the actual review (1–5) and `bad_review = 1` if 1–2 stars |
| `risk_score` | predicted probability of a bad review (XGBoost) |
| `risk_rank`, `risk_decile` | 1 = highest risk; decile 1 = the 10% highest-risk orders |
| `flagged_top10` | 1 = in the top 10% (same orders as `risk_decile = 1`) |
| `outcome` | `caught`, `missed`, `false alarm`, `correctly not flagged` (the cell of the confusion matrix) |

Possible DAX measures (table name `predictions_test_dashboard`):

```DAX
Orders = COUNTROWS(predictions_test_dashboard)
Bad reviews = SUM(predictions_test_dashboard[bad_review])
Flagged = SUM(predictions_test_dashboard[flagged_top10])
Caught = CALCULATE([Orders], predictions_test_dashboard[outcome] = "caught")
Recall top 10% = DIVIDE([Caught], [Bad reviews])
Precision top 10% = DIVIDE([Caught], [Flagged])
Lift = DIVIDE([Precision top 10%], DIVIDE([Bad reviews], [Orders]))
```

PR-AUC and ROC-AUC cannot be recomputed from slicers in Power BI; show them as fixed values from
`05_test_metrics.csv`.

## Figures for the slides

| figure | content |
|---|---|
| `reports/figures/04_val_curves.png` | precision–recall curves and caught-vs-checked curves on validation, all models |
| `reports/figures/05_learning_curves.png` | learning curves (overfitting check) |
| `reports/figures/05_test_curves.png` | test: precision–recall, caught vs checked, bad-review share by risk decile |
| `reports/figures/05_confusion_matrix_test.png` | confusion matrix at the top 10% |
| `reports/figures/05_shap_summary.png`, `05_feature_importance.png`, `05_shap_dependence.png` | feature importance and SHAP |
