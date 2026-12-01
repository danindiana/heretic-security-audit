# Toy XTC fingerprint simulation

**Question:** if someone has a model's open weights, how much text do they need to tell whether XTC was used to generate it?

**Script:** [`xtc_fingerprint_sim.py`](xtc_fingerprint_sim.py) (NumPy only, deterministic with `seed=0`)
**Run:** `python3 -I xtc_fingerprint_sim.py --out results.json --plot fingerprint_detectability.png` (about 20 s on CPU)

![detectability](fingerprint_detectability.png)

## Setup
- **Synthetic next-token distributions:** 64-token vocabulary. 35% of positions have an *ambiguous head* (2–4 tokens share 85% of the mass); the rest have one dominant token. This is **not a real language model**.
- **Generator:** XTC as in Algorithm 1, with τ = 0.10 and ρ ∈ {1.0, 0.5, 0.15}, or plain sampling as the negative class.
- **Detector:** sums the per-token log-likelihood ratio log q(x)/p(x), where q is the XTC marginal (coin included) and p is the model distribution re-scored on the text.
  - *Matched:* knows the true ρ and τ.
  - *Mismatched:* assumes generic ρ = 0.5, τ = 0.05.
- 200 XTC and 200 baseline texts per cell.

## Results (`results.json`)

| ρ | tokens | AUC (matched) | detection @ 1% FPR | AUC (mismatched) |
|---|---|---|---|---|
| 1.0 | 25 | 1.000 | 1.00 | 0.994 |
| 0.5 | 25 | 0.900 | 0.31 | 0.869 |
| 0.5 | 100 | 0.997 | 0.93 | 0.985 |
| 0.5 | 200 | 1.000 | 1.00 | 1.000 |
| 0.15 | 100 | 0.822 | 0.13 | 0.780 |
| 0.15 | 400 | 0.943 | 0.49 | 0.915 |

## Reading
- At the paper's headline setting (ρ = 1.0), **a few dozen tokens** suffice, even when the detector guesses the parameters wrong. A paragraph of XTC text carries a strong, involuntary signature.
- At ρ = 0.5, roughly 100–200 tokens give near-certain attribution.
- At the "safe" ρ ≤ 0.15 the signal is weak per token but still accumulates. Long documents remain attributable.
- The mismatched detector loses little, so an attributor does not need to know the exact settings.

## Caveats
- The ambiguity rate (35%), head shape and vocabulary size are assumptions. Real models with more or fewer ambiguous positions will shift these curves.
- The detector is white-box (same weights, same prompt context). Without the prompt or the exact model, detection is harder; stylometric signals (Distinct-2, repeated trigrams) remain.
- Quantization and upstream samplers (top-p, min-p, temperature) change p. A real detector must replicate the sampler chain, which differs by engine (see [`../IMPLEMENTATION_AUDIT.md`](../IMPLEMENTATION_AUDIT.md)).
- The next step is to validate on a real open-weight model with logits from llama.cpp.
