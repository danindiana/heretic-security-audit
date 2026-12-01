#!/usr/bin/env python3
"""
Toy simulation: how many generated tokens does a white-box detector need to
tell XTC-sampled text from ordinary sampling?

Threat model: the detector knows the model's next-token distribution p_t at
every position (open weights, re-scored on the observed text) but does NOT
know whether XTC was used. It computes a per-token log-likelihood ratio

    LLR = sum_t log q_t(x_t) - log p_t(x_t)

where q_t is the XTC-transformed distribution for an assumed (rho, tau).
A positive LLR means the text is more likely under XTC.

The distributions are synthetic (random Zipf-like heads), NOT a real LM.
The numbers show the order of magnitude only. All parameters are below.

Usage:  python3 -I xtc_fingerprint_sim.py [--out results.json] [--plot fig.png]
"""
import argparse
import json

import numpy as np

V = 64  # truncated vocabulary per position (tail mass folded in)


def synth_dists(rng, n, ambig_rate):
    """Next-token distributions. With prob `ambig_rate` the head is ambiguous
    (2-4 tokens share most of the mass); otherwise one token dominates."""
    P = np.empty((n, V))
    for i in range(n):
        tail = rng.dirichlet(np.full(V, 0.3)) * 0.15
        p = tail.copy()
        if rng.random() < ambig_rate:
            k = rng.integers(2, 5)
            head = rng.dirichlet(np.full(k, 2.0)) * 0.85
            p[:k] += head
        else:
            p[0] += 0.85
        p /= p.sum()
        P[i] = p
    return P


def xtc(p, rho, tau):
    """Return the XTC mixture q = (1-rho) p + rho * p_removed (Algorithm 1),
    i.e. the marginal next-token distribution including the Bernoulli coin."""
    elig = np.flatnonzero(p >= tau)
    if elig.size < 2:
        return p
    u = elig[np.argmin(p[elig])]
    r = p.copy()
    r[elig[elig != u]] = 0.0
    r /= r.sum()
    return (1 - rho) * p + rho * r


def sample(rng, P, rho, tau):
    out = np.empty(len(P), dtype=int)
    for i, p in enumerate(P):
        q = xtc(p, rho, tau) if rho > 0 else p
        out[i] = rng.choice(V, p=q)
    return out


def llr(P, toks, rho_a, tau_a):
    s = np.empty(len(P))
    for i, (p, x) in enumerate(zip(P, toks)):
        q = xtc(p, rho_a, tau_a)
        s[i] = np.log(max(q[x], 1e-12)) - np.log(p[x])
    return s


def auc(pos, neg):
    allv = np.concatenate([pos, neg])
    ranks = allv.argsort().argsort() + 1
    rp = ranks[: len(pos)].sum()
    return (rp - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def run(seed=0, ambig_rate=0.35, lengths=(25, 50, 100, 200, 400),
        rhos=(1.0, 0.5, 0.15), tau=0.10, trials=200, mismatch_tau=0.05):
    rng = np.random.default_rng(seed)
    results = {"params": dict(seed=seed, ambig_rate=ambig_rate, tau=tau,
                              trials=trials, vocab=V,
                              mismatch_tau=mismatch_tau), "rows": []}
    for rho in rhos:
        for L in lengths:
            pos, neg, pos_mm, neg_mm = [], [], [], []
            for _ in range(trials):
                P = synth_dists(rng, L, ambig_rate)
                tx = sample(rng, P, rho, tau)
                tb = sample(rng, P, 0.0, tau)
                # matched detector (knows rho, tau)
                pos.append(llr(P, tx, rho, tau).sum())
                neg.append(llr(P, tb, rho, tau).sum())
                # mismatched detector (generic rho=0.5, wrong tau)
                pos_mm.append(llr(P, tx, 0.5, mismatch_tau).sum())
                neg_mm.append(llr(P, tb, 0.5, mismatch_tau).sum())
            pos, neg = np.array(pos), np.array(neg)
            thr = np.quantile(neg, 0.99)  # 1% false-positive rate
            results["rows"].append(dict(
                rho=rho, tokens=L,
                auc=round(float(auc(pos, neg)), 4),
                tpr_at_1pct_fpr=round(float((pos > thr).mean()), 3),
                auc_mismatched=round(float(auc(np.array(pos_mm), np.array(neg_mm))), 4),
            ))
            print(results["rows"][-1], flush=True)
    return results


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results.json")
    ap.add_argument("--plot", default=None)
    ap.add_argument("--trials", type=int, default=200)
    a = ap.parse_args()
    res = run(trials=a.trials)
    with open(a.out, "w") as f:
        json.dump(res, f, indent=2)
    if a.plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        plt.style.use("dark_background")
        fig, ax = plt.subplots(figsize=(7, 4.2), dpi=160)
        fig.patch.set_facecolor("#0D1117"); ax.set_facecolor("#0D1117")
        colors = {1.0: "#F85149", 0.5: "#D29922", 0.15: "#58A6FF"}
        for rho in sorted({r["rho"] for r in res["rows"]}, reverse=True):
            rows = [r for r in res["rows"] if r["rho"] == rho]
            ax.plot([r["tokens"] for r in rows], [r["auc"] for r in rows],
                    marker="o", color=colors.get(rho), label=f"ρ = {rho} (matched detector)")
            ax.plot([r["tokens"] for r in rows], [r["auc_mismatched"] for r in rows],
                    ls="--", color=colors.get(rho), alpha=0.6,
                    label=f"ρ = {rho} (mismatched detector: ρ=0.5, τ=0.05)")
        ax.set_xscale("log"); ax.set_ylim(0.45, 1.02); ax.axhline(0.5, color="#8B949E", lw=0.8, ls=":")
        ax.set_xlabel("generated tokens observed"); ax.set_ylabel("detector ROC AUC (0.5 = chance)")
        ax.set_title("Toy XTC fingerprint detectability (synthetic distributions, τ = 0.10)",
                     fontsize=10, color="#E6EDF3")
        ax.grid(alpha=0.15); ax.legend(fontsize=7, frameon=False)
        fig.tight_layout(); fig.savefig(a.plot, facecolor=fig.get_facecolor())
