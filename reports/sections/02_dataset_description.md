# 2. Dataset description

*Author: Participant 3. Slide 3.*

> **Template from Participant 2.** Replace every `…` with a number from the raw CSV files in `data/raw/`
> and delete this note and the "How to fill" boxes before the report is assembled. The numbers already written
> below come from `01_data_preparation` and `data/processed/`, so they do not need to be recomputed.
> Target length: about half a page of text plus two tables.

## Source

* **Dataset:** Brazilian E-Commerce Public Dataset by Olist.
* **Link:** <https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce>
* **Publisher and licence:** Olist (a Brazilian marketplace), published on Kaggle under CC BY-NC-SA 4.0.
* **Period:** orders placed from September 2016 to August 2018.
* **Form:** 9 CSV files that form a relational database; customers and sellers are anonymised.

## The 9 tables

> **How to fill.** Run this in a notebook cell or a script from the repository root and copy the numbers:
>
> ```python
> import pandas as pd
> from pathlib import Path
>
> for f in sorted(Path("data/raw").glob("*.csv")):
>     t = pd.read_csv(f)
>     print(f.name, len(t), t.shape[1],
>           t.select_dtypes("number").shape[1], t.select_dtypes("object").shape[1],
>           int(t.isna().sum().sum()), int(t.isna().any().sum()), int(t.duplicated().sum()))
> ```
>
> "Dates" are the text columns whose names end in `_date`, `_timestamp` or `_at`; count them by hand.

| table | one row is | rows | columns | numeric | text / id | dates | columns with missing values | duplicate rows |
|---|---|---|---|---|---|---|---|---|
| `orders` | an order | 99,441 | … | … | … | … | … | … |
| `customers` | a customer of one order | … | … | … | … | … | … | … |
| `order_items` | an item in an order | … | … | … | … | … | … | … |
| `order_payments` | a payment record | … | … | … | … | … | … | … |
| `order_reviews` | a review | … | … | … | … | … | … | … |
| `products` | a product | … | … | … | … | … | … | … |
| `sellers` | a seller | … | … | … | … | … | … | … |
| `geolocation` | a point of a zip prefix | … | … | … | … | … | … | … |
| `category_translation` | a category name | … | … | … | … | … | … | … |

Write one or two sentences under the table: which table is the largest, where the missing values are
(review texts, delivery dates of undelivered orders, product attributes) and where the duplicates are
(`geolocation`).

## How the tables are linked

> **How to fill.** Insert a screenshot of the Power BI model view (`reports/figures/02_schema.png`) and keep the
> list below.

* `orders.customer_id` → `customers.customer_id`
* `orders.order_id` → `order_items`, `order_payments`, `order_reviews` (one order has many items, payments and
  sometimes several reviews)
* `order_items.product_id` → `products.product_id`; `order_items.seller_id` → `sellers.seller_id`
* `products.product_category_name` → `category_translation.product_category_name`
* `customers.customer_zip_code_prefix`, `sellers.seller_zip_code_prefix` → `geolocation.geolocation_zip_code_prefix`

## The modelling table

After `01_data_preparation` joins and aggregates the 9 tables, and `03_feature_engineering` adds features:

| | |
|---|---|
| Records | 95,824 delivered orders with a review (one row = one order) |
| Columns in `orders_clean_v0` | 55 |
| Columns in `orders_clean_final` | see `data/processed/data_dictionary_final.csv` |
| Target | `bad_review` = 1 if `review_score` ≤ 2 |
| Feature types | numeric (prices, weights, counts, durations, coordinates), binary flags, categorical (state, category, payment type); dates and ids are not features |
| Missing values | at most 1.4% in any column (product page attributes); see notebook `02`, section 1 |

Every column, its type, its number of missing values and whether it may be a model feature is listed in
`data/processed/data_dictionary_final.csv`.

## Review scores and class distribution

> **How to fill.** The raw distribution comes from `olist_order_reviews_dataset.csv`
> (`review_score.value_counts(normalize=True)`). The second row is already known.

| | 1 star | 2 stars | 3 stars | 4 stars | 5 stars | bad (1–2) |
|---|---|---|---|---|---|---|
| all raw reviews | … | … | … | … | … | 14.7% |
| delivered orders (modelling table) | see figure `02_target.png` | | | | | 12.8% |

The classes are imbalanced, about 1 bad review to 7 good ones. This is why the project uses PR-AUC and recall in
the top 10% instead of accuracy: a model that always answers "good" would be 87% accurate and useless.

Orders that were never delivered (3% of all orders) are excluded from the modelling table: 70–93% of them get a
bad review, but there is no delivery moment at which a prediction could be made
(`data/processed/order_status_summary.csv`).
