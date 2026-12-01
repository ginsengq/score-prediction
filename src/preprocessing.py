"""Shared preprocessing helpers. Owner: Participant 1 (lead)."""
import numpy as np
from sklearn.base import BaseEstimator, OneToOneFeatureMixin, TransformerMixin


class IQRClipper(OneToOneFeatureMixin, TransformerMixin, BaseEstimator):
    """Cap each numeric column at [Q1 - k*IQR, Q3 + k*IQR].

    The fences are learned in ``fit``, so put this step inside a Pipeline and fit
    it on the train split only. Columns with IQR == 0 (binary flags, mostly-constant
    counts) are left untouched instead of being squashed to a single value.
    """

    def __init__(self, k=1.5):
        self.k = k

    def fit(self, X, y=None):
        if hasattr(X, "columns"):
            self.feature_names_in_ = np.asarray(X.columns, dtype=object)
        X = np.asarray(X, dtype=float)
        self.n_features_in_ = X.shape[1]
        q1, q3 = np.nanpercentile(X, [25, 75], axis=0)
        iqr = q3 - q1
        constant = iqr == 0
        self.lower_ = np.where(constant, -np.inf, q1 - self.k * iqr)
        self.upper_ = np.where(constant, np.inf, q3 + self.k * iqr)
        return self

    def transform(self, X):
        return np.clip(np.asarray(X, dtype=float), self.lower_, self.upper_)
