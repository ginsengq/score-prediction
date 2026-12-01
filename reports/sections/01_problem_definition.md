# 1. Problem definition

*Author: Participant 1 (lead). Slide 2.*

## Problem and why it matters

Olist is a Brazilian marketplace that connects small sellers with customers of large e-commerce platforms. After
delivery the customer is asked to rate the order from 1 to 5 stars. In our data **12.8% of delivered orders get
1 or 2 stars**. A bad review lowers the seller's rating, which reduces the seller's sales, and an unhappy customer
is less likely to buy again on the platform.

The review comes after delivery, when it is too late to fix the experience. But much of what drives it, such as
a late delivery, a long promised delivery time, a split order from several sellers, or a far-away seller, is
already known at the moment of delivery. If the marketplace can rank delivered orders by the risk of a bad review,
customer support can contact the riskiest customers first, with an apology, a coupon or help with a problem,
before the review is written.

Customer support cannot call everyone, so the practical question is: **if we check only 10% of delivered orders,
what share of future bad reviews do we reach?**

## Objectives

1. Build one table of delivered orders from the 9 relational Olist tables (items, payments, reviews, customers,
   sellers, products, geolocation), with the target `bad_review = review_score <= 2`.
2. Find out which order properties are linked to bad reviews (delivery delay, region, product category, number
   of sellers) and test these links statistically.
3. Train a classifier that uses only information available at the moment of delivery, compare it with a simple
   baseline ("bad if late") and at least four models, and handle the class imbalance.
4. Evaluate with metrics that suit a rare class and a limited budget of checks: PR-AUC and recall among the
   top 10% of orders by predicted risk; ROC-AUC and the confusion matrix as supporting metrics.
5. Show the results in a Power BI dashboard that support staff could use to monitor delivery problems and risk.

## Hypotheses

* **H1. Late delivery.** Orders delivered after the promised date get bad reviews much more often than orders
  delivered on time. *Test:* chi-square test of independence on `is_late` × `bad_review`, and the ratio of
  bad-review rates.
* **H2. Region.** The average review score differs between customer states, because remote states have longer
  and less reliable delivery. *Test:* one-way ANOVA over states with Tukey's post-hoc test.
* **H3. Product category.** The average review score differs between product categories (top-15 by number of
  orders). *Test:* one-way ANOVA.
* **H4. Several sellers.** Orders with items from more than one seller get bad reviews more often than
  single-seller orders, because they arrive in several parcels and fail more often. *Test:* chi-square test on
  `n_sellers > 1` × `bad_review`.

The model then shows whether these factors still matter when all features are considered together.

## Why this dataset fits

* **Real and public.** Anonymised commercial data from Olist, published on Kaggle under CC BY-NC-SA 4.0.
* **Large enough.** About 99k orders from September 2016 to August 2018; after cleaning, 95,824 delivered orders
  with a review, more than the recommended 40,000 records. Joining the tables gives over 15 features per order.
* **Has a target.** Each order has a review score, so this is supervised classification with a natural
  imbalance (12.8% positive class), which is a realistic setting for PR-AUC and imbalance handling.
* **Has the causes.** Five timestamps per order (purchase, approval, handover to carrier, delivery, promised
  date), prices and freight, product attributes, payment details and customer and seller locations give the
  features needed to explain bad reviews.
* **Relational.** Building the order-level table from 9 tables is itself a data preparation task: aggregating
  items and payments, picking one review per order, and attaching coordinates by zip code.
* **Time stamped.** Orders can be split by purchase date, so the model is tested on later orders than it was
  trained on, as it would be in real use.

**Limitations to keep in mind:** the data covers 2016–2018 only; the review score is partly subjective; texts and
review dates are known only after the review and cannot be used as features.
