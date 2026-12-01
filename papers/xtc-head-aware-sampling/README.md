# XTC: Head-Aware Sampling by Excluding Top Choices — Security & Attribution Analysis

**Paper:** Weidmann, Roush, Goldfeder, Basu, Shwartz-Ziv. *XTC: Head-Aware Sampling by Excluding Top Choices.* NeurIPS 2026.
**OpenReview:** <http://openreview.net/forum?id=63aH2jWRDk#discussion>
**Paper's "code" repository:** <https://github.com/Hellisotherpeople/XTC-Head-Aware-Sampling-> (audited: contains no code; see [A-1](IMPLEMENTATION_AUDIT.md#a-1-high-the-code-repository-contains-no-code-data-or-harness))

| Document | Contents |
|---|---|
| This README | Method-level security and attribution analysis |
| [`IMPLEMENTATION_AUDIT.md`](IMPLEMENTATION_AUDIT.md) | Paper artifacts plus llama.cpp, text-generation-webui and KoboldCpp checked against Algorithm 1 |
| [`sim/`](sim/README.md) | Toy simulation of how detectable the XTC fingerprint is |

> **Scope.** This README analyses the *method as published* and the paper's own evaluation. A paper cannot plant a backdoor; only code can. The shipped implementations and the paper's repository are audited separately in [`IMPLEMENTATION_AUDIT.md`](IMPLEMENTATION_AUDIT.md). The first author, P. E. Weidmann, is also the author of [`p-e-w/heretic`](https://github.com/p-e-w/heretic), the subject of this repository.

![XTC risk vectors](xtc_risk_vectors.png)

![XTC implementation audit](xtc_implementation_audit.png)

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
- Nothing in the method enforces these limits. The headline configuration (ρ = 1.0) is more than 6× the code boundary.

### 2.3 Intermittent, non-reproducible failures
The Bernoulli(ρ) coin makes every intervention seed-dependent. A harmful or insecure output may not reproduce for investigators unless the seed and the activation trace were logged. The paper recommends "transparent logging" of activation statistics (C.3). None of the three shipped engines logs activations outside debug output, and text-generation-webui's coin is not reproducible from the seed at all ([X-4](IMPLEMENTATION_AUDIT.md#x-4-medium-xtc-coin-flips-in-text-generation-webui-are-not-reproducible-from-the-logged-seed)).

### 2.4 Thin token protection
Algorithm 1 protects only EOS and newline, and in llama.cpp and KoboldCpp even that protection is missing ([X-3](IMPLEMENTATION_AUDIT.md#x-3-medium-no-protected-tokens-in-llamacpp-or-koboldcpp)). Schema delimiters, indentation, tool-call/function-call syntax and security-relevant keywords are unprotected unless a deployment adds them. This matters most in agent and tool-calling workloads, where one swapped token can change an action.

### 2.5 Downstream implementations diverge from the paper (now audited)
Full details are in [`IMPLEMENTATION_AUDIT.md`](IMPLEMENTATION_AUDIT.md). In short:

- **llama.cpp and KoboldCpp have no protected tokens at all.** Only text-generation-webui's Python path protects EOS and newline.
- **The paper's own results very likely came from the unprotected llama.cpp path.** Its GGUF `q4_k_m` models served via text-generation-webui go through the llama.cpp loader.
- **Any API client of `llama-server` or KoboldCpp can switch XTC on** (ρ up to 1.0) and reorder samplers per request. Operators cannot lock it.
- **The same parameter names behave differently across engines.** Default τ is 0.10 in llama.cpp and 0.20 in KoboldCpp, and τ is applied before temperature in one and after it in the other.
- **text-generation-webui's XTC coin uses unseeded Python `random`**, so a logged seed does not reproduce the run.

---

## 3. Attribution signatures

### 3.1 A covert statistical fingerprint
At head-ambiguous positions, XTC text selects the **lowest-ranked eligible token** far more often than any standard sampler would. Given open weights, a third party can run a per-token likelihood-ratio test (XTC vs. temperature / top-p / min-p) and attribute a passage to an XTC-enabled stack. In practice that points at local-inference frontends (text-generation-webui, llama.cpp, KoboldCpp). The humans producing the text are not told they are emitting this signal.

A toy white-box simulation ([`sim/`](sim/README.md), synthetic distributions) puts numbers on this: at the paper's headline ρ = 1.0, **25 tokens** give AUC ≈ 1.0, even with a detector that guesses ρ and τ wrong. At ρ = 0.5, about 100–200 tokens suffice. Even at ρ = 0.15 the signal accumulates (AUC 0.94 at 400 tokens).

### 3.2 Watermark interference
Logit-bias and sampling-based watermarks embed most of their signal at high-entropy positions, which is exactly where XTC intervenes. Depending on sampler order (XTC before or after the watermark step), XTC can **wash out provider watermarks**, defeating legitimate provenance and attribution.

### 3.3 Stylometric drift
The paper's own headline effects (Distinct-2 +11–15%, repeat trigrams −27–47%) are distributional shifts that a stylometric classifier can learn, a secondary marker independent of model access.

---

## 4. Evaluation and reproducibility gaps in the paper (summary)

| Claimed coverage | What is actually measured | Missing |
|---|---|---|
| "Safety sweeps" (App. H) | Code parse validity, unit-test pass rate, JSON validity | Security properties of code, refusal rates, harmful-prompt behavior |
| Instruction following | IFEval (Llama 3.3 70B q4) | Tool-call / agent correctness |
| Broader impacts (C.2) | Prose discussion of misuse | Any empirical misuse evaluation |
| Safeguards (C.3) | Recommendations | Enforcement: protected tokens are absent in llama.cpp and KoboldCpp, and likely absent in the paper's own runs |
| Open code and data (checklist: **Yes**) | A repo with LaTeX and figures only | Harness, configs, prompts, raw outputs, AMT materials, judge CSVs |
| AMT, judge and IFEval figures | Drawn from hard-coded numbers | Underlying data to recompute them |

---

## 5. Recommended guardrails

1. **Task gating.** Disable XTC for agent, tool-calling, code, extraction and safety-critical workloads.
2. **Cap ρ** at ≤ 0.15 wherever XTC is enabled outside pure creative writing.
3. **Extend protected tokens** to schema delimiters, tool-call syntax and indentation.
4. **Log** the seed, activation count, eligible-set size and removed mass per generation.
5. **Strip client sampler overrides.** On shared `llama-server` or KoboldCpp deployments, clamp or remove `xtc_*`, `samplers` and `seed` at a proxy.
6. **Test with XTC on.** Run refusal-rate suites and security linters (e.g. Bandit, Semgrep) on generated code, not just unit tests.
7. **Watermark ordering.** If you rely on watermarking, apply it *after* XTC in the sampler chain and verify detection rates with XTC enabled.

---

## Next steps

- [x] Audit `Hellisotherpeople/XTC-Head-Aware-Sampling-`. It contains no implementation, harness or data ([A-1](IMPLEMENTATION_AUDIT.md#a-1-high-the-code-repository-contains-no-code-data-or-harness)).
- [x] Audit the llama.cpp, KoboldCpp and text-generation-webui XTC samplers ([`IMPLEMENTATION_AUDIT.md`](IMPLEMENTATION_AUDIT.md)).
- [x] Toy likelihood-ratio detector on synthetic distributions ([`sim/`](sim/README.md)).
- [ ] Validate the detector on a real open-weight model using llama.cpp logits.
- [ ] Empirically measure refusal-rate change under XTC (ρ ∈ {0.15, 0.5, 1.0}) on a standard harmful-prompt benchmark. This needs a GPU host.
- [ ] Report X-2, X-3 and X-4 upstream (llama.cpp, KoboldCpp, text-generation-webui), and A-1 to the authors and OpenReview.

*The analysis is based on the 41-page camera-ready PDF (pdfTeX, created 2026-11-06). The PDF is not redistributed here; see OpenReview.*
