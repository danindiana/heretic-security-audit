# XTC Implementation & Artifact Audit

Companion to [`README.md`](README.md). This file checks the paper's released artifacts and the three inference engines that ship XTC against **Algorithm 1** of the paper.

| Target | Commit audited | Path(s) |
|---|---|---|
| Paper "code" repo `Hellisotherpeople/XTC-Head-Aware-Sampling-` | `e48c2c9097c0aa2cd1daea8673668d7c57607095` (2026-11-06) | whole repo, full history (18 commits) |
| `ggml-org/llama.cpp` | `e5cd6e34ba1070a3e39c49d2388d7f188ef4fe35` (2026-12-01) | `src/llama-sampler.cpp`, `common/`, `tools/server/` |
| `oobabooga/text-generation-webui` | `c93f8871239550de2ccfe1e95d469aa82616f07e` (2026-08-17) | `modules/` |
| `LostRuins/koboldcpp` | `69dedbeb1de423945b7f5f9a8330008bcf330aac` (2026-11-22) | `kcpp_src/gpttype_adapter.cpp`, `koboldcpp.py` |

Line numbers refer to those commits.

---

## 1. Conformance matrix

| Property (Algorithm 1) | text-generation-webui (Transformers path) | llama.cpp | KoboldCpp |
|---|---|---|---|
| Remove all eligible tokens except the weakest | ✅ `sampler_hijack.py:338` | ✅ `llama-sampler.cpp:2368-2381` (truncates the sorted array) | ✅ `gpttype_adapter.cpp:1523-1538` (logit −999) |
| **Protected tokens (EOS / newline)** | ✅ `sampler_hijack.py:311-345` | ❌ **none** | ❌ **none** |
| Position in sampler chain | user-ordered logits processors | default `… min_p → xtc → temperature` (`common.h:268-278`): τ is tested on **pre-temperature** probabilities | **always last, after temperature** (`gpttype_adapter.cpp:2621-2622`): τ is tested on **post-temperature** probabilities |
| Default τ when unset | UI preset | `0.10` (`common.h:241`) | `0.20` (`koboldcpp.py:2490`, `gpttype_adapter.cpp:4651`) |
| Default ρ | 0 (off) | 0 (off) (`common.h:240`) | 0 (off) (`koboldcpp.py:2491`) |
| Coin RNG | Python `random` (**never seeded**) | own `mt19937`, seeded from the request `seed` (`sampling.cpp:381`) | shared sampler `rng` |
| Activation logging | none | none | token list printed only in debug mode (`gpttype_adapter.cpp:1525-1540`) |
| Per-request override by API clients | via API state | ✅ `xtc_probability`, `xtc_threshold`, `seed`, `samplers` (`server-schema.cpp:106-112, 179, 473`) | ✅ `genparams` (`koboldcpp.py:2490-2491`) |

The same parameter names (`xtc_threshold`, `xtc_probability`) therefore mean **different things** across engines: different default τ, and τ applied before vs. after temperature. A setting tuned on one engine does not carry over to another.

---

## 2. Findings

### X-1 (High): The paper's experiments very likely ran on an implementation without its own safeguard
The paper's primary model is "Gemma 3 27B … at `q4_k_m` quantization, served through the `text-generation-webui` API" (§4.1 Setup). `q4_k_m` is a llama.cpp GGUF quantization. text-generation-webui routes GGUF models to its `llama.cpp` loader (`models_settings.py:189-193`), which forwards `xtc_probability` and `xtc_threshold` to `llama-server` (`llama_cpp_server.py:93-94`). The Python `XTCLogitsWarper` with EOS/newline protection is used only on the Transformers path.

So the reported results most likely characterize **llama.cpp's XTC, which has no protected tokens**, while the paper presents protected tokens as part of Algorithm 1 and as a "practical safeguard" (App. C.3). The paper does not name the loader, so this is an inference from the stated quantization format and the code paths, not a confirmed fact.

### X-2 (High): Any API client can enable XTC on a shared llama.cpp or KoboldCpp server
`llama-server` loads sampling defaults from the operator's command line, but "individual requests can still override them" (`server-schema.cpp:494`). Clients may set `xtc_probability` up to 1.0, `xtc_threshold`, `seed`, and the entire `samplers` order. I found no server option that locks sampling parameters. KoboldCpp reads the same fields from request `genparams`.

**Impact:** an operator who never enabled XTC cannot stop a remote client from turning on decode-time refusal erosion (README §2.1) against a model the operator believed was behaving within its tested envelope. Mitigation: put a proxy in front that strips or clamps sampler fields.

### X-3 (Medium): No protected tokens in llama.cpp or KoboldCpp
Neither engine exempts EOS, newline or any other token. When EOS is a strong-but-dominant candidate, XTC can remove it and force continuation. That is the "destabilized structured output / termination" failure the paper's own Limitations section warns about (App. C.1). Grammar / JSON-schema / tool-call constraints keep output *syntactically* valid in llama.cpp, but XTC still chooses among grammar-valid tokens, so a constrained field can flip semantically (e.g. `true` → `false`).

### X-4 (Medium): XTC coin flips in text-generation-webui are not reproducible from the logged seed
`set_manual_seed()` seeds `torch` only (`text_generation.py:238-255`). `XTCLogitsWarper` flips its coin with Python's global `random.random()` (`sampler_hijack.py:327`), which is never seeded. Re-running a generation with the recorded seed does **not** reproduce which positions XTC fired on. That defeats the forensic re-run the paper's "transparent logging" safeguard depends on.

### X-5 (Low): llama.cpp XTC and final sampler share an RNG starting state when a seed is set
With an explicit `seed`, the XTC sampler (`sampling.cpp:381`) and the final `dist` sampler (`sampling.cpp:414`) each construct `std::mt19937(seed)`. Under libstdc++ a `float` draw consumes one 32-bit word and a `double` draw consumes two (verified locally), so the XTC coin stream is a re-indexed copy of the same words the final sampler uses. The coin is not independent of past token choices. This is not exploitable on its own, but it is a statistical-hygiene defect for any analysis that assumes independent coins. With the default seed, `get_rng_seed()` draws separately for each sampler and they are independent.

### X-6 (Low): The coin is drawn before the eligibility check
All three engines draw the coin first and check |E| ≥ 2 second; the text-generation-webui comment calls this "logically equivalent". The output distribution matches, but RNG consumption no longer depends on content, which changes seed-level reproducibility versus a literal reading of Algorithm 1.

---

## 3. The paper's released artifacts

### A-1 (High): The "code" repository contains no code, data or harness
The paper states (App. C.4): "All code, evaluation infrastructure, and experimental configurations are publicly available at `github.com/Hellisotherpeople/XTC-Head-Aware-Sampling-`." Its NeurIPS checklist answers **Yes** to *Open access to data and code*, citing "experiment harness code, configuration files, prompt suites, and raw experiment outputs" there. It also cites the AMT "full instruction text, rubric, and an anonymized worker-summary CSV" there.

At HEAD, and across **all 18 commits** of history, the repository contains only:

- the LaTeX source (`main.tex`, `preprint.tex`, `neurips_2026.sty`, `refs.bib`, `old_refs.bib`);
- figure PDFs and PNGs;
- two figure-drawing scripts.

There is no XTC implementation, no evaluation harness, no configs, no prompt suites, no raw outputs, no AMT materials and no judge transcripts. The repo README still describes it as an Overleaf draft that "intentionally omits quantitative results."

### A-2 (Medium): Key figures are drawn from hard-coded numbers
`figures/_make_new_figures.py` hard-codes the AMT win/tie/loss percentages (lines 74-76), κ values (line 119), IFEval scores and deltas (lines 232-233), and both judges' paired deltas and CIs (lines 163-172). A comment there says the Opus values "are computed from the per-prompt judge CSVs", but those CSVs are not in the repository, and the script reads no data file. Without the raw outputs (A-1), the human-study and IFEval claims cannot be checked against data.

### A-3 (Low): Provenance metadata in the paper repo
- Commit metadata exposes an author's personal e-mail address and a local machine hostname. They are not reproduced here; anyone can see them with `git log`.
- The camera-ready `main.tex` notes that "the anonymous submission is preserved in git history." Named author files (`preprint.tex`, added 2026-08-15) sit in the same history as the anonymous submission (`b92a882`, 2026-08-20). Whether this mattered for double-blind review depends on when the repository became public, which cannot be determined from git alone.
- The checklist answers **Yes** to the IRB question, but the justification describes a self-classified "minimal-risk" study and does not state that IRB approval or an exemption determination was obtained.

---

## 4. Recommendations

**For operators**
- Put a proxy in front of `llama-server` and KoboldCpp that removes or clamps `xtc_*`, `samplers` and `seed` from client requests.
- If you enable XTC on llama.cpp or KoboldCpp, add EOS/newline protection yourself or keep ρ ≤ 0.15 (the paper's code boundary).
- Do not reuse XTC settings across engines without re-tuning τ.

**For the XTC maintainers and authors**
- Add protected-token support to llama.cpp and KoboldCpp, matching text-generation-webui and Algorithm 1.
- Seed Python `random` (or use a `torch.Generator`) in text-generation-webui's XTC.
- Publish the harness, configs, prompts, raw generations and AMT materials the checklist promises, or correct the checklist.
- State which loader and backend produced each result.
