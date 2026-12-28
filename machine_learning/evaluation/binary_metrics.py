"""Positive class 1. Return aggregate, JSON-safe validation evidence only."""
import math

import numpy as np
from sklearn.metrics import (auc, average_precision_score, brier_score_loss,
                             confusion_matrix, precision_recall_curve, roc_auc_score)


def evaluate(labels, positive, threshold=0.5):
    y, p = np.asarray(labels), np.asarray(positive)
    if (y.ndim != 1 or not y.size or y.dtype.kind not in "iu" or
            not np.isin(y, [0, 1]).all() or p.shape != y.shape or
            p.dtype.kind not in "iuf" or not np.isfinite(p).all() or
            (p < 0).any() or (p > 1).any() or
            type(threshold) is not float or not 0 < threshold < 1):
        raise ValueError("Invalid binary evaluation inputs")
    p = p.astype(np.float64)
    matrix = confusion_matrix(y, (p >= threshold).astype(int), labels=[0, 1])
    tn, fp, fn, tp = map(int, matrix.ravel())
    if tn + fp + fn + tp != y.size:
        raise ValueError("Invalid confusion total")
    undefined = {}

    def ratio(name, numerator, denominator, reason):
        if denominator:
            return numerator / denominator
        undefined[name] = reason
        return None

    scores = dict(accuracy=(tn + tp) / y.size,
                  precision=ratio("precision", tp, tp + fp, "no predicted positives"),
                  recall=ratio("recall", tp, tp + fn, "no positives"),
                  specificity=ratio("specificity", tn, tn + fp, "no negatives"),
                  f1=ratio("f1", 2 * tp, 2 * tp + fp + fn, "zero F1 denominator"),
                  brier=float(brier_score_loss(y, p, pos_label=1, scale_by_half=True)))
    if (tn + fp) and (tp + fn):
        precision, recall, _ = precision_recall_curve(y, p, pos_label=1)
        scores.update(balanced_accuracy=(scores["recall"] + scores["specificity"]) / 2,
                      roc_auc=float(roc_auc_score(y, p)),
                      average_precision=float(average_precision_score(y, p, pos_label=1)),
                      trapezoidal_pr_auc=float(auc(recall, precision)))
    else:
        for name in ("balanced_accuracy", "roc_auc", "average_precision", "trapezoidal_pr_auc"):
            undefined[name] = "both classes required"
            scores[name] = None
    for name, value in scores.items():
        if value is None:
            if name not in undefined:
                raise ValueError("Missing undefined reason")
        elif not math.isfinite(value) or not 0 <= value <= 1:
            raise ValueError("Metric outside unit interval")
    return dict(metrics=scores, undefined=undefined, confusion=matrix.tolist(),
                predicted_counts=[tn + fn, fp + tp])
