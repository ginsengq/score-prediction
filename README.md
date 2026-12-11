# Predicting bad reviews for Olist orders

Data Mining final project, KBTU. Classification: will a delivered order get a 1–2 star review?

## Team

| Participant | Role | Notebooks / deliverables |
|---|---|---|
| Participant 1 (lead) | data preparation, models, evaluation | `01`, `04`, `05`, README |
| Participant 2 | EDA, hypothesis tests, features, error analysis | `02`, `03`, `06`, report |
| Participant 3 | dataset description, Power BI dashboard, presentation | `dashboard/`, `presentation/` |

Names go here before submission.

## Problem

About 13% of delivered orders on the Olist marketplace end with a 1–2 star review. A review arrives only after
the order is delivered; if the marketplace can predict at the moment of delivery which orders are at risk, customer
support can contact those customers first. The goal is a model that ranks delivered orders by risk, so that
checking the top 10% of orders catches as many unhappy customers as possible.

* Target: `bad_review = review_score <= 2`. One row = one delivered order.
* Features: only information known at the moment of delivery (no review text, no review dates).
* Main metrics: PR-AUC and recall among the top 10% of orders by predicted risk.

Problem statement, objectives and hypotheses: [reports/sections/01_problem_definition.md](reports/sections/01_problem_definition.md).

## Dataset

Brazilian E-Commerce Public Dataset by Olist, Kaggle:
<https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce> (CC BY-NC-SA 4.0).
~100k orders from 2016–2018 in 9 relational tables: orders, customers, order items, payments, reviews, products,
sellers, geolocation, category name translation.

## Setup

Python 3.11.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Download the 9 CSV files into `data/raw/` (not committed to git), either by hand from the Kaggle page or with the
Kaggle API (needs `~/.kaggle/kaggle.json`):

```bash
kaggle datasets download -d olistbr/brazilian-ecommerce -p data/raw --unzip
```

## Run order

Run the notebooks from top to bottom, in this order. Each notebook reads the previous one's output from
`data/processed/`.

| # | notebook | owner | reads | writes |
|---|---|---|---|---|
| 1 | `notebooks/01_data_preparation.ipynb` | P1 | `data/raw/*.csv` | `orders_clean_v0.parquet`, `data_dictionary.csv`, `review_texts.csv`, `order_status_summary.csv` |
| 2 | `notebooks/02_eda_hypotheses.ipynb` | P2 | `orders_clean_v0.parquet` | figures, test results |
| 3 | `notebooks/03_feature_engineering.ipynb` | P2 | `orders_clean_v0.parquet` | `orders_clean_final.parquet` (with `split` column), `data_dictionary_final.csv` |
| 4 | `notebooks/04_modeling.ipynb` (~15 min) | P1 | `orders_clean_final.parquet` | tuned models in `models/` (git-ignored), `reports/tables/04_*` |
| 5 | `notebooks/05_evaluation.ipynb` (~3 min) | P1 | `orders_clean_final.parquet`, models | `predictions_test.csv` (for 06), `predictions_test_dashboard.csv` (for Power BI), `reports/tables/05_*` |
| 6 | `notebooks/06_error_analysis.ipynb` | P2 | `predictions_test.csv`, `review_texts.csv` | error analysis |

The Power BI dashboard `dashboard/olist_reviews.pbix` reads `data/processed/`. Model results for the dashboard and the slides are summarised in [reports/model_results.md](reports/model_results.md).

## File structure

```
score-prediction/
├── data/
│   ├── raw/                  # 9 Kaggle CSVs (git-ignored)
│   └── processed/            # shared tables passed between notebooks
├── notebooks/                # 01–06, one owner per notebook
├── models/                   # fitted pipelines from 04 (git-ignored, re-created by 04)
├── src/
│   ├── preprocessing.py      # IQRClipper: IQR clipping fitted on train inside a pipeline
│   └── metrics.py            # PR-AUC, ROC-AUC, recall / precision / lift in the top 10%
├── reports/
│   ├── sections/             # report sections, one file per section
│   ├── figures/              # figures saved by the notebooks
│   └── tables/               # result tables saved by the notebooks
├── dashboard/                # Power BI
├── presentation/             # slides
├── requirements.txt
└── README.md
```

## Team rules

* `random_state = 42` everywhere.
* Only information known at the moment of delivery goes into the model; see `model_use` in
  `data/processed/data_dictionary_final.csv`.
* The seller rating uses only reviews known before the current order was delivered.
* Scalers, clipping fences, SMOTE and hyperparameter search are fitted on the train split only.
* The test split is opened once, by the lead, at the end of model selection.
* One notebook, one owner, to avoid git conflicts.

## Team contribution statement

*Filled in before submission.*
