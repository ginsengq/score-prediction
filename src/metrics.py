"""Evaluation metrics shared by 04_modeling and 05_evaluation. Owner: Participant 1 (lead).

The business question is "if customer support checks the top 10% of orders by risk, how many unhappy
customers does it reach?", so besides PR-AUC and ROC-AUC every model is scored at a fixed share of
checked orders. The top-share definition matches `top_k_metrics` in 06_error_analysis.
"""
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, confusion_matrix, roc_auc_score

TOP_SHARE = 0.10


def top_share_flags(score, share=TOP_SHARE):
    """1 for the round(share * n) orders with the highest score, 0 for the rest (ties keep row order)."""
    score = np.asarray(score, dtype=float)
    k = int(round(share * len(score)))
    flags = np.zeros(len(score), dtype=int)
    flags[np.argsort(-score, kind="stable")[:k]] = 1
    return flags


def ranking_metrics(y_true, score, share=TOP_SHARE):
    """PR-AUC, ROC-AUC and recall / precision / lift among the top `share` of orders."""
    y_true = np.asarray(y_true)
    flags = top_share_flags(score, share)
    caught = int((flags & (y_true == 1)).sum())
    pct = f"{round(100 * share)}%"
    precision = caught / flags.sum()
    return {
        "pr_auc": average_precision_score(y_true, score),
        "roc_auc": roc_auc_score(y_true, score),
        f"recall@{pct}": caught / y_true.sum(),
        f"precision@{pct}": precision,
        f"lift@{pct}": precision / y_true.mean(),
    }


def confusion_at_top(y_true, score, share=TOP_SHARE):
    """Confusion matrix when the top `share` of orders is flagged as bad, as a labelled DataFrame."""
    cm = confusion_matrix(y_true, top_share_flags(score, share), labels=[0, 1])
    return pd.DataFrame(cm, index=["true: good", "true: bad"], columns=["flagged: no", "flagged: yes"])
