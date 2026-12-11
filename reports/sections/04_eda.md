# 4. Exploratory data analysis

*Author: Participant 2. Slides 6, 7. Notebook: `notebooks/02_eda_hypotheses.ipynb`.*

The analysis uses `orders_clean_v0`: 95,824 delivered orders with a review and 55 columns (35 numeric,
12 text or categorical, 8 dates). Missing values are rare, at most 1.4% in any column.

## Summary statistics and distributions

| feature | median | mean | 95th percentile | skew |
|---|---|---|---|---|
| `price_total`, BRL | 86.3 | 136.8 | 399.0 | 9.8 |
| `freight_total`, BRL | 17.2 | 22.8 | 54.7 | 12.4 |
| `promised_days` | 23.2 | 23.7 | 38.4 | 0.9 |
| `actual_days` | 10.2 | 12.5 | 29.1 | 3.8 |
| `delay_days` (delivered − promised) | −12 | −11.9 | 3 | 1.9 |
| `n_items` | 1 | 1.14 | 2 | 7.3 |

A typical order is one item for about 86 BRL, promised in 23 days and delivered in 10, that is 12 days before
the promised date; 6.7% of orders are late. Money, weight and duration features are strongly right-skewed
(skew from 4 to 12), which is why the log versions from §3 are used for linear models.

**Target.** 12.8% of orders get 1–2 stars (6.8 good orders to 1 bad). The scores are polarised: 59.2% of
customers give 5 stars, 9.8% give 1 star and only 3.0% give 2 (figure `02_target.png`).

## Correlation analysis

Spearman correlation is used because the features are skewed (figure `02_correlation.png`).

* **With the target:** `is_late` 0.40, `actual_days` 0.21, `delay_days` 0.18, `transit_days` 0.18, `n_items`
  0.14, `n_sellers` 0.12. Everything else is below 0.12. Product-page and payment attributes are close to zero.
* **Between features:** `price_total` and `payment_total` (0.99), `actual_days` and `transit_days` (0.89),
  `n_payments` and `uses_voucher` (0.79), weight and volume (0.78). These pairs are handled in §5.

## Hypothesis tests

All tests use α = 0.05. With about 96 thousand orders almost any difference is statistically significant, so
each test is reported with an effect size. Because `review_score` is ordinal and skewed, each ANOVA was repeated
with Welch's ANOVA (unequal variances) and the Kruskal–Wallis test; all three agree.

| hypothesis | test | statistic | p-value | effect size | result |
|---|---|---|---|---|---|
| H1 late delivery × bad review | chi-square, df = 1 | χ² = 15,059 | < 1e-300 | risk ratio 6.7 [6.6, 6.9], Cramér's V 0.40 | confirmed, large effect |
| H2 customer state → score | ANOVA, df = 26; 95,797 | F = 30.1 | 2e-147 | η² = 0.008; Tukey: 71 of 351 pairs differ | confirmed, small effect |
| H3 category (top 15) → score | ANOVA, df = 14; 75,538 | F = 22.3 | 3e-58 | η² = 0.004; Tukey: 46 of 105 pairs differ | confirmed, small effect |
| H4 several sellers × bad review | chi-square, df = 1 | χ² = 1,352 | 5e-296 | risk ratio 3.8 [3.6, 4.1], Cramér's V 0.12 | confirmed, large for 1.3% of orders |

![H1: bad reviews by delay](../figures/02_h1_delay.png)

![H4: bad reviews by order composition](../figures/02_h4_sellers.png)

![H2: review score and late orders by state](../figures/02_h2_states.png)

![Bad reviews and late deliveries by month](../figures/02_time.png)

## Conclusions

1. **Late delivery is the strongest signal and works like a threshold.** 62.4% of late orders get a bad review
   against 9.3% of on-time orders. The rate is flat at 9–10% for any early delivery, 32% for 1–3 days late,
   68% for 4–7 days and about 80% beyond a week. Arriving early is not rewarded; arriving late is punished.
2. **Lateness explains only a third of the bad reviews.** Late orders are 6.7% of all orders and hold 32.4% of
   the bad reviews. The other two thirds of unhappy customers received their order on time, so the "bad if late"
   baseline has a low ceiling and the model needs other features.
3. **Order composition matters almost as much.** One item: 11.3% bad reviews; several items from one seller:
   23.6%; several sellers: 47.2%. Multi-seller orders are almost never late by the dates (1.0%), so this is not
   a delay effect; the likely cause is partial delivery.
4. **Regional differences are mostly delivery differences.** The mean score ranges from 3.83 (Maranhão) to 4.25
   (São Paulo), and across the 27 states it follows the share of late orders (ρ = −0.88). Among on-time orders
   the state effect shrinks more than five times (η² from 0.0081 to 0.0015).
5. **Categories differ little.** The 15 largest categories range from 10.9% to 15.8% bad reviews; the worst ones
   (`bed_bath_table`, `furniture_decor`) are also the ones with the most multi-seller orders.
6. **The bad-review rate changes over time together with late deliveries.** By month it moves between 9.4% and
   21.2%, with peaks in November 2017 and February–March 2018, when 12–19% of orders were late. The last months
   are calm (about 10%), so a split by date tests the model on a period unlike most of the training data.
7. **A caveat for the problem setting.** 4.9% of the orders were reviewed before the parcel arrived; 96% of them
   were late and they hold 29.7% of all bad reviews. For these customers a prediction at the moment of delivery
   comes too late, so the results in §8 are also reported without them.
