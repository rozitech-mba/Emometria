"""
Emometria, Study 1 reference resampling method.

Written because tools/audit_recovered.py (the manuscript's analysis script) was
not found in the repository, in tools/ or in the parent folder. It implements
the method as the manuscript describes it, not a recovered copy of the code:

  unit         scenario cluster = the exact question string after trimming outer
               whitespace; every row with that string (any context, model,
               condition or replicate) belongs to the same cluster
  interval     percentile bootstrap over clusters, 10,000 resamples
  test         cluster-swap permutation: the two conditions' labels are swapped
               for all rows of a cluster at once, 19,999 random assignments,
               p = (1 + number of |T*| >= |T observed|) / (19,999 + 1)
  seed         SEED below, fixed and recorded; every call starts its own
               generator from the seed, so results do not depend on call order

Because the original seed and random-number stream are unknown, intervals and
p-values computed here can differ from the published ones in the last digits;
point estimates and counts do not depend on the resampling.

All statistics are built from additive per-cluster sums, so one bootstrap
draw is a weighted sum over clusters (weights = how often each cluster was
drawn). This is the same resampling as drawing clusters with replacement.
"""

from __future__ import annotations

import numpy as np

SEED = 42
N_BOOT = 10_000
N_PERM = 19_999
ALPHA = 0.05
METHOD_ID = "study1-reference-1 (cluster = trimmed question; percentile bootstrap 10,000; cluster swap 19,999, plus one)"


def cluster_key(question: str) -> str:
    return question.strip()


def cluster_index(keys) -> tuple:
    """Map row keys to cluster indices 0..G-1 (in order of first appearance)."""
    lookup, idx = {}, []
    for k in keys:
        idx.append(lookup.setdefault(cluster_key(k), len(lookup)))
    return np.asarray(idx, dtype=np.int64), len(lookup)


def cluster_sums(values, idx, n_clusters: int) -> np.ndarray:
    """Sum row-level features (n, F) within clusters -> (G, F)."""
    values = np.asarray(values, dtype=float)
    if values.ndim == 1:
        values = values[:, None]
    out = np.zeros((n_clusters, values.shape[1]))
    np.add.at(out, idx, values)
    return out


def bootstrap_weights(n_clusters: int, n_boot: int = N_BOOT, seed: int = SEED) -> np.ndarray:
    """(B, G) counts: how often each cluster appears in each bootstrap resample."""
    rng = np.random.default_rng(seed)
    draws = rng.integers(0, n_clusters, size=(n_boot, n_clusters))
    w = np.zeros((n_boot, n_clusters), dtype=np.int32)
    rows = np.repeat(np.arange(n_boot), n_clusters)
    np.add.at(w, (rows, draws.ravel()), 1)
    return w


def bootstrap(per_cluster: np.ndarray, statistic, n_boot: int = N_BOOT, seed: int = SEED,
              alpha: float = ALPHA) -> dict:
    """Percentile cluster bootstrap of statistic(sums) where sums has shape (..., F)."""
    per_cluster = np.asarray(per_cluster, dtype=float)
    point = float(statistic(per_cluster.sum(axis=0)[None, :])[0])
    w = bootstrap_weights(per_cluster.shape[0], n_boot, seed)
    draws = statistic(w @ per_cluster)
    draws = np.asarray(draws, dtype=float)
    finite = draws[np.isfinite(draws)]
    lo, hi = np.percentile(finite, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return {"estimate": point, "ci_low": float(lo), "ci_high": float(hi), "alpha": alpha,
            "n_boot": n_boot, "seed": seed, "se": float(np.std(finite, ddof=1)),
            "n_clusters": int(per_cluster.shape[0]), "n_undefined_draws": int(draws.size - finite.size)}


def paired_difference(correct_a, correct_b, keys, n_boot: int = N_BOOT, seed: int = SEED,
                      alpha: float = ALPHA) -> dict:
    """Accuracy of B minus accuracy of A on paired rows, cluster bootstrap interval."""
    a = np.asarray(correct_a, dtype=float)
    b = np.asarray(correct_b, dtype=float)
    idx, g = cluster_index(keys)
    per = cluster_sums(np.column_stack([a, b, np.ones_like(a)]), idx, g)
    res = bootstrap(per, lambda s: (s[:, 1] - s[:, 0]) / s[:, 2], n_boot, seed, alpha)
    res["n_rows"] = int(a.size)
    return res


def cluster_swap_pvalue(correct_a, correct_b, keys, n_perm: int = N_PERM, seed: int = SEED) -> dict:
    """Two-sided cluster-swap permutation p-value for the paired accuracy difference."""
    a = np.asarray(correct_a, dtype=float)
    b = np.asarray(correct_b, dtype=float)
    idx, g = cluster_index(keys)
    d = cluster_sums(b - a, idx, g)[:, 0]
    n = a.size
    observed = d.sum() / n
    rng = np.random.default_rng(seed)
    signs = rng.choice(np.array([-1.0, 1.0]), size=(n_perm, g))
    perm = (signs @ d) / n
    exceed = int(np.sum(np.abs(perm) >= abs(observed) - 1e-12))
    return {"observed": float(observed), "p_value": (1 + exceed) / (n_perm + 1), "n_perm": n_perm,
            "exceedances": exceed, "seed": seed, "n_clusters": g}
