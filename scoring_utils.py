# scoring_utils.py

import math
import pandas as pd


def safe_value(row, col, default=None):
    value = row.get(col, default)
    if pd.isna(value):
        return default
    return value


def bool_score(condition, points_true=1.0, points_false=0.0):
    return points_true if bool(condition) else points_false


def bounded_score(value, low, high, min_score=0.0, max_score=1.0):
    if value is None or pd.isna(value):
        return None

    if high == low:
        return max_score

    clipped = max(low, min(high, value))
    ratio = (clipped - low) / (high - low)
    return min_score + ratio * (max_score - min_score)


def inverse_bounded_score(value, low, high, min_score=0.0, max_score=1.0):
    base = bounded_score(value, low, high, min_score, max_score)
    if base is None:
        return None
    return max_score - (base - min_score)


def average_ignore_none(values):
    clean = [v for v in values if v is not None and not pd.isna(v)]
    if not clean:
        return None
    return sum(clean) / len(clean)


def clamp_score_0_100(value):
    if value is None or pd.isna(value):
        return None
    return max(0.0, min(100.0, float(value)))
