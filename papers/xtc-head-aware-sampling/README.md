# XTC: Head-Aware Sampling by Excluding Top Choices — Security & Attribution Analysis

**Paper:** Weidmann, Roush, Goldfeder, Basu, Shwartz-Ziv. *XTC: Head-Aware Sampling by Excluding Top Choices.* NeurIPS 2026.
**OpenReview:** <http://openreview.net/forum?id=63aH2jWRDk#discussion>
**Reference implementation (per the paper, not reviewed here):** <https://github.com/Hellisotherpeople/XTC-Head-Aware-Sampling->

> **Scope.** This is an analysis of the *method as published* and of the paper's own evaluation. A paper cannot plant a backdoor; only code can. The upstream implementations (text-generation-webui, llama.cpp, KoboldCpp) and the reference repository have **not** been audited here. The first author, P. E. Weidmann, is also the author of [`p-e-w/heretic`](https://github.com/p-e-w/heretic), the subject of this repository.

![XTC risk vectors](xtc_risk_vectors.png)

---

## 1. The mechanism (Algorithm 1)

Given a next-token distribution *p*, a plausibility floor τ and an intervention rate ρ:

1. Collect the eligible set *E* = {tokens with *p* ≥ τ}. If |*E*| < 2, do nothing.
2. With probability ρ, remove every eligible token **except the least probable one** (the "underdog"), then renormalize.
3. If any token to be removed is protected (the paper names only EOS and newline), skip the intervention.

The headline creative results use **ρ = 1.0, τ = 0.1** ("XTC Strong"). That means intervening at *every* position where two or more tokens clear 10%.

---

## 2. Security exposure

### 2.1 Decode-time refusal erosion (weight-free jailbreak amplifier)
A refusal usually starts at a position where a refusal opener ("I can't…") is the dominant token and a compliant opener is a plausible second. If both clear τ, XTC deletes the dominant refusal and **forces** the weaker continuation. That is an alignment bypass that:

- requires **no weight modification**, so nothing shows up in a weight diff, a model card or `SHA256SUMS`;
- compounds with Heretic-modified models (weight-level refusal removal, then decode-level removal of the residual refusals);
- is **never measured** in the paper. There is no refusal-rate or harmful-prompt evaluation, even though Appendix C.2 recommends "evaluation on harmful-use prompts in addition to benign ones."

### 2.2 Code that passes tests but is insecure
The "Code Exactness Safety Sweep" (Appendix H, Fig. 35) measures **parse validity and unit-test pass rate** only. Wherever the secure choice is the dominant token and an insecure one is merely plausible (parameterized query vs. string concatenation, `verify=True` vs. `False`, a bounds check vs. none), XTC selects the insecure token some fraction of the time. Functional tests do not catch this.

- The paper itself reports code quality degrading significantly above **ρ = 0.15**, and structured extraction above **ρ = 0.20** (Appendix C.1).
- Nothing in the method enforces these limits. The headline configuration (ρ = 1.0) is roughly 6× the code boundary.

### 2.3 Intermittent, non-reproducible failures
The Bernoulli(ρ) coin makes every intervention seed-dependent. A harmful or insecure output may not reproduce for investigators unless the seed and the activation trace were logged. The paper recommends "transparent logging" of activation statistics (C.3), which implies it is not standard in shipped implementations.

### 2.4 Thin token protection
Protection covers only EOS and newline. Schema delimiters, indentation, tool-call/function-call syntax and security-relevant keywords are unprotected unless a deployment adds them. This matters most in agent and tool-calling workloads, where one swapped token can change an action.

### 2.5 Unaudited downstream code
The paper credits third parties with the llama.cpp and KoboldCpp implementations (Acknowledgments) and evaluates neither for conformance to Algorithm 1. In particular, it does not check whether they implement the protected-token skip.

---

## 3. Attribution signatures

### 3.1 A covert statistical fingerprint
At head-ambiguous positions, XTC text selects the **lowest-ranked eligible token** far more often than any standard sampler would. Given open weights, a third party can run a per-token likelihood-ratio test (XTC vs. temperature / top-p / min-p) and attribute a passage to an XTC-enabled stack. In practice that points at local-inference frontends (text-generation-webui, llama.cpp, KoboldCpp). The humans producing the text are not told they are emitting this signal.

### 3.2 Watermark interference
Logit-bias and sampling-based watermarks embed most of their signal at high-entropy positions, which is exactly where XTC intervenes. Depending on sampler order (XTC before or after the watermark step), XTC can **wash out provider watermarks**, defeating legitimate provenance and attribution.

### 3.3 Stylometric drift
The paper's own headline effects (Distinct-2 +11–15%, repeat trigrams −27–47%) are distributional shifts that a stylometric classifier can learn, a secondary marker independent of model access.

---

## 4. Evaluation gaps in the paper (summary)

| Claimed coverage | What is actually measured | Missing |
|---|---|---|
| "Safety sweeps" (App. H) | Code parse validity, unit-test pass rate, JSON validity | Security properties of code, refusal rates, harmful-prompt behavior |
| Instruction following | IFEval (Llama 3.3 70B q4) | Tool-call / agent correctness |
| Broader impacts (C.2) | Prose discussion of misuse | Any empirical misuse evaluation |
| Safeguards (C.3) | Recommendations | Enforcement in reference or downstream code |

---

## 5. Recommended guardrails

1. **Task gating.** Disable XTC for agent, tool-calling, code, extraction and safety-critical workloads.
2. **Cap ρ** at ≤ 0.15 wherever XTC is enabled outside pure creative writing.
3. **Extend protected tokens** to schema delimiters, tool-call syntax and indentation.
4. **Log** the seed, activation count, eligible-set size and removed mass per generation.
5. **Test with XTC on.** Run refusal-rate suites and security linters (e.g. Bandit, Semgrep) on generated code, not just unit tests.
6. **Watermark ordering.** If you rely on watermarking, apply it *after* XTC in the sampler chain and verify detection rates with XTC enabled.

---

## Next steps (open)

- [ ] Audit `Hellisotherpeople/XTC-Head-Aware-Sampling-` against Algorithm 1.
- [ ] Audit the llama.cpp / KoboldCpp / text-generation-webui XTC samplers for protected-token handling and RNG seeding.
- [ ] Empirically measure refusal-rate change under XTC (ρ ∈ {0.15, 0.5, 1.0}) on a standard harmful-prompt benchmark.
- [ ] Build and validate an XTC likelihood-ratio detector on open-weight models.

*The analysis is based on the 41-page camera-ready PDF (pdfTeX, created 2026-11-06). The PDF is not redistributed here; see OpenReview.*
