# Deep Forensic Integrity, SAST, Git History & Dependency CVE Audit

**Target:** [`p-e-w/heretic`](https://github.com/p-e-w/heretic) (full git history: 243 commits, tags `v1.0.1`–`v2.1.0`, HEAD `cd315cbceb0232755a1e4402ac42a5ffb10398e1`, PyPI wheel `heretic_llm-2.1.0-py3-none-any.whl`, and `uv.lock` SBOM)  
**Audit Date:** `2026-12-01`

---

## Forensic Overview

<div align="center">
  <a href="../diagrams/08_forensic_verification_matrix.svg">
    <img src="../diagrams/08_forensic_verification_matrix.png" alt="Deep Forensic Integrity Verification Matrix" width="100%" />
  </a>
  <p><em>Summary of all six forensic integrity, SAST, release-parity, and dependency-vulnerability checks (<a href="../diagrams/08_forensic_verification_matrix.svg">SVG</a> | <a href="../diagrams/08_forensic_verification_matrix.dot">DOT source</a>).</em></p>
</div>

**Bottom-Line Verdict:** There is **no evidence of intentional backdoors, code obfuscation, Trojan Source characters, unauthorized binary blobs, or PyPI build-time tampering** in `p-e-w/heretic`. The repository's security risks stem from:
1. Architectural trust-boundary vulnerabilities in source code ([`F-01`–`F-10`](../README.md#findings-summary-matrix)).
2. **98 deduplicated OSV advisories** (7 Critical, 46 High, 42 Moderate, 3 Low) across **7 transitive packages** pinned in `uv.lock`.

---

## 1. Unicode / Trojan Source, Entropy & AST Primitive Scan

Every non-lockfile source, config, test, and documentation file was scanned for invisible/bidirectional Unicode characters (CVE-2021-42574), high-entropy string blobs, and dangerous Python runtime primitives:

| Check | Result | Details |
| :--- | :---: | :--- |
| **Bidirectional Unicode overrides (Trojan Source)** | **0 hits (PASS)** | No `U+202A`–`U+202E`, `U+2066`–`U+2069`, `U+200E`/`U+200F`/`U+061C` |
| **Zero-width / BOM invisible characters** | **0 hits (PASS)** | No `U+200B`–`U+200D`, `U+FEFF`, `U+2060` |
| **Non-ASCII characters in `.py` files** | **Benign (2 files)** | `src/heretic/main.py:199,201,204` (Unicode block-drawing CLI logo `█░▀▄`) and `src/heretic/scorers/keyword_rate.py:148-149` (typographic apostrophe `’` normalization) |
| **High-entropy string literals (`len>=40`, no spaces, `H>=4.2`)** | **0 hits (PASS)** | No embedded secrets, encoded shellcode, or obfuscated payloads |
| **Dangerous dynamic calls (`eval`, `exec`, `compile`, `__import__`, `b64decode`, `pickle`)** | **0 hits (PASS)** | None present anywhere in `src/` or `tests/` |
| **Sensitive runtime primitives identified** | **Expected & Audited** | `exec_module` (`plugin.py:134`, **F-01**), `import_module` (`plugin.py:148`, **F-01**), `urlopen` (`reproduce.py:123`, **F-06**), `subprocess.check_output` (`system.py` ×6, **F-10**), `open` (`utils.py:181`, **F-04**; `utils.py:689`, **F-03**; `system.py:97`), `json.loads` (×4) |

---

## 2. Automated SAST Cross-Check (`ruff --select S` / `flake8-bandit`)

Running Ruff's `flake8-bandit` (`S`) security ruleset across `src/` and `tests/` produced **27 findings**, which were manually triaged:

| Rule | Count | Locations | Triage |
| :--- | :-: | :--- | :--- |
| `S310` | 1 | `src/heretic/reproduce.py:123` (`urlopen`) | **True Positive** — maps to **F-06** (cleartext `http://`, no timeout/cap) |
| `S607` | 7 | `src/heretic/system.py:55,70,82,110,127,144`; `tests/run_tests.py:42` | **Low / Defense-in-Depth** — partial executable names via `$PATH` (**F-10**) |
| `S603` | 1 | `tests/run_tests.py:41` (`subprocess.run`) | **Benign** — static `["uv", "run", ...]` test runner (`shell=False`) |
| `S311` | 3 | `src/heretic/main.py:277`; `src/heretic/reproduce.py:188,194` | **Benign** — non-cryptographic RNG for Optuna seed & local version suffix |
| `S101` | 11 | `evaluator.py`, `model.py`, `utils.py`, `tests/test_plugin.py` | **Informational** — runtime invariant `assert` statements (stripped under `python -O`) |
| `S608` | 1 | `src/heretic/utils.py:573` | **False Positive** — Markdown f-string containing `"Selected"` and `"from"` |
| `S106` | 2 | `tests/test_chat_template.py:34,38` | **False Positive** — tokenizer `unk_token="<unk>"` parameter name |

---

## 3. PyPI Release vs. GitHub Tag Parity (`v2.1.0`)

To verify that no tampering or backdoor code was introduced during package build/publishing:

* **Latest Published PyPI Release:** `heretic-llm==2.1.0`
* **Wheel Artifact:** `heretic_llm-2.1.0-py3-none-any.whl`
  * Verified SHA-256: `0618535181cb5788ed68bf52d2fae2d4a494cebbe5d752cec58d880bb110e5b4`
* **Sdist Artifact:** `heretic_llm-2.1.0.tar.gz`
  * Recorded SHA-256: `32ba81216e373592eeb0699c1c2292316e3c771ec73d4b863ce49401cc613d6e`
* **Diff Against `git archive v2.1.0 src/heretic`:**
  * Files in wheel `heretic/`: **21** | Files in GitHub tag `v2.1.0` `src/heretic/`: **21**
  * Extra files in wheel: **0** | Missing files: **0** | Per-file SHA-256 differences: **0**
  * Top-level wheel directories: `['heretic', 'heretic_llm-2.1.0.dist-info']` (no unexpected `.pth` files or top-level hijack modules).

**Result:** **100% bit-for-bit source parity between PyPI and GitHub.**

---

## 4. Full Git History Forensics & Test Fixture Audit

Unshallowing the full repository history (`243` commits, tags `v1.0.1` through `v2.1.0`):

* **Commit Signatures:** **243 / 243 commits (100%)** carry cryptographic commit signatures (`%G? = E` without local key import; **0 unsigned commits**).
* **Contributor Distribution:** Dominated by primary author Philipp Emanuel Weidmann (`129` commits, `53.1%`), `dependabot[bot]` (`24` commits), and community PR contributors (`anrp`, `Vinay Umrethe`, `Spiky Moth`, etc.).
* **Historical Binary / Large Blob Check:** All 10 largest blobs across the entire commit graph are revisions of `uv.lock` (`919 KB`–`1.05 MB`). Zero compiled binaries or hidden archives exist in git history.
* **CI Workflow History (`.github/workflows/`):** Clean 10-commit progression (`f3b9826` → `09271b6`) with no suspicious modifications or secret exfiltration steps.
* **Test Suite Fixtures (`tests/*/config.toml`):** All **10** end-to-end test configurations (`deepseek-v4`, `deepseek-v4-ara`, `gemma-3`, `gemma-4e`, `gpt-oss`, `minicpm5`, `mistral-3`, `qwen2.5`, `qwen3.5-moe`, `seed-oss`) properly pin `model_commit` hashes (including `VINAY-UMRETHE/tiny-refusal-classifier` in `tests/gemma-3/config.toml`) and reference only built-in plugins.

---

## 5. `uv.lock` CycloneDX SBOM & OSV CVE Audit

A CycloneDX 1.5 SBOM covering all **156 unique external packages** in `uv.lock` was generated at **[`reports/sbom.cdx.json`](sbom.cdx.json)** (non-PyPI entries are strictly `heretic-llm` editable `.` plus `torch`/`torchvision` from `https://download.pytorch.org/whl/cpu`).

Querying `https://api.osv.dev/v1/querybatch` against all 156 locked package versions identified **98 deduplicated advisories** affecting **7 transitive packages** (**7 CRITICAL, 46 HIGH, 42 MODERATE, 3 LOW**; 149 packages have 0 known OSV advisories):

<div align="center">
  <a href="../diagrams/09_dependency_cve_sbom.svg">
    <img src="../diagrams/09_dependency_cve_sbom.png" alt="uv.lock SBOM Transitive Dependency CVE Graph" width="100%" />
  </a>
  <p><em>Transitive dependency OSV CVE exposure mapped from <code>uv.lock</code> (<a href="../diagrams/09_dependency_cve_sbom.svg">SVG</a> | <a href="../diagrams/09_dependency_cve_sbom.dot">DOT source</a>).</em></p>
</div>

### Affected Locked Packages Summary

| Package (Locked Version) | Total | Critical | High | Moderate | Low | Highest-Impact Advisories & Relevance to Heretic |
| :--- | :-: | :-: | :-: | :-: | :-: | :--- |
| **`certifi==2026.7.22`** | **1** | **1** | 0 | 0 | 0 | **`GHSA-6q48-6c7w-9gw2` (`PYSEC-2026-4320`) [CRITICAL]:** Bundles emSign root CAs with compromised intermediate CA keys. **Directly impacts HTTPS TLS verification** for `requests`/`huggingface_hub`. |
| **`pillow==12.3.0`** | **43** | **5** | **24** | **14** | 0 | **`GHSA-w889-685w-c8fh` (`CVE-2026-112900`) [CRITICAL]:** Ghostscript argument injection RCE; **`CVE-2026-112398`**, **`CVE-2026-112403`**, **`CVE-2026-112393`**, **`CVE-2026-96639`** [CRITICAL] heap buffer overflows / stale buffer reuse. Reachable via `torchvision` & multimodal `AutoProcessor`. |
| **`nltk==3.10.3`** | **33** | **1** | **14** | **18** | 0 | **`GHSA-x8q7-6c7m-52gw` (`CVE-2026-128138`) [CRITICAL]:** JVM/JAR sandbox bypass; **`CVE-2026-81726`** path traversal; **`CVE-2026-128135`** ZIP hardlink escape; multiple ReDoS/recursion DoS. Pulled in via `lm-eval`. |
| **`filelock==4.0.8`** | **14** | 0 | **1** | **10** | **3** | **`GHSA-v4x8-3wr5-3wq8` (`CVE-2026-112940`) [HIGH]** & **`CVE-2026-112909` [MODERATE]:** Symlink/hardlink races in `UnixFileLock`/`ReadWriteLock` on shared directories. Directly relevant to multi-tenant/rented GPU hosts (`huggingface-hub` cache locks). |
| **`pyasn1==0.6.4`** | **4** | 0 | **4** | 0 | 0 | **`CVE-2026-119194`–`119197` [HIGH]:** Quadratic CPU exhaustion in BER/CER/DER/BIT STRING/REAL decoding. |
| **`dnspython==2.8.0`** | **2** | 0 | **2** | 0 | 0 | **`CVE-2026-114605`**, **`CVE-2026-128089` [HIGH]:** Excessive CPU/memory consumption during DNS wire parsing. |
| **`sqlitedict==2.1.0`** | **1** | 0 | **1** | 0 | 0 | **`GHSA-g4r7-86gm-pgqc` (`CVE-2024-35515`) [HIGH]:** Insecure pickle deserialization. Pulled in via `lm-eval`. |

### Dependency Remediation Recommendations
1. **Immediate (`certifi`):** Upgrade `certifi` beyond `2026.7.22` (or use system CA store via `SSL_CERT_FILE`) to remove the compromised emSign root CAs from the Python TLS trust store.
2. **High Priority (`pillow`, `filelock`, `nltk`, `pyasn1`, `dnspython`):** Regenerate `uv.lock` with patched transitive versions; on shared GPU systems, isolate `HF_HOME` and `TMPDIR` inside a `0700` user-private directory to mitigate `filelock` symlink/hardlink races.
3. **Attack-Surface Reduction (`lm-eval`):** Make `lm-eval` an optional extra (`heretic-llm[eval]`) rather than a mandatory dependency so users who do not run benchmarks do not pull in `nltk` and `sqlitedict`.
