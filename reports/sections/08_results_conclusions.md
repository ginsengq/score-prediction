# 8. Results and conclusions

*Author: Participant 2 (feature importance: Participant 1). Slides 12–15. Notebook: `notebooks/06_error_analysis.ipynb`.*

> **Draft.** The parts marked `…` depend on `predictions_test.csv` from `05_evaluation` and are filled in after
> `06_error_analysis` is run on it (numbers are saved to `reports/tables/06_error_summary.csv`). The answers to
> the hypotheses, the limitations and the improvements below are final.

## Final model and its result

The final model is **XGBoost** (606 trees of depth 2), chosen on validation in `05_evaluation`: it is tied with
Random Forest on PR-AUC (0.372 against 0.371) and overfits much less. On the test split (14,410 orders placed from
2018-06-21, 9.5% bad reviews):

| | PR-AUC | ROC-AUC | recall in top 10% | precision in top 10% | lift |
|---|---|---|---|---|---|
| baseline: ranking by delay days | 0.223 | 0.572 | 23.7% | 22.6% | 2.4 |
| rule "bad if late" (flags 4.2% of orders) | – | – | 20.0%\* | 45.5%\* | 4.8\* |
| **final model: XGBoost** | **0.327** | **0.717** | **36.0%** | **34.4%** | **3.6** |
| Random Forest (for comparison) | 0.333 | 0.719 | 36.4% | 34.8% | 3.6 |

\* at the 4.2% of orders the rule flags. All models: `reports/tables/05_test_metrics.csv`.

**By checking the 10% of delivered orders with the highest predicted risk, customer support reaches 36.0% of the
customers who go on to leave a bad review** (496 of 1,376); 34.4% of the checked orders are real bad reviews,
3.6 times more than in a random 10%, and about half as many again as ranking by delay finds (23.7%).
Among customers who had not yet written their review at the moment of delivery, the figure is …%.

## Most important features

*Participant 1: feature importance and SHAP from `05_evaluation`.*

SHAP values of the final model, computed exactly by XGBoost (TreeSHAP) for all test orders, split each prediction
into one contribution per feature. **Delivery time dominates:** `actual_days` (mean |SHAP| 0.32) and `delay_days`
(0.28) are the two strongest variables. The effect of delay is a threshold, as in H1: arriving early or on time
slightly lowers the risk, and from the first day late the contribution jumps, levelling off after a week at about
+2.1 log-odds (the odds of a bad review about 8 times higher). Next come the **number of items** (0.22, several
items add +0.4 to +1.2 log-odds) and the **seller's past rating** (0.17, almost linear: about +0.8 for sellers rated
3.5, −0.35 above 4.3). An order from **several sellers** is rare but adds about +1 log-odds. Location, freight and
package size add small corrections; customer state (0.020) and product category (0.010) are weak. Logistic
regression agrees on the top features and their direction: `is_late`, `actual_days`, `n_items`, `transit_days`,
`delay_days` and `n_sellers` raise the risk, `seller_hist_rating` lowers it.

![SHAP summary](../figures/05_shap_summary.png)

## Successful and incorrect predictions

* **Caught.** … *(expected from validation: mostly late orders and orders from several sellers; in their
  comments customers write that the order has not arrived or arrived incomplete)*
* **Missed.** … *(expected: almost all delivered on time; the comments are about a wrong, defective or
  poor-quality product, which no order-level feature describes)*
* **False alarms.** … *(expected: late or multi-item orders whose customers still gave 3–5 stars)*

![Complaint themes](../figures/06_complaint_themes.png)

## Answers to the hypotheses

| | answer | evidence |
|---|---|---|
| **H1** late delivery | **Yes, strongly.** | 62.4% bad reviews among late orders against 9.3% on time, 6.7 times more (χ² = 15,059, p < 1e-300). The effect is a threshold: no reward for arriving early, 32% bad reviews at 1–3 days late, about 80% beyond a week. |
| **H2** customer state | **Yes, but weakly, and mostly through delivery.** | ANOVA F = 30.1, p = 2e-147, η² = 0.008; 71 of 351 state pairs differ (Tukey). State mean scores follow the share of late orders (ρ = −0.88); among on-time orders η² falls to 0.0015. |
| **H3** product category | **Yes, but weakly.** | ANOVA F = 22.3, p = 3e-58, η² = 0.004. The 15 largest categories range from 10.9% to 15.8% bad reviews. |
| **H4** several sellers | **Yes, strongly, for a small group.** | 47.2% bad reviews against 12.3%, 3.8 times more (χ² = 1,352, p = 5e-296), but only 1.3% of orders. Not a delay effect: these orders are almost never late by the dates. Several items from one seller are also riskier (23.6% against 11.3% for one item). |

In the model: delay (H1) and several sellers (H4) keep their role when all features are used together, as two of
the strongest effects, while state (H2) and category (H3) add almost nothing once delivery time and seller history
are known, which supports the finding that their effect goes mostly through delivery.

## Limitations

1. **Some reviews are written before delivery.** 4.9% of orders, holding 29.7% of all bad reviews, were reviewed
   before the parcel arrived, because the survey is sent around the promised date. For these customers a
   prediction at delivery is too late to prevent the review.
2. **The cause of most bad reviews is not in the data.** Two thirds of unhappy customers received their order on
   time. A wrong, defective or disappointing product leaves no trace in order-level data, so recall has a ceiling
   that no model on these features can pass.
3. **One delivery date per order.** An order with several parcels is marked delivered once; partial delivery is
   invisible, although it is a frequent complaint.
4. **One period, one platform.** Data covers 2016–2018. The monthly share of bad reviews moved between 9% and 21%,
   and the test period (10 weeks in summer 2018) is calmer than the training period, so results on a turbulent
   period such as November may differ.
5. **Only reviewed, delivered orders.** Orders that were never delivered (3%, mostly bad reviews) and delivered
   orders without a review (0.7%) are excluded. Customers who review may differ from those who stay silent.
6. **The score is subjective, and the tests show association, not causes.** A 2-star and a 3-star review can
   describe the same experience; state and category effects are largely explained by delivery.
7. **Seller history is approximate.** It uses the main seller of the order only, and 3.6% of orders come from
   sellers with no earlier review.

## Future improvements

1. **Score earlier.** Run the model when the promised date passes without delivery, not only at delivery. This
   reaches the customers of limitation 1 while the review can still be prevented.
2. **Track deliveries per item.** With per-parcel delivery events the model could see a partial delivery, the
   main complaint of multi-seller orders.
3. **Add product and seller history built the same leak-free way:** past rating of the product, the seller's
   past share of late hand-overs, past complaints by category. This targets the "wrong or defective product"
   reviews the current model misses.
4. **Use the texts of past reviews** of the same seller or product (complaint themes from TF-IDF) as history
   features. The current order's own text can never be used.
5. **Validate on several periods** (rolling-origin split) and monitor drift, retraining when the share of late
   orders changes.
6. **Choose the share of checked orders by cost.** Compare the cost of a support contact with the value of a
   prevented bad review, and confirm the effect of contacting customers with an A/B test.
