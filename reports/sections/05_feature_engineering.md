# 5. Feature engineering

*Author: Participant 2. Slide 5. Notebook: `notebooks/03_feature_engineering.ipynb`.*

Everything that is fitted in this step (rare-category lists, the smoothing strength, feature selection, PCA)
is fitted on the train split only. The test split was not used for any decision.

## Time split

Orders are split by purchase date, because the model will score orders placed after the ones it was trained on.

| split | orders | share | purchase dates | bad reviews |
|---|---|---|---|---|
| train | 66,865 | 69.8% | 2016-09-15 to 2018-04-14 | 13.9% |
| validation | 14,549 | 15.2% | 2018-04-15 to 2018-06-20 | 10.8% |
| test | 14,410 | 15.0% | 2018-06-21 to 2018-08-29 | 9.6% |

## New features

| feature | definition | reason |
|---|---|---|
| `distance_km` | haversine distance between the seller's and the customer's zip-prefix centres | long routes are slower and riskier |
| `freight_ratio` | `freight_total / (price_total + freight_total)` | expensive delivery of a cheap item raises expectations |
| `same_state` | 1 if customer and seller are in the same state | cross-state delivery causes most delays |
| `multi_seller` | 1 if the order has items from several sellers | hypothesis H4 |
| `seller_hist_rating` | smoothed mean score of the seller's earlier reviews | some sellers are consistently worse |
| `seller_hist_n` | number of the seller's earlier reviews | how reliable the rating is |

## `seller_hist_rating` without leakage

A seller's average score computed over all of their orders contains the current order's own score and scores
from the future. Our version avoids both:

1. For an order delivered at time *t*, only **other** orders of the same seller are used, and only those whose
   review was already answered before *t*. The answer time is the moment a score becomes known.
2. The order's **own** review is always excluded. This matters because 4.9% of reviews are answered before the
   delivery.
3. The mean is **smoothed**: `(sum of scores + m · μ) / (n + m)`, where μ is the running mean of all reviews
   known before *t*. A new seller (3.6% of orders) gets μ; a seller with one bad review is not treated like a
   seller with a hundred. The strength *m* = 50 was chosen on train by PR-AUC.

Two checks confirm it. The fast implementation matches a literal row-by-row recomputation on 300 of 300 random
orders. And the naive seller average looks much better than it should: validation PR-AUC 0.226 against 0.163
for the leak-free version. That difference of 39% is pure leakage.

![seller_hist_rating](../figures/03_seller_hist_rating.png)

On train the share of bad reviews falls from 46% for sellers rated below 3.6 to 8% for sellers rated above 4.4.

## Categorical encoding

`customer_state`, `seller_state`, `main_category` and `payment_type` are one-hot encoded. Levels with less than
1% of the train orders are merged into `other` first (27 → 13 states, 22 → 6 seller states, 73 → 22 categories),
which gives 49 one-hot columns instead of 127.

## Feature selection

* **By rule:** ids, raw dates, review columns (leakage) and high-cardinality columns (zip code, city) are not
  features.
* **Redundancy** (Spearman |ρ| ≥ 0.9 on train): the three raw monetary columns are removed in favour of their
  log versions; `log_price_total` is removed (ρ = 0.99 with `log_payment_total`); `multi_seller` is removed
  (the same information as `n_sellers`).
* **Relevance** (mutual information with the target on train): `n_payments`, `uses_voucher` and `payment_type`
  carry almost no information (under 0.06% of the target entropy) and are removed.

**Retained: 73 model inputs**, 29 numeric features and 44 one-hot columns of 3 categorical variables. The
delivery features dominate (`delay_days`, `is_late`, `actual_days`, `transit_days`: 12–18% of the target
entropy each). `seller_hist_rating` is fifth of 36 candidates and the strongest feature that is not about
delivery time.

![Mutual information](../figures/03_mutual_information.png)

## PCA

PCA was tested on the 29 numeric features and **is not used**:

* it does not compress: the first component explains 15% of the variance and 22 of 29 components are needed
  for 95%, because the retained features are only weakly correlated;
* it does not help: a logistic regression on 22 components reaches a validation PR-AUC of 0.326 against 0.331
  on the original features, and less with fewer components (0.304 with 5);
* components are mixtures of all features, so feature importance and SHAP would no longer describe real order
  properties; tree models do not need decorrelated inputs.

The projection on the first two components is still informative: good and bad orders overlap almost completely,
so the classes cannot be separated by one or two linear combinations of the features.

## Output

`data/processed/orders_clean_final.parquet`: all v0 columns unchanged, the new features, the one-hot columns
and `split` (95,824 rows, 115 columns). `data/processed/data_dictionary_final.csv` marks the 73 model inputs
with `model_use == "feature"` and gives the reason for every removed column.
