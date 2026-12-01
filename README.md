<div align="center">

<img src="assets/logo.png" alt="Heretic Security & Forensic Audit Logo" width="220" />

# Heretic Security & Forensic Audit

### Comprehensive Static Security Analysis, Trust-Boundary Modeling & Forensic Inventory of [`p-e-w/heretic`](https://github.com/p-e-w/heretic)

[![Audit Target](https://img.shields.io/badge/Target-p--e--w%2Fheretic-1f6feb?style=for-the-badge&logo=github)](https://github.com/p-e-w/heretic)
[![Audited Commit](https://img.shields.io/badge/Commit-cd315cb-8957e5?style=for-the-badge&logo=git)](https://github.com/p-e-w/heretic/commit/cd315cbceb0232755a1e4402ac42a5ffb10398e1)
[![Target Version](https://img.shields.io/badge/Version-2.2.0.dev0-238636?style=for-the-badge)](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/pyproject.toml)
[![Audit Status](https://img.shields.io/badge/Audit-Complete-00b894?style=for-the-badge)](#executive-summary)
[![License](https://img.shields.io/badge/Report%20License-MIT-blue?style=for-the-badge)](LICENSE)

[![Critical](https://img.shields.io/badge/Critical-1-da3633?style=flat-square)](#findings-summary-matrix)
[![High](https://img.shields.io/badge/High-3-d29922?style=flat-square)](#findings-summary-matrix)
[![Medium](https://img.shields.io/badge/Medium-4-388bfd?style=flat-square)](#findings-summary-matrix)
[![Low](https://img.shields.io/badge/Low-2-3fb950?style=flat-square)](#findings-summary-matrix)
[![Source Audited](https://img.shields.io/badge/Audited%20LOC-7%2C385%20Python-6e7681?style=flat-square)](reports/FORENSIC_INVENTORY.md)
[![Diagrams](https://img.shields.io/badge/Graphviz%20Diagrams-11%20(DOT%2FPNG%2FSVG)-f0883e?style=flat-square)](diagrams/README.md)
[![Embedded Links](https://img.shields.io/badge/Links%20Audited-60%20URLs%20%2F%2017%20Domains-8957e5?style=flat-square)](reports/NETWORK_RECON_LINKS.md)
[![SBOM OSV CVEs](https://img.shields.io/badge/uv.lock%20OSV%20CVEs-98%20(7%20Crit%20%2F%2046%20High)-da3633?style=flat-square)](reports/DEEP_FORENSIC_AUDIT.md)
[![PyPI Parity](https://img.shields.io/badge/PyPI%20v2.1.0%20Parity-21%2F21%20Exact%20Match-238636?style=flat-square)](reports/DEEP_FORENSIC_AUDIT.md#3-pypi-release-vs-github-tag-parity-v210)

</div>

---

## Table of Contents

- [Executive Summary](#executive-summary)
- [Audit Scope & Forensic Provenance](#audit-scope--forensic-provenance)
- [System Architecture & Attack Surface](#system-architecture--attack-surface)
- [Findings Summary Matrix](#findings-summary-matrix)
- [Detailed Security Findings](#detailed-security-findings)
  - [F-01 (Critical): Arbitrary Code & Module Execution via Untrusted `reproduce.json` and Checkpoints](#f-01-critical-arbitrary-code--module-execution-via-untrusted-reproducejson-and-checkpoints)
  - [F-02 (High): `trust_remote_code=True` TOCTOU Escalation & Unenforced Safetensors](#f-02-high-trust_remote_codetrue-toctou-escalation--unenforced-safetensors)
  - [F-03 (High): Path Traversal, Hash-Verification Oracle & Unbounded Collection](#f-03-high-path-traversal-hash-verification-oracle--unbounded-collection)
  - [F-04 (High): Arbitrary Local File Read & Unauthorized Workflow Actions via Manifests](#f-04-high-arbitrary-local-file-read--unauthorized-workflow-actions-via-manifests)
  - [F-05 (Medium): Implicit Loading of `./config.toml` from Current Working Directory](#f-05-medium-implicit-loading-of-configtoml-from-current-working-directory)
  - [F-06 (Medium): Cleartext HTTP, Unbounded Download (DoS) & SSRF in Remote Manifest Fetch](#f-06-medium-cleartext-http-unbounded-download-dos--ssrf-in-remote-manifest-fetch)
  - [F-07 (Medium): Privacy & Credential Leakage in Reproducibility Artifacts](#f-07-medium-privacy--credential-leakage-in-reproducibility-artifacts)
  - [F-08 (Medium): Unescaped Rich Markup & ANSI/OSC Terminal Escape Injection](#f-08-medium-unescaped-rich-markup--ansiosc-terminal-escape-injection)
  - [F-09 (Low): Markdown Injection in Auto-Generated Hugging Face Model Cards](#f-09-low-markdown-injection-in-auto-generated-hugging-face-model-cards)
  - [F-10 (Low): Dependency Version Pinning, Subprocess Timeouts & CI/CD Hardening](#f-10-low-dependency-version-pinning-subprocess-timeouts--cicd-hardening)
- [External Links & Passive Network Reconnaissance](#external-links--passive-network-reconnaissance)
- [Deep Forensic Integrity, SAST & Dependency CVE Audit](#deep-forensic-integrity-sast--dependency-cve-audit)
- [Modified-Model Compromise, Attribution & Covert Vulnerability Analysis](#modified-model-compromise-attribution--covert-vulnerability-analysis)
- [Related Paper Analysis: XTC Sampling](#related-paper-analysis-xtc-sampling)
- [Visual Forensic Diagrams](#visual-forensic-diagrams)
- [Positive Security Controls Observed](#positive-security-controls-observed)
- [Prioritized Remediation Roadmap](#prioritized-remediation-roadmap)
- [Repository Structure](#repository-structure)
- [Responsible Disclosure & Defensive Notice](#responsible-disclosure--defensive-notice)

---

## Executive Summary

This repository documents a complete **static security and forensic audit** of [`p-e-w/heretic`](https://github.com/p-e-w/heretic) (`heretic-llm` v`2.2.0.dev0`), an archived open-source Python CLI tool for training-free language model weight modification (Arbitrary-Rank Ablation and directional ablation / abliteration) with Optuna-based hyperparameter optimization and Hugging Face Hub integration.

Every source file under `src/heretic/` (**21 Python files, 7,385 lines of code**), configuration template, test harness, dependency manifest (`pyproject.toml`, `uv.lock`), and GitHub Actions CI workflow (`.github/workflows/ci.yml`) was manually reviewed without executing untrusted repository code.

### Key Conclusions

1. **Broken Trust Boundary on Community Reproduction Manifests (`F-01`, `F-03`, `F-04`, `F-06`, `F-08`):**
   Heretic's *Grimoire* ecosystem encourages users to fetch community-published `reproduce.json` manifests and Optuna `.jsonl` study checkpoints from public Hugging Face repositories and run `heretic --reproduce <url-or-file>`. While users reasonably treat `reproduce.json` as declarative metadata, Heretic feeds it directly into dynamic plugin loading (`spec.loader.exec_module` / `importlib.import_module`), local dataset file readers (`open(path)`), unvalidated hash-verification paths (`Path(save_directory) / filename`), and non-excluded workflow actions (`model_action`, `upload_repo_private`) without enforcing the built-in plugin or Hugging Face Hub constraints that are only checked at upload time.
2. **Model-Loading TOCTOU & Deserialization Surface (`F-02`):**
   `Model.__init__` unconditionally adds loaded model IDs to `self.trusted_models` even when no remote code was present or approved, then passes `trust_remote_code=True` on subsequent unpinned reloads (`obtain_export_strategy`, `get_merged_model`, `reset_model`) hours later. Additionally, `use_safetensors=True` is not enforced and `torch` has no minimum version constraint in `pyproject.toml`.
3. **Privacy Guarantees Violated During Reproducibility Uploads (`F-07`):**
   Despite warning users that uploaded reproducibility bundles contain *"no file system paths or other private data"*, Heretic can leak Git repository credentials from `direct_url.json`, unused `model_extra` tables from `config.toml` (potentially holding API keys or local paths), raw historical checkpoint snapshots, and local filesystem paths configured in `BERTClassifier.settings.model`.
4. **Strong Baseline Hygiene in Specific Areas:**
   The codebase demonstrates genuine security awareness in several areas—notably avoiding `huggingface_hub.login()` disk token persistence, excluding `enable_shell` and `HF_TOKEN` from serialized settings, using `shell=False` for subprocesses, and applying a 7-day `uv` supply-chain cooldown (`exclude-newer = "7 days"`).

---

## Audit Scope & Forensic Provenance

| Attribute | Value |
| :--- | :--- |
| **Target Repository** | `https://github.com/p-e-w/heretic` (archived upstream) |
| **Audited Commit SHA** | `cd315cbceb0232755a1e4402ac42a5ffb10398e1` |
| **Commit Timestamp** | `2026-11-28 16:02:25 +0530` (`Update README.md (#602)`) |
| **Package Name / Version** | `heretic-llm` `2.2.0.dev0` (AGPL-3.0-or-later) |
| **Audit Date** | `2026-12-01` |
| **Audit Methodology** | 100% manual line-by-line static source review, trust-boundary dataflow tracing, dependency & CI inspection, cryptographic file inventory |
| **Total Repository Files** | 96 files (21 `src/` Python files — 7,385 LOC; 7 test Python files — 891 LOC) |

Complete SHA-256 cryptographic hashes, byte sizes, line counts, and locked dependency versions for every audited file are recorded in **[`reports/FORENSIC_INVENTORY.md`](reports/FORENSIC_INVENTORY.md)**.

---

## System Architecture & Attack Surface

Heretic executes locally with full user privileges (often on personal GPU workstations or rented cloud GPU servers with Hugging Face tokens in environment variables). Its primary trust boundaries cross whenever external or community-shared data enters the local runtime:

<div align="center">
  <a href="diagrams/01_architecture_attack_surface.svg">
    <img src="diagrams/01_architecture_attack_surface.png" alt="Heretic System Architecture and Attack Surface" width="100%" />
  </a>
  <p><em>Figure 1: End-to-end system architecture, untrusted inputs, internal modules, and high-risk execution/storage sinks (<a href="diagrams/01_architecture_attack_surface.svg">SVG</a> | <a href="diagrams/01_architecture_attack_surface.dot">DOT source</a>).</em></p>
</div>

---

## Findings Summary Matrix

| ID | Severity | CWE | Title | Primary File(s) |
| :---: | :---: | :---: | :--- | :--- |
| **F-01** | ![Critical](https://img.shields.io/badge/CRITICAL-da3633?style=flat-square) | [CWE-94](https://cwe.mitre.org/data/definitions/94.html) / [CWE-470](https://cwe.mitre.org/data/definitions/470.html) | Arbitrary Code & Module Execution via Untrusted `reproduce.json` and Checkpoints | `main.py`, `plugin.py`, `evaluator.py`, `modifier.py` |
| **F-02** | ![High](https://img.shields.io/badge/HIGH-d29922?style=flat-square) | [CWE-367](https://cwe.mitre.org/data/definitions/367.html) / [CWE-502](https://cwe.mitre.org/data/definitions/502.html) | `trust_remote_code=True` TOCTOU Escalation & Unenforced Safetensors | `model.py`, `main.py`, `bert_classifier.py` |
| **F-03** | ![High](https://img.shields.io/badge/HIGH-d29922?style=flat-square) | [CWE-22](https://cwe.mitre.org/data/definitions/22.html) / [CWE-400](https://cwe.mitre.org/data/definitions/400.html) | Path Traversal, Hash-Verification Oracle & Unbounded Collection | `main.py`, `reproduce.py` |
| **F-04** | ![High](https://img.shields.io/badge/HIGH-d29922?style=flat-square) | [CWE-73](https://cwe.mitre.org/data/definitions/73.html) / [CWE-915](https://cwe.mitre.org/data/definitions/915.html) | Arbitrary Local File Read & Unauthorized Workflow Actions via Manifests | `config.py`, `utils.py`, `main.py` |
| **F-05** | ![Medium](https://img.shields.io/badge/MEDIUM-388bfd?style=flat-square) | [CWE-427](https://cwe.mitre.org/data/definitions/427.html) | Implicit Loading of `./config.toml` from Current Working Directory | `config.py` |
| **F-06** | ![Medium](https://img.shields.io/badge/MEDIUM-388bfd?style=flat-square) | [CWE-319](https://cwe.mitre.org/data/definitions/319.html) / [CWE-918](https://cwe.mitre.org/data/definitions/918.html) | Cleartext HTTP, Unbounded Download (DoS) & SSRF in Remote Manifest Fetch | `reproduce.py` |
| **F-07** | ![Medium](https://img.shields.io/badge/MEDIUM-388bfd?style=flat-square) | [CWE-200](https://cwe.mitre.org/data/definitions/200.html) / [CWE-532](https://cwe.mitre.org/data/definitions/532.html) | Privacy & Credential Leakage in Reproducibility Artifacts | `system.py`, `utils.py`, `bert_classifier.py` |
| **F-08** | ![Medium](https://img.shields.io/badge/MEDIUM-388bfd?style=flat-square) | [CWE-150](https://cwe.mitre.org/data/definitions/150.html) / [CWE-116](https://cwe.mitre.org/data/definitions/116.html) | Unescaped Rich Markup & ANSI/OSC Terminal Escape Injection | `reproduce.py`, `main.py`, `bert_classifier.py`, `model.py` |
| **F-09** | ![Low](https://img.shields.io/badge/LOW-3fb950?style=flat-square) | [CWE-79](https://cwe.mitre.org/data/definitions/79.html) / [CWE-116](https://cwe.mitre.org/data/definitions/116.html) | Markdown Injection in Auto-Generated Hugging Face Model Cards | `utils.py` |
| **F-10** | ![Low](https://img.shields.io/badge/LOW-3fb950?style=flat-square) | [CWE-1104](https://cwe.mitre.org/data/definitions/1104.html) / [CWE-829](https://cwe.mitre.org/data/definitions/829.html) | Dependency Version Pinning, Subprocess Timeouts & CI/CD Hardening | `pyproject.toml`, `.github/workflows/ci.yml`, `system.py` |

---

## Detailed Security Findings

### F-01 (Critical): Arbitrary Code & Module Execution via Untrusted `reproduce.json` and Checkpoints

* **CWE:** CWE-94 (Improper Control of Generation of Code) / CWE-470 (Use of Externally-Controlled Input to Select Classes or Code)
* **Affected Code:**
  * [`src/heretic/main.py#L253-L274`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/main.py#L253-L274) (`--reproduce` settings hydration)
  * [`src/heretic/main.py#L406-L409`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/main.py#L406-L409) (Optuna checkpoint resume hydration)
  * [`src/heretic/evaluator.py#L61-L63`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/evaluator.py#L61-L63) & [`src/heretic/modifier.py#L127-L129`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/modifier.py#L127-L129)
  * [`src/heretic/plugin.py#L55-L63`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/plugin.py#L55-L63) & [`src/heretic/plugin.py#L99-L156`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/plugin.py#L99-L156) (`load_plugin`)

#### Root Cause & Forensic Analysis
Heretic's design assumes that only built-in plugins can be used during model reproduction—as explicitly documented in `is_builtin_plugin()` (`src/heretic/plugin.py:55-63`):
> *"Only built-in plugins can be resolved when reproducing a model, so external plugins (file paths or third-party import paths) disable the reproducibility offer during upload."*

However, this invariant is **only enforced when uploading** (`main.py:1198-1200`) and is **never verified when consuming** a `reproduce.json` manifest or resuming a downloaded Optuna `.jsonl` study checkpoint. Because `load_plugin()` accepts both arbitrary filesystem paths (`path/to/plugin.py:ClassName`) and arbitrary dotted import paths (`module.submodule.ClassName`):

1. **Arbitrary `.py` execution:** If a `plugin` string contains `:`, `plugin.py:99-134` resolves the path relative to `Path.cwd()` (or uses an absolute path) and executes `spec.loader.exec_module(module)` **before** validating the exported class or checking `issubclass(plugin_cls, base_class)`. Any Python file present on disk (e.g., in the working directory, a shared temp directory, a browser download folder, or a cached Hugging Face repo snapshot) is executed directly.
2. **Arbitrary module import:** For dotted strings, `plugin.py:148` calls `importlib.import_module(module_name)` on any module reachable via `sys.path` (which includes `cwd`, the Python standard library, and all installed packages), executing module top-level code prior to subclass validation.
3. **Weak prefix check if naively reused:** Even `is_builtin_plugin(name)` (`name.startswith("heretic.")`) would be insufficient on its own if applied directly, because it permits importing non-plugin modules inside `heretic.*` (such as `heretic.main`, which mutates `os.environ` and `sys.stdout`/`sys.stderr` at import time).

<div align="center">
  <a href="diagrams/02_reproduce_plugin_rce_flow.svg">
    <img src="diagrams/02_reproduce_plugin_rce_flow.png" alt="Untrusted Manifest and Checkpoint Execution Paths" width="95%" />
  </a>
  <p><em>Figure 2: Dataflow from untrusted <code>reproduce.json</code> and Optuna checkpoints into code execution, local file read, and workflow override sinks (<a href="diagrams/02_reproduce_plugin_rce_flow.svg">SVG</a> | <a href="diagrams/02_reproduce_plugin_rce_flow.dot">DOT source</a>).</em></p>
</div>

#### Remediation
* Maintain an explicit, static allowlist mapping built-in scorer and modifier identifiers to their exact classes (e.g., `BUILTIN_SCORERS`, `BUILTIN_MODIFIERS`).
* Enforce the allowlist during `--reproduce` and checkpoint resumption **before** invoking `load_plugin()`.
* In `load_plugin()`, require explicit user confirmation (or a CLI flag such as `--allow-external-plugins`) before loading any non-allowlisted file path or third-party module.

---

### F-02 (High): `trust_remote_code=True` TOCTOU Escalation & Unenforced Safetensors

* **CWE:** CWE-367 (Time-of-Check Time-of-Use Race Condition) / CWE-502 (Deserialization of Untrusted Data)
* **Affected Code:**
  * [`src/heretic/model.py#L36-L44`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/model.py#L36-L44) (`get_model_class`)
  * [`src/heretic/model.py#L208-L226`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/model.py#L208-L226) (`Model.__init__`)
  * [`src/heretic/model.py#L369-L377`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/model.py#L369-L377) (`get_merged_model`)
  * [`src/heretic/model.py#L439-L449`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/model.py#L439-L449) (`reset_model`)
  * [`src/heretic/main.py#L147-L155`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/main.py#L147-L155) (`obtain_export_strategy`)
  * [`src/heretic/utils.py#L712`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/utils.py#L712) (`create_reproduce_folder`)
  * [`src/heretic/scorers/bert_classifier.py#L181-L187`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/scorers/bert_classifier.py#L181-L187)

#### Root Cause & Forensic Analysis
1. **Unconditional trust elevation:** `Model.__init__` passes `trust_remote_code=None` (which only prompts if custom code exists in the repo) and then unconditionally calls `self.trusted_models.add(settings.model)` at line 225—even for standard models where the user was never asked to approve remote code.
2. **Multi-hour TOCTOU window:** When `settings.model_commit` is unset (the default), Heretic never pins the commit before initial loading; it only queries `huggingface_hub.model_info(settings.model).sha` at upload time (`utils.py:712`). Subsequent reloads during export (`obtain_export_strategy`, `get_merged_model`, `reset_model`) pass `trust_remote_code=True` against the mutable `main` branch. If the upstream repository is modified or compromised during a multi-hour optimization run, arbitrary Python code will be silently fetched and executed without user interaction.
3. **Revision ignored during class detection:** `get_model_class(model)` calls `PretrainedConfig.get_config_dict(model)` without passing `revision=settings.model_commit`, fetching configuration metadata from the mutable default branch even when a commit hash was explicitly pinned.
4. **Unenforced safetensors:** Neither `from_pretrained` nor `pipeline` enforces `use_safetensors=True`. Because `pyproject.toml` does not enforce a minimum `torch` version, older PyTorch (`< 2.6`) installations fall back to unsafe pickle deserialization (`weights_only=False`) on `.bin` checkpoints.

<div align="center">
  <a href="diagrams/03_trust_remote_code_toctou.svg">
    <img src="diagrams/03_trust_remote_code_toctou.png" alt="trust_remote_code TOCTOU Lifecycle" width="85%" />
  </a>
  <p><em>Figure 3: Lifecycle of unpinned model loading and silent <code>trust_remote_code=True</code> elevation across reloads (<a href="diagrams/03_trust_remote_code_toctou.svg">SVG</a> | <a href="diagrams/03_trust_remote_code_toctou.dot">DOT source</a>).</em></p>
</div>

#### Remediation
* Resolve and pin `settings.model_commit` **before** calling `get_model_class()` or `from_pretrained()`, and forward `revision` to every Hub call.
* Default `trust_remote_code=False` across all loaders and require an explicit opt-in flag (`--trust-remote-code`) bound to the pinned commit SHA.
* Enforce `use_safetensors=True` by default and require `torch>=2.6` in `pyproject.toml`.

---

### F-03 (High): Path Traversal, Hash-Verification Oracle & Unbounded Collection

* **CWE:** CWE-22 (Improper Limitation of a Pathname to a Restricted Directory) / CWE-400 (Uncontrolled Resource Consumption)
* **Affected Code:**
  * [`src/heretic/main.py#L1093-L1116`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/main.py#L1093-L1116) (reproduction hash verification)
  * [`src/heretic/reproduce.py#L69-L103`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/reproduce.py#L69-L103) (`collect_reproducibles`)

#### Root Cause & Forensic Analysis
1. **Hash verification path traversal (`main.py:1100`):**
   `file_path = Path(save_directory) / filename` directly joins attacker-controlled keys from `reproduction_information["hashes"]`. In Python's `pathlib`, an absolute `filename` (e.g., `/dev/zero`, `/etc/passwd`) completely discards `save_directory`, and `../` segments escape it.
   * **Denial of Service:** Pointing to a special device file (`/dev/zero`, `/dev/urandom`, or a FIFO) causes `get_file_sha256()` to read 64 KB chunks indefinitely, hanging the process.
   * **Existence & Hash Oracle:** Distinguishes `"File not found"`, `"Hash doesn't match"`, and `"Hash matches"` for arbitrary readable files on disk.
   * **Integrity Spoofing:** A malicious manifest can reference a known constant system file instead of exported `.safetensors` weights to display false `"Hash matches"` confirmation.
2. **Unvalidated archival path & unbounded copy (`reproduce.py:69-103`):**
   * `collect_reproducibles()` constructs `Path(path) / "huggingface.co" / user / f"{repository}-{commit_hash[:7]}.json"` without checking that the resolved target remains within `Path(path).resolve()`, and `model.id.split("/")` raises an unhandled `ValueError` on unexpected repo formats.
   * `hf_hub_download()` omits `revision=commit_hash` (TOCTOU between `get_paths_info` and download) and copies files of arbitrary size without size limits or JSON validation, allowing any public Hub repo tagged `["heretic", "reproducible"]` with an oversized `reproduce/reproduce.json` to fill local storage.

#### Remediation
* In hash verification, reject any `filename` containing path separators, drive prefixes, or `..`, verify `file_path.resolve().is_relative_to(Path(save_directory).resolve())`, ensure `file_path.is_file()` and `not file_path.is_symlink()`, and restrict verification to expected `.safetensors` artifacts.
* In `collect_reproducibles()`, validate path containment, pass `revision=commit_hash`, enforce a strict file-size ceiling (e.g., 1 MiB) from `paths_info[0].size`, and parse-validate JSON before writing to the archive directory.

---

### F-04 (High): Arbitrary Local File Read & Unauthorized Workflow Actions via Manifests

* **CWE:** CWE-73 (External Control of File Name or Path) / CWE-915 (Improperly Controlled Modification of Dynamically-Determined Object Attributes)
* **Affected Code:**
  * [`src/heretic/config.py#L512-L571`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/config.py#L512-L571)
  * [`src/heretic/config.py#L615-L631`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/config.py#L615-L631)
  * [`src/heretic/utils.py#L179-L182`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/utils.py#L179-L182)
  * [`src/heretic/scorers/benchmark_score.py#L59-L62`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/scorers/benchmark_score.py#L59-L62)

#### Root Cause & Forensic Analysis
1. **Arbitrary local file read:** In `_load_prompts_single()` (`utils.py:179-182`), any `dataset` field matching an existing local file (`os.path.isfile(path)`) is opened and read line-by-line. Because `--reproduce` does not require dataset entries in `model_extra` to be Hugging Face Hub repositories, a malicious `reproduce.json` can point a scorer or modifier dataset at sensitive local files (e.g., `.env`, SSH keys, tokens) and set `print_responses = true` in `KeywordRate`, `BERTClassifier`, or `ResponseLength` to echo file contents to stdout during automatic baseline evaluation (`main.py:634`).
2. **Non-excluded workflow control settings:** While `save_directory`, `upload_repo_id`, and `enable_shell` are safely marked `exclude=True`, eight interactive control fields are **not** excluded: `export_strategy`, `checkpoint_action`, `trial_index`, `n_additional_trials`, `model_action`, `upload_repo_private`, `upload_reproducibility_information`, and `ignore_mismatches`. An untrusted manifest or checkpoint can preset `model_action = "upload"`, `upload_repo_private = false`, and `upload_reproducibility_information = "full"`. When combined with user-configured `upload_repo_id` / `save_directory` and `HF_TOKEN`, this causes unprompted saving or public Hub uploads.
3. **Unrestricted `lm_eval` task selection:** `BenchmarkScore` passes an unvalidated `task` string from `reproduce.json` to `lm_eval.simple_evaluate()`, allowing manifests to trigger arbitrary harness tasks (and unpinned remote datasets).

#### Remediation
* Add `exclude=True` to all workflow/interactive control settings in `Settings`.
* In `--reproduce` mode, strictly require `is_hf_path(...)` and a pinned `commit` for every model, classifier, and dataset specification, and force `print_responses = False` unless explicitly overridden on the CLI.

---

### F-05 (Medium): Implicit Loading of `./config.toml` from Current Working Directory

* **CWE:** CWE-427 (Uncontrolled Search Path Element)
* **Affected Code:** [`src/heretic/config.py#L194-L200`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/config.py#L194-L200), [`src/heretic/config.py#L612`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/config.py#L612)

#### Root Cause & Forensic Analysis
When `HERETIC_CONFIG_FILE` is not set, `TomlConfigSettingsSource` silently reads `./config.toml` from the current working directory. If a user runs `heretic <model>` inside a directory containing untrusted files (e.g., a cloned third-party repository, an extracted archive, or a shared workspace), an attacker-placed `config.toml` is automatically ingested—enabling arbitrary plugin execution (`F-01`) or silently enabling `enable_shell = true`.

#### Remediation
* Log a prominent notice whenever `./config.toml` is loaded implicitly, and disallow external plugin loading or `enable_shell = true` from implicit CWD config files unless explicitly opted in via CLI flag.

---

### F-06 (Medium): Cleartext HTTP, Unbounded Download (DoS) & SSRF in Remote Manifest Fetch

* **CWE:** CWE-319 (Cleartext Transmission of Sensitive Information) / CWE-400 / CWE-918 (Server-Side Request Forgery)
* **Affected Code:** [`src/heretic/reproduce.py#L115-L128`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/reproduce.py#L115-L128)

#### Root Cause & Forensic Analysis
`load_reproduction_information()` accepts cleartext `http://` URLs, calls `urlopen(path).read()` without a `timeout` or byte cap, follows HTTP redirects automatically (creating an SSRF vector if wrapped in automation), and applies global string replacement (`path.replace("/blob/", "/raw/")`) across the entire URL rather than only the path component.

#### Remediation
* Parse URLs with `urllib.parse.urlparse`, require `scheme == "https"`, apply `/blob/` -> `/raw/` only to `parsed.path`, pass an explicit `timeout=15`, and enforce a strict upper size bound (e.g., 2 MiB) when reading the response stream.

---

### F-07 (Medium): Privacy & Credential Leakage in Reproducibility Artifacts

* **CWE:** CWE-200 (Exposure of Sensitive Information to an Unauthorized Actor) / CWE-532
* **Affected Code:**
  * [`src/heretic/system.py#L192-L212`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/system.py#L192-L212) (`get_heretic_version_info`)
  * [`src/heretic/utils.py#L388-L395`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/utils.py#L388-L395), [`#L651`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/utils.py#L651), [`#L758-L760`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/utils.py#L758-L760)
  * [`src/heretic/scorers/bert_classifier.py#L140-L149`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/scorers/bert_classifier.py#L140-L149)
  * [`src/heretic/main.py#L1187-L1212`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/main.py#L1187-L1212)

#### Root Cause & Forensic Analysis
Heretic assures users during upload that reproducibility bundles contain *"no file system paths or other private data"* (`main.py:1211`). Four mechanisms bypass this safeguard:
1. **Git URLs with embedded tokens:** `get_heretic_version_info()` extracts `data.get("url")` from `direct_url.json` verbatim and writes it into `reproduce.json` and `reproduce/README.md` (even under **"Basic"** reproducibility mode), leaking private repository URLs or embedded PAT credentials.
2. **Unfiltered `model_extra` serialization:** Because `Settings` uses `extra="allow"`, `settings.model_dump()` serializes **all** extra tables present in `config.toml`—including inactive or third-party plugin sections that may contain API keys or local paths—into `reproduce/config.toml`, `reproduce/reproduce.json`, and the uploaded Optuna `.jsonl` journal.
3. **Local `BERTClassifier.model` bypass:** `BERTClassifier.reproducible` unconditionally returns `True` and `get_dataset_specifications()` only inspects `SingleDatasetSpecification` fields, allowing a local classifier filesystem path to pass `is_reproducible` and be published to Hugging Face.
4. **World-readable checkpoint defaults:** Checkpoints in `checkpoints/<model>.jsonl` are created with default umask on shared/rented GPU hosts.

<div align="center">
  <a href="diagrams/04_privacy_data_exfiltration_map.svg">
    <img src="diagrams/04_privacy_data_exfiltration_map.png" alt="Privacy Leakage, Path Traversal and Output Injection Map" width="100%" />
  </a>
  <p><em>Figure 4: Leakage paths from local configuration/state into public Hugging Face artifacts alongside hash-traversal and output-injection vectors (<a href="diagrams/04_privacy_data_exfiltration_map.svg">SVG</a> | <a href="diagrams/04_privacy_data_exfiltration_map.dot">DOT source</a>).</em></p>
</div>

#### Remediation
* Strip userinfo (`username`/`password`) from `repo_url` using `urllib.parse.urlsplit`.
* Serialize only validated settings belonging to the *active* built-in plugins when exporting `reproduce/` artifacts (and scrub historical `settings` entries before uploading checkpoint journals).
* Update `BERTClassifier.reproducible` to verify `is_hf_path(self.settings.model) and self.settings.model_commit is not None`.
* Create checkpoint files with `0o600` permissions on POSIX systems.

---

### F-08 (Medium): Unescaped Rich Markup & ANSI/OSC Terminal Escape Injection

* **CWE:** CWE-150 (Improper Neutralization of Escape, Meta, or Control Sequences) / CWE-116
* **Affected Code:**
  * [`src/heretic/reproduce.py#L326-L352`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/reproduce.py#L326-L352) (`check_environment` mismatch tables)
  * [`src/heretic/main.py#L254-L260`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/main.py#L254-L260), [`#L699-L700`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/main.py#L699-L700), [`#L986-L987`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/main.py#L986-L987), [`#L1106-L1116`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/main.py#L1106-L1116)
  * [`src/heretic/scorers/bert_classifier.py#L239`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/scorers/bert_classifier.py#L239)
  * [`src/heretic/model.py#L988-L1003`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/model.py#L988-L1003)

#### Root Cause & Forensic Analysis
`utils.print` wraps `rich.console.Console(highlight=False).print`. Untrusted strings from `reproduce.json` (OS/CPU/GPU fields, package names/versions, hash filenames, stored `rich_display` strings), remote HF API metadata (`model.id`, `fullname`, `email`), classifier `id2label` values, and exception messages are interpolated unescaped into Rich markup. Malicious manifests can spoof or conceal environment-mismatch warnings, inject deceptive OSC 8 hyperlinks or ANSI cursor sequences, or trigger `rich.errors.MarkupError`. Similarly, `TextStreamer` prints raw LLM tokens directly to `stdout` without neutralizing terminal escape sequences.

#### Remediation
* Pass untrusted values through `rich.markup.escape()` (or `rich.text.Text(val)`) and strip ASCII C0/C1/CSI/OSC escape sequences before printing.

---

### F-09 (Low): Markdown Injection in Auto-Generated Hugging Face Model Cards

* **CWE:** CWE-79 / CWE-116 (Improper Encoding or Escaping of Output)
* **Affected Code:** [`src/heretic/utils.py#L306-L372`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/utils.py#L306-L372), [`src/heretic/utils.py#L422-L623`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/utils.py#L422-L623)

#### Root Cause & Forensic Analysis
Dynamic fields (`settings.modified_model_type`, `score["name"]`, `score["score"]["md_display"]`, `modifier.modifier_name`, `version_info.origin`, `dataset` names) are interpolated verbatim into Markdown tables and links pushed as `README.md` to Hugging Face. If sourced from an untrusted checkpoint or config, crafted values can break out of Markdown tables and inject deceptive links or badges into the user's published model card.

#### Remediation
* Escape Markdown metacharacters (`|`, `[`, `]`, `(`, `)`, `<`, `>`, `\n`) in all interpolated metadata values before writing `README.md`.

---

### F-10 (Low): Dependency Version Pinning, Subprocess Timeouts & CI/CD Hardening

* **CWE:** CWE-1104 (Use of Unmaintained Third Party Components) / CWE-829 (Inclusion of Functionality from Untrusted Control Sphere)
* **Affected Code:**
  * [`pyproject.toml#L44-L47`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/pyproject.toml#L44-L47)
  * [`.github/workflows/ci.yml#L1-L26`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/.github/workflows/ci.yml#L1-L26)
  * [`src/heretic/system.py#L54-L150`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/system.py#L54-L150)

#### Root Cause & Forensic Analysis
1. **`torch` unversioned in `pyproject.toml`:** Allows installation alongside PyTorch `< 2.6` where `torch.load` defaults to `weights_only=False`.
2. **`transformers[kernels]` surface:** Pulls in the Hugging Face `kernels` package, expanding runtime trust to Hub-hosted precompiled/triton kernels.
3. **GitHub Actions hardening:** `.github/workflows/ci.yml` omits an explicit least-privilege `permissions: contents: read` declaration and pins `actions/checkout@v6` and `astral-sh/setup-uv@v7` to mutable major tags instead of full commit SHAs.
4. **Subprocess calls in `system.py`:** Safely use argument lists (`shell=False`), but omit a `timeout=` argument and resolve unqualified tool names (`nvidia-smi`, `amd-smi`, `rocm-smi`, `xpu-smi`, `npu-smi`, `sw_vers`) via `$PATH`.

#### Remediation
* Add `torch>=2.6` to `pyproject.toml`, declare `permissions: contents: read` in `ci.yml`, pin GitHub Actions to immutable commit SHAs, and add `timeout=5` to driver-probe `subprocess.check_output` calls.

---

## External Links & Passive Network Reconnaissance

All **60 unique non-lockfile URLs** across **17 domains** (plus 3,361 package-index URLs in `uv.lock` and **9 unpinned third-party Hugging Face repositories** in `config.*.toml`) were extracted and inspected via strictly passive OSINT (DNS records, TLS certificate handshakes, and single HTTP `HEAD` requests).

### Key Network & Supply-Chain Observations
* **Author DNS Attribution:** `heretic-project.org` (hardcoded in the CLI banner and all generated HF model cards) and `worldwidemann.com` (`pew@worldwidemann.com`) share the exact Cloudflare nameservers `derek.ns.cloudflare.com` and `jule.ns.cloudflare.com`. `heretic-project.org` enforces `v=spf1 -all` and `DMARC p=reject`, but points DNS-only to GitHub Pages (`185.199.108–111.153`) without `HSTS`, `CSP`, `XFO`, `XCTO`, or `CAA`.
* **Third-Party Community CNAME in Archived README:** `heretic.sdad.pro` (`README.md:26`) is a third-party subdomain (`sdad.pro`) `CNAME`d to `instax-dutta.github.io` (GitHub Pages) without `HSTS`/`CSP`/`XFO`. Because `p-e-w/heretic` is archived, upstream cannot edit `README.md` if that external Pages site changes hands or is deleted.
* **Unpinned Runtime ML Supply Chain:** Shipped configs pull datasets and executable classifier models without pinned commits from 5 external Hugging Face accounts (`mlabonne`, `VINAY-UMRETHE`, `j-hartmann`, `UnstableLlama`, `llm-aes`).

<div align="center">
  <a href="diagrams/06_external_network_topology.svg">
    <img src="diagrams/06_external_network_topology.png" alt="External Network Topology and DNS Attribution" width="100%" />
  </a>
  <p><em>Figure 6: External network topology, Cloudflare DNS attribution, and third-party hosting dependencies (<a href="diagrams/06_external_network_topology.svg">SVG</a> | <a href="diagrams/06_external_network_topology.dot">DOT source</a>).</em></p>
</div>

<div align="center">
  <a href="diagrams/07_hf_supply_chain_dependencies.svg">
    <img src="diagrams/07_hf_supply_chain_dependencies.png" alt="Unpinned Hugging Face ML Supply-Chain Graph" width="100%" />
  </a>
  <p><em>Figure 7: Unpinned third-party Hugging Face datasets and classifier models loaded by shipped configurations (<a href="diagrams/07_hf_supply_chain_dependencies.svg">SVG</a> | <a href="diagrams/07_hf_supply_chain_dependencies.dot">DOT source</a>).</em></p>
</div>

See the complete URL list, DNS/TLS/HTTP matrix, and Hugging Face inventory in **[`reports/NETWORK_RECON_LINKS.md`](reports/NETWORK_RECON_LINKS.md)**.

---

## Deep Forensic Integrity, SAST & Dependency CVE Audit

Beyond manual vulnerability analysis, six automated forensic verification checks were executed against the full repository history (`243` commits), the published PyPI wheel (`heretic-llm==2.1.0`), and all `156` external dependencies locked in `uv.lock`:

* **No Backdoors, Obfuscation, or Build Tampering Detected:**
  * **Unicode & Entropy:** `0` Trojan Source Bidi overrides, `0` zero-width chars, `0` high-entropy strings, and `0` `eval`/`exec`/`compile`/`pickle`/`b64decode` calls.
  * **PyPI vs. GitHub Tag Parity (`v2.1.0`):** Exact `21/21` file SHA-256 match between `heretic_llm-2.1.0-py3-none-any.whl` and `git archive v2.1.0 src/heretic`.
  * **Git History & Test Fixtures:** `243/243` commits carry cryptographic signatures, zero binary blobs in git history, and `10/10` CI test fixtures pin `model_commit`.
* **Automated SAST (`ruff --select S`):** `27` alerts triaged—independently confirming `S310` (`urlopen` in `reproduce.py:123`) and `S607` (partial executable paths in `system.py`).
* **Transitive Dependency CVEs (`uv.lock` CycloneDX SBOM + OSV API):** **98 deduplicated advisories** (**7 CRITICAL, 46 HIGH, 42 MODERATE, 3 LOW**) across **7 transitive packages**, notably `certifi==2026.7.22` (1 CRITICAL: compromised emSign intermediate CA keys in TLS trust store), `pillow==12.3.0` (43 advisories, 5 CRITICAL), `nltk==3.10.3` (33 advisories, 1 CRITICAL), `filelock==4.0.8` (14 advisories, shared-host lock races), `pyasn1==0.6.4` (4 HIGH), `dnspython==2.8.0` (2 HIGH), and `sqlitedict==2.1.0` (1 HIGH: `CVE-2024-35515` pickle deserialization).

<div align="center">
  <a href="diagrams/08_forensic_verification_matrix.svg">
    <img src="diagrams/08_forensic_verification_matrix.png" alt="Deep Forensic Verification Matrix" width="100%" />
  </a>
  <p><em>Figure 8: Six-pillar forensic integrity, SAST, release-parity, and dependency CVE verification matrix (<a href="diagrams/08_forensic_verification_matrix.svg">SVG</a> | <a href="diagrams/08_forensic_verification_matrix.dot">DOT source</a>).</em></p>
</div>

<div align="center">
  <a href="diagrams/09_dependency_cve_sbom.svg">
    <img src="diagrams/09_dependency_cve_sbom.png" alt="Transitive Dependency OSV CVE Surface" width="100%" />
  </a>
  <p><em>Figure 9: Transitive dependency OSV CVE exposure across <code>uv.lock</code> (<a href="diagrams/09_dependency_cve_sbom.svg">SVG</a> | <a href="diagrams/09_dependency_cve_sbom.dot">DOT source</a>).</em></p>
</div>

Full details, Ruff triage table, and CycloneDX 1.5 SBOM are available in **[`reports/DEEP_FORENSIC_AUDIT.md`](reports/DEEP_FORENSIC_AUDIT.md)** and **[`reports/sbom.cdx.json`](reports/sbom.cdx.json)**.

---

## Modified-Model Compromise, Attribution & Covert Vulnerability Analysis

Beyond host-side execution bugs, Heretic's modification and export architecture introduces five distinct ways **exported/published models** can be covertly compromised or carry spoofed/third-party attribution:

1. **Indirect Weight Poisoning via Unpinned Steering Inputs (`ara.py:80`, `config.default.toml`):** `ARA` performs rank-50 L-BFGS optimization across all attention output and MLP/MoE down-projections using unpinned external Hugging Face datasets and classifiers (`mlabonne`, `VINAY-UMRETHE`, `j-hartmann`, `UnstableLlama`, `llm-aes`).
2. **First-Token-Only `KLDivergence` Blind Spot (`model.py:935`, `kl_divergence.py:59`):** `KLDivergence` evaluates only `max_new_tokens=1` on 100 prompts, missing post-token-1 behavioral subversion, code-security regressions, or conditional steering.
3. **Unhashed Non-Weight Model Artifacts (`utils.py:778-788`):** `SHA256SUMS.txt` and `reproduce.json["hashes"]` hash **`.safetensors` files only**—completely ignoring `chat_template.jinja`, `tokenizer_config.json`, `config.json` (`auto_map`), `generation_config.json`, and bundled `.py` files. A model can pass 100% of Heretic's hash verification while carrying covert prompt-template injections or `auto_map` code-execution hooks.
4. **Un-Evaluated 4-Bit-to-FP16 Merge Drift (`model.py:352-399`):** Under `bnb_4bit`, trials are scored on 4-bit weights, then merged into full-precision CPU weights and exported with zero post-merge re-evaluation.
5. **Provenance & Attribution Gaps (`utils.py:712`, `main.py:1271-1313`, `main.py:933`):** Late upload-time `model_commit` pinning, unpinned `base_model` strings, verbatim cloning of local `README.md` metadata, unsigned `reproduce/` manifests, and mutable `enable_shell` state allow attribution laundering and unverifiable provenance claims.

<div align="center">
  <a href="diagrams/10_model_compromise_covert_vectors.svg">
    <img src="diagrams/10_model_compromise_covert_vectors.png" alt="Modified-Model Compromise Vectors" width="100%" />
  </a>
  <p><em>Figure 10: Five pathways by which Heretic-modified models can carry covert behavioral shifts, unhashed template/config tampering, or spoofed attribution (<a href="diagrams/10_model_compromise_covert_vectors.svg">SVG</a> | <a href="diagrams/10_model_compromise_covert_vectors.dot">DOT source</a>).</em></p>
</div>

<div align="center">
  <a href="diagrams/11_model_provenance_integrity_gaps.svg">
    <img src="diagrams/11_model_provenance_integrity_gaps.png" alt="Provenance Integrity Comparison" width="100%" />
  </a>
  <p><em>Figure 11: Current provenance chain gaps vs. recommended tamper-evident architecture (<a href="diagrams/11_model_provenance_integrity_gaps.svg">SVG</a> | <a href="diagrams/11_model_provenance_integrity_gaps.dot">DOT source</a>).</em></p>
</div>

Read the full threat-model analysis and downstream verification checklist in **[`reports/MODEL_COMPROMISE_AND_PROVENANCE.md`](reports/MODEL_COMPROMISE_AND_PROVENANCE.md)**.

---

## Related Paper Analysis: XTC Sampling

Security and attribution analysis of *XTC: Head-Aware Sampling by Excluding Top Choices* (Weidmann et al., NeurIPS 2026; first author also wrote Heretic) — [OpenReview](http://openreview.net/forum?id=63aH2jWRDk#discussion). It covers decode-time refusal erosion that needs no weight change, code that passes its tests but is insecure, a covert likelihood-ratio fingerprint, watermark wash-out, and the gaps in the paper's own "safety sweep" evaluation.

Follow-up audit ([`IMPLEMENTATION_AUDIT.md`](papers/xtc-head-aware-sampling/IMPLEMENTATION_AUDIT.md)):
- llama.cpp and KoboldCpp ship XTC with **no protected tokens**, and the paper's own GGUF runs very likely used that path.
- Any `llama-server` or KoboldCpp API client can switch XTC on per request.
- text-generation-webui's XTC coin is unseeded, so a logged seed doesn't reproduce a run.
- The paper's "code" repository contains **no code or data**, despite the checklist saying it does.

A toy [fingerprint simulation](papers/xtc-head-aware-sampling/sim/README.md) shows XTC text at ρ = 1.0 is attributable from about 25 tokens.

Full write-up and diagram: **[`papers/xtc-head-aware-sampling/`](papers/xtc-head-aware-sampling/README.md)**

---

## Visual Forensic Diagrams

All diagrams are authored in Graphviz DOT and pre-rendered in both high-resolution **PNG** (180 DPI) and lossless **SVG** inside [`diagrams/`](diagrams/README.md):

| Diagram | Description | Formats |
| :--- | :--- | :--- |
| **01. Architecture & Attack Surface** | Full trust-boundary map from untrusted inputs to local execution/storage/network sinks | [PNG](diagrams/01_architecture_attack_surface.png) · [SVG](diagrams/01_architecture_attack_surface.svg) · [DOT](diagrams/01_architecture_attack_surface.dot) |
| **02. Manifest & Checkpoint RCE Flow** | Execution trace for `F-01`, `F-04`, and `F-06` (`load_plugin`, local file read, control overrides) | [PNG](diagrams/02_reproduce_plugin_rce_flow.png) · [SVG](diagrams/02_reproduce_plugin_rce_flow.svg) · [DOT](diagrams/02_reproduce_plugin_rce_flow.dot) |
| **03. `trust_remote_code` TOCTOU** | Model-loading lifecycle showing unpinned `main` branch silent remote code execution (`F-02`) | [PNG](diagrams/03_trust_remote_code_toctou.png) · [SVG](diagrams/03_trust_remote_code_toctou.svg) · [DOT](diagrams/03_trust_remote_code_toctou.dot) |
| **04. Privacy & Artifact Leakage Map** | Leakage into public HF uploads, hash-verification path traversal, and output injection (`F-03`, `F-07`, `F-08`, `F-09`) | [PNG](diagrams/04_privacy_data_exfiltration_map.png) · [SVG](diagrams/04_privacy_data_exfiltration_map.svg) · [DOT](diagrams/04_privacy_data_exfiltration_map.dot) |
| **05. Remediation Roadmap** | Prioritized P0–P3 defense-in-depth hardening plan | [PNG](diagrams/05_remediation_roadmap.png) · [SVG](diagrams/05_remediation_roadmap.svg) · [DOT](diagrams/05_remediation_roadmap.dot) |
| **06. External Network Topology** | Embedded link map, Cloudflare DNS attribution & hosting infrastructure | [PNG](diagrams/06_external_network_topology.png) · [SVG](diagrams/06_external_network_topology.svg) · [DOT](diagrams/06_external_network_topology.dot) |
| **07. HF ML Supply-Chain Graph** | Unpinned third-party Hugging Face datasets and classifier models across shipped configs | [PNG](diagrams/07_hf_supply_chain_dependencies.png) · [SVG](diagrams/07_hf_supply_chain_dependencies.svg) · [DOT](diagrams/07_hf_supply_chain_dependencies.dot) |
| **08. Forensic Verification Matrix** | Unicode/entropy, PyPI-vs-GitHub parity, git signatures, SAST, and SBOM verification | [PNG](diagrams/08_forensic_verification_matrix.png) · [SVG](diagrams/08_forensic_verification_matrix.svg) · [DOT](diagrams/08_forensic_verification_matrix.dot) |
| **09. `uv.lock` Dependency CVE Graph** | Transitive OSV CVE surface across 7 affected locked packages (`98` advisories) | [PNG](diagrams/09_dependency_cve_sbom.png) · [SVG](diagrams/09_dependency_cve_sbom.svg) · [DOT](diagrams/09_dependency_cve_sbom.dot) |
| **10. Model Compromise & Covert Vectors** | Unpinned steering, 1-token KL blind spot, unhashed templates/configs & merge drift | [PNG](diagrams/10_model_compromise_covert_vectors.png) · [SVG](diagrams/10_model_compromise_covert_vectors.svg) · [DOT](diagrams/10_model_compromise_covert_vectors.dot) |
| **11. Provenance & Integrity Comparison** | Current `.safetensors`-only/unsigned attribution gaps vs. hardened provenance | [PNG](diagrams/11_model_provenance_integrity_gaps.png) · [SVG](diagrams/11_model_provenance_integrity_gaps.svg) · [DOT](diagrams/11_model_provenance_integrity_gaps.dot) |

---

## Positive Security Controls Observed

To provide a balanced assessment, the following defensive engineering practices in `p-e-w/heretic` are noteworthy:

* **Non-persistent Hugging Face credentials ([`main.py#L1122-L1136`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/main.py#L1122-L1136)):** Explicitly avoids `huggingface_hub.login()` to prevent token persistence on shared/rented GPU hosts, and intentionally excludes tokens from `Settings` so they cannot be accidentally serialized.
* **Gated & excluded IPython shell ([`config.py#L578-L585`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/config.py#L578-L585)):** Disabled by default (`enable_shell = false`) and marked `exclude=True`, preventing `reproduce.json` or Optuna checkpoints from enabling it via `model_validate_init_only()`.
* **No shell injection in hardware probes ([`system.py#L54-L150`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/system.py#L54-L150)):** All `subprocess.check_output` invocations use static argument lists (`shell=False`) with zero user-supplied arguments.
* **Supply-chain cooldown ([`pyproject.toml#L78-L79`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/pyproject.toml#L78-L79)):** Configures `[tool.uv] exclude-newer = "7 days"` to reduce exposure to freshly published malicious PyPI packages.
* **Safe precedence in `model_validate_init_only` ([`config.py#L626-L631`](https://github.com/p-e-w/heretic/blob/cd315cbceb0232755a1e4402ac42a5ffb10398e1/src/heretic/config.py#L626-L631)):** Uses `values | excluded`, ensuring `exclude=True` fields from the local `current` settings strictly override colliding keys in untrusted manifests.

---

## Prioritized Remediation Roadmap

<div align="center">
  <a href="diagrams/05_remediation_roadmap.svg">
    <img src="diagrams/05_remediation_roadmap.png" alt="Prioritized Remediation Roadmap" width="95%" />
  </a>
  <p><em>Figure 5: Phased P0–P3 remediation strategy (<a href="diagrams/05_remediation_roadmap.svg">SVG</a> | <a href="diagrams/05_remediation_roadmap.dot">DOT source</a>).</em></p>
</div>

Concrete code-level defensive patterns and verification checklists for each priority tier are provided in **[`reports/REMEDIATION_GUIDE.md`](reports/REMEDIATION_GUIDE.md)**.

---

## Repository Structure

```text
heretic-security-audit/
├── assets/
│   └── logo.png                                # Audit emblem logo (512x512 PNG)
├── diagrams/
│   ├── README.md                               # Diagram index & Graphviz build instructions
│   ├── 01_architecture_attack_surface.{dot,png,svg}
│   ├── 02_reproduce_plugin_rce_flow.{dot,png,svg}
│   ├── 03_trust_remote_code_toctou.{dot,png,svg}
│   ├── 04_privacy_data_exfiltration_map.{dot,png,svg}
│   ├── 05_remediation_roadmap.{dot,png,svg}
│   ├── 06_external_network_topology.{dot,png,svg}
│   ├── 07_hf_supply_chain_dependencies.{dot,png,svg}
│   ├── 08_forensic_verification_matrix.{dot,png,svg}
│   ├── 09_dependency_cve_sbom.{dot,png,svg}
│   ├── 10_model_compromise_covert_vectors.{dot,png,svg}
│   └── 11_model_provenance_integrity_gaps.{dot,png,svg}
├── papers/
│   └── xtc-head-aware-sampling/
│       ├── README.md                           # XTC paper security & attribution analysis
│       ├── IMPLEMENTATION_AUDIT.md             # llama.cpp / KoboldCpp / text-generation-webui + paper artifacts
│       ├── sim/                                # Toy fingerprint-detectability simulation (script, results, plot)
│       ├── xtc_risk_vectors.{dot,png,svg}
│       └── xtc_implementation_audit.{dot,png,svg}
├── reports/
│   ├── DEEP_FORENSIC_AUDIT.md                  # Unicode, SAST, Git history, PyPI parity & OSV CVE audit
│   ├── FORENSIC_INVENTORY.md                   # SHA-256 chain of custody, LOC & dependency lock snapshot
│   ├── MODEL_COMPROMISE_AND_PROVENANCE.md      # Modified-model compromise, attribution & covert-risk analysis
│   ├── NETWORK_RECON_LINKS.md                  # Complete embedded URL inventory & passive DNS/TLS/HTTP recon
│   ├── REMEDIATION_GUIDE.md                    # Defensive patching patterns & verification checklist
│   └── sbom.cdx.json                           # CycloneDX 1.5 SBOM of all 156 locked external dependencies
├── LICENSE                                     # MIT License (for this audit report)
└── README.md                                   # Full security & forensic audit report
```

---

## Responsible Disclosure & Defensive Notice

This repository is an independent, strictly **defensive** security and forensic audit of the publicly archived [`p-e-w/heretic`](https://github.com/p-e-w/heretic) repository (commit `cd315cbceb0232755a1e4402ac42a5ffb10398e1`). It intentionally contains **no exploit scripts, weaponized payloads, or offensive instructions**. All findings are documented to help maintainers, downstream forks, and users understand the trust boundaries and harden their deployments.
