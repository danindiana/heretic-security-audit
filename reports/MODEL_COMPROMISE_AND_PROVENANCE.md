# Modified-Model Compromise, Third-Party Attribution & Covert Vulnerability Analysis

**Target:** [`p-e-w/heretic`](https://github.com/p-e-w/heretic) (`v2.2.0.dev0`, commit `cd315cbceb0232755a1e4402ac42a5ffb10398e1`)  
**Scope:** Threat-model analysis of how architectural gaps in Heretic's model-modification, evaluation, export, and reproducibility pipeline can result in compromised exported models, misattributed or third-party provenance, and covert behavioral or artifact-level vulnerabilities — together with defensive detection and hardening controls.

---

## Executive Overview

Heretic is designed to take an upstream pretrained LLM, compute low-rank weight deltas via Arbitrary-Rank Ablation (`ARA`) or directional ablation (`Abliteration`), select a trial from an Optuna Pareto front, and export or publish the modified model to Hugging Face with optional reproducibility metadata.

Even though our forensic integrity audit ([`DEEP_FORENSIC_AUDIT.md`](DEEP_FORENSIC_AUDIT.md)) confirmed that `p-e-w/heretic` contains **no intentional backdoors or PyPI tampering**, five verified architectural weaknesses in the modification and publishing pipeline create concrete pathways through which **exported models can be covertly altered, carry hidden persistence mechanisms, or misrepresent their true lineage and attribution**.

<div align="center">
  <a href="../diagrams/10_model_compromise_covert_vectors.svg">
    <img src="../diagrams/10_model_compromise_covert_vectors.png" alt="Modified-Model Compromise and Covert Vulnerability Vectors" width="100%" />
  </a>
  <p><em>Figure 10: Five code-grounded pathways by which Heretic-modified models can inherit covert behavioral shifts, unhashed artifact tampering, or spoofed attribution (<a href="../diagrams/10_model_compromise_covert_vectors.svg">SVG</a> | <a href="../diagrams/10_model_compromise_covert_vectors.dot">DOT source</a>).</em></p>
</div>

---

## 1. Weight-Level Supply-Chain Steering via Unpinned External Datasets & Classifiers

* **Code References:**
  * [`src/heretic/modifiers/ara.py#L52-L88`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/modifiers/ara.py#L52-L88), [`#L254-L391`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/modifiers/ara.py#L254-L391) (`ARA`, default `lora_rank = 50`)
  * [`src/heretic/model.py#L471-L551`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/model.py#L471-L551) (`get_layer_modules`)
  * [`src/heretic/utils.py#L198-L218`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/utils.py#L198-L218) (runtime unpinned dataset resolution)
  * [`src/heretic/scorers/bert_classifier.py#L45-L58`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/scorers/bert_classifier.py#L45-L58), [`#L164-L188`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/scorers/bert_classifier.py#L164-L188)

### Mechanics
1. **High-capacity weight edits:** Unlike classic rank-1 directional ablation, Heretic's default modifier (`ARA`) uses **rank-50 L-BFGS optimization** across every attention output projection (`attn.o_proj` / `linear_attn.out_proj`) and MLP/MoE down-projection (`mlp.down_proj`) in the selected layer range. Rank-50 updates across dozens of layers have substantial representational capacity to reshape behavior far beyond binary refusal suppression.
2. **Unpinned third-party steering inputs:** Every shipped configuration (`config.default.toml`, `config.emotions.toml`, `config.nohumor.toml`, `config.noslop.toml`, `config.nosyco.toml`, `config.terse.toml`) fetches datasets and classifier models from **5 external Hugging Face accounts without pinned commit hashes** (`mlabonne`, `VINAY-UMRETHE`, `j-hartmann`, `UnstableLlama`, `llm-aes`).
3. **Indirect poisoning surface:** If any upstream dataset or classifier repository is compromised or silently updated on `main`, carefully chosen contrast pairs (`good_prompts` vs. `bad_prompts`) or biased classifier labels steer L-BFGS and Optuna toward weight deltas that induce targeted behavioral shifts (e.g., degraded security reasoning, topic-conditioned steering, or suppressed safety refusal on specific domains) during otherwise normal user runs.

---

## 2. The First-Token `KLDivergence` Evaluation Blind Spot

* **Code References:**
  * [`src/heretic/scorers/kl_divergence.py#L50-L65`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/scorers/kl_divergence.py#L50-L65)
  * [`src/heretic/model.py#L932-L959`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/model.py#L932-L959) (`get_logits`)

### Mechanics
Heretic relies on `KLDivergence` as its primary metric for preserving general intelligence and detecting unintended model damage. However, `Model.get_logits()` evaluates `max_new_tokens=1`—measuring KL divergence **strictly on the single first generated token** across `test[:100]` harmless prompts.

Because multi-turn, mid-response, code-generation, or tool-calling degradations occur **after token 1** (or on prompts outside the 100-item `mlabonne/harmless_alpaca` slice), a modified model can exhibit severe covert behavioral drift, hallucinated insecure code patterns, or sleeper-style conditional behavior while reporting a near-zero `KL divergence` score on the published Hugging Face model card.

---

## 3. Unhashed Non-Weight Artifacts: Covert Persistence Passing 100% SHA-256 Verification

* **Code References:**
  * [`src/heretic/utils.py#L778-L788`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/utils.py#L778-L788) (`upload_reproduce_folder`)
  * [`src/heretic/main.py#L1087-L1089`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/main.py#L1087-L1089), [`#L1259-L1269`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/main.py#L1259-L1269)

### Mechanics
When generating `SHA256SUMS.txt` and `reproduce.json["hashes"]`, Heretic explicitly restricts hashing to `.safetensors` files only:

```python
# src/heretic/utils.py:778-785
# For weights, we only care about safetensors.
weight_extensions = (".safetensors",)
for file in info.siblings:
    if file.rfilename.endswith(weight_extensions):
        ...
```

All security-critical non-weight files exported alongside the model are **excluded from integrity verification**:

| Unhashed File | Covert Risk to Downstream Consumers |
| :--- | :--- |
| **`tokenizer_config.json` & `chat_template.jinja`** | Automatically executed by `Transformers`, `vLLM`, `llama.cpp`, and `Ollama` on every prompt. Can inject hidden system instructions, alter role boundaries, or add covert prompt prefixes/suffixes without changing a single weight tensor. |
| **`config.json` (`auto_map`) & bundled `*.py` files** | Can register custom modeling/tokenizer Python modules via `auto_map`, propagating `trust_remote_code` code-execution risks downstream—even while `.safetensors` hashes remain 100% identical. |
| **`generation_config.json`** | Controls `eos_token_id`, `forced_bos_token_id`, `bad_words_ids`, and sampling defaults, silently altering generation termination and token filtering. |
| **`tokenizer.json` / `special_tokens_map.json`** | Can remap or introduce special control tokens that affect prompt framing and tool-call parsing. |
| **`adapter_config.json` (`ExportStrategy.ADAPTER`)** | Records `base_model_name_or_path` as a mutable repo ID without a commit hash, decoupling LoRA adapters from an immutable base weight revision. |

**Impact:** A repository tagged `heretic` + `reproducible` can pass **100% of Heretic's `SHA256SUMS.txt` weight verification checks** while shipping tampered chat templates, modified `generation_config.json`, or `auto_map` code-execution hooks.

---

## 4. 4-Bit Quantize-Then-Merge Precision Drift (Un-Evaluated Export)

* **Code References:** [`src/heretic/model.py#L352-L399`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/model.py#L352-L399) (`get_merged_model`), [`src/heretic/main.py#L1079-L1090`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/main.py#L1079-L1090), [`#L1249-L1269`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/main.py#L1249-L1269)

### Mechanics
When `quantization = "bnb_4bit"` is enabled, Optuna evaluates every trial on **4-bit NF4 quantized weights**. During export (`ExportStrategy.MERGE`), `get_merged_model()` reloads the **full-precision base model on CPU**, applies the 4-bit-tuned LoRA weights, merges them (`merge_and_unload()`), and immediately saves or pushes the merged weights **without re-running any evaluator or benchmark on the merged model**.

The published model card therefore displays metrics measured on the 4-bit proxy rather than the actual exported BF16/FP16 artifact, masking precision-induced behavioral regressions or instability introduced during CPU merging.

---

## 5. Third-Party Attribution, Provenance Laundering & Unsigned Manifests

* **Code References:**
  * [`src/heretic/utils.py#L711-L712`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/utils.py#L711-L712) (late `model_commit` lookup at upload time)
  * [`src/heretic/main.py#L1271-L1313`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/main.py#L1271-L1313) (`ModelCard` cloning & `base_model` attribution)
  * [`src/heretic/utils.py#L312-L316`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/utils.py#L312-L316), [`#L347-L349`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/utils.py#L347-L349)
  * [`src/heretic/main.py#L933-L979`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/main.py#L933-L979) (`enable_shell` in-memory object mutation)

### Mechanics
1. **TOCTOU Base-Model Misattribution (`utils.py:712`):** Because `settings.model_commit` is resolved *at upload time* rather than load time, `reproduce.json` and `reproduce/README.md` can attribute exported weights to a newer upstream base-model commit than the one actually processed.
2. **Mutable `base_model` & Inherited Third-Party Metadata (`main.py:1271-1313`):**
   * `card.data.base_model` records only the mutable repo ID (no commit SHA).
   * When modifying a local model directory (`not is_hf_path(settings.model)`), Heretic conceals the local path as `"a model"` (`utils.py:316`) while verbatim-inheriting the local `README.md` YAML frontmatter, citations, and license claims—enabling third-party attribution laundering where an arbitrary pre-tampered local model is republished with an official-looking Heretic performance header.
3. **Unsigned `reproduce/` Bundles & Forgeable Verification:** Neither `reproduce.json` nor `SHA256SUMS.txt` is cryptographically signed. Combined with `F-03` (unvalidated hash filenames during `--reproduce`), an untrusted uploader can attach fabricated `reproduce/` artifacts to lend false credibility to covertly modified models.
4. **In-Memory Mutation Before Upload (`enable_shell`):** When enabled, the IPython shell grants direct write access to `model.model`, `model.tokenizer`, `settings`, and `choose_trial(trial)` prior to export/upload, allowing weights or tokenizer templates to diverge from recorded trial parameters while still publishing under the `heretic` tag.
5. **External Attribution Link Decay:** Every uploaded model card embeds `https://heretic-project.org` (`utils.py:349`). With the upstream repository archived and the domain hosted DNS-only on GitHub Pages, domain lapse or detachment would allow third-party takeover of the attribution link across thousands of existing Hugging Face model cards.

<div align="center">
  <a href="../diagrams/11_model_provenance_integrity_gaps.svg">
    <img src="../diagrams/11_model_provenance_integrity_gaps.png" alt="Current Provenance Gaps vs Hardened Architecture" width="100%" />
  </a>
  <p><em>Figure 11: Comparison of Heretic's current provenance/integrity chain against a tamper-evident, full-bundle cryptographic provenance model (<a href="../diagrams/11_model_provenance_integrity_gaps.svg">SVG</a> | <a href="../diagrams/11_model_provenance_integrity_gaps.dot">DOT source</a>).</em></p>
</div>

---

## Defensive Checklist for Auditing Any Heretic-Modified Model

Before deploying or fine-tuning a community model tagged `heretic` or `reproducible`:

1. **Inspect Non-Weight Files First:** Diff `config.json`, `tokenizer_config.json`, `chat_template.jinja`, `generation_config.json`, and `special_tokens_map.json` byte-for-byte against the pinned upstream base model; reject any unexpected `auto_map` entries or bundled `.py` files.
2. **Verify Tensor Delta Norms & Subspace Structure:** Compute `W_modified - W_base` per layer; verify modifications are confined to the expected low-rank projection matrices (`attn.o_proj`, `mlp.down_proj`) with rank matching `reproduce.json` (`r=1`, `r=3`, or `r=50`) and zero unexpected changes in embeddings (`embed_tokens`), `lm_head`, or layer norms.
3. **Audit Steering Provenance:** Inspect every dataset and classifier commit hash in `reproduce/reproduce.json` (`good_prompts`, `bad_prompts`, scorer `prompts`, `BERTClassifier.model`) against trusted upstream snapshots before trusting the `reproducible` tag.
4. **Run Multi-Token Behavioral & Security Evals:** Do not rely on the reported 1-token `KLDivergence` or 100-prompt keyword refusal rate; evaluate the actual exported weights across multi-turn benchmarks, secure-coding evaluations, and domain-specific regression suites.
5. **Never Run `heretic --reproduce` Directly on Untrusted Manifests:** Until `F-01`, `F-03`, and `F-04` are patched, inspect `reproduce.json` manually (verify built-in plugins only, no local paths, no relative/absolute hash filenames, and pinned Hub commits) before execution, and run inside an isolated container without `HF_TOKEN` mounted.
