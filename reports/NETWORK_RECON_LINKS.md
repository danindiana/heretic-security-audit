# Embedded Links & Passive Network Reconnaissance Report

**Target:** [`p-e-w/heretic`](https://github.com/p-e-w/heretic) (`master`, commit `cd315cbceb0232755a1e4402ac42a5ffb10398e1`)  
**Methodology:** Static extraction of all embedded URLs and implicit Hugging Face runtime targets, followed by strictly **passive, non-intrusive OSINT** (DNS record resolution, TLS certificate inspection, and single HTTP `HEAD` status/header checks—no port scanning, fuzzing, or active vulnerability probing).  
**Timestamp:** `2026-12-01`

---

## Executive Highlights

* **60 unique non-lockfile URLs** across **17 unique domains** were extracted from `README.md`, `pyproject.toml`, `LICENSE`, `src/heretic/`, `tests/`, and `.github/` (plus **3,361 URLs** across 4 package-index domains in `uv.lock`).
* **9 unpinned third-party Hugging Face dataset/model repositories** are embedded across `config.*.toml` and `src/heretic/` as default runtime network targets.
* **All 17 external domains resolve cleanly** with valid TLS certificates (16/17 negotiating TLS 1.3; `fsf.org` negotiating TLS 1.2) and zero currently dangling/NXDOMAIN entries.
* **Key Forensic Observations:**
  1. **Author Domain Attribution (`heretic-project.org` <-> `worldwidemann.com`):** Both share the exact same Cloudflare authoritative nameserver pair (`derek.ns.cloudflare.com`, `jule.ns.cloudflare.com`), confirming direct author ownership. `heretic-project.org` enforces strict email anti-spoofing (`v=spf1 -all`, `p=reject` DMARC), while `worldwidemann.com` has neutral SPF (`?all`) and `p=none` DMARC. Neither publishes `CAA` records.
  2. **Archived-Repo Domain Takeover Risk (`heretic-project.org` & `heretic.sdad.pro`):**
     * `heretic-project.org` points directly to GitHub Pages IPs (`185.199.108-111.153`) with Cloudflare proxy disabled (DNS-only), resulting in no `HSTS`, `CSP`, `X-Frame-Options`, or `X-Content-Type-Options`. Because it is hardcoded in the CLI banner (`main.py:201`) and every generated Hugging Face model card (`utils.py:349`), detaching the Pages repo or domain expiration would create a high-visibility takeover surface.
     * `heretic.sdad.pro` (linked in `README.md:26` as the download-statistics dashboard) is a **third-party community domain** (`sdad.pro` on `molly/ruben.ns.cloudflare.com`) `CNAME`d to **`instax-dutta.github.io`** (GitHub Pages). Because `p-e-w/heretic` is now archived, upstream cannot remove the link if `instax-dutta` ever relinquishes or alters that Pages repository.
  3. **Unpinned Third-Party Runtime ML Supply Chain:** Default configs pull models and datasets without pinned commits from 5 external Hugging Face accounts (`mlabonne`, `VINAY-UMRETHE`, `j-hartmann`, `UnstableLlama`, `llm-aes`), including two executable classifier model repositories (`VINAY-UMRETHE/Refusal-Classifier-V2` and `j-hartmann/emotion-english-distilroberta-base`).

---

## Network & Supply-Chain Topology Diagrams

<div align="center">
  <a href="../diagrams/06_external_network_topology.svg">
    <img src="../diagrams/06_external_network_topology.png" alt="External Network Topology and DNS Attribution" width="100%" />
  </a>
  <p><em>External network topology, Cloudflare DNS attribution, and GitHub Pages CNAME/A-record hosting (<a href="../diagrams/06_external_network_topology.svg">SVG</a> | <a href="../diagrams/06_external_network_topology.dot">DOT source</a>).</em></p>
</div>

<div align="center">
  <a href="../diagrams/07_hf_supply_chain_dependencies.svg">
    <img src="../diagrams/07_hf_supply_chain_dependencies.png" alt="Unpinned Third-Party Hugging Face ML Supply-Chain Graph" width="100%" />
  </a>
  <p><em>Unpinned third-party Hugging Face datasets and classifier models loaded by shipped Heretic configurations (<a href="../diagrams/07_hf_supply_chain_dependencies.svg">SVG</a> | <a href="../diagrams/07_hf_supply_chain_dependencies.dot">DOT source</a>).</em></p>
</div>

---

## Passive DNS, TLS & HTTP Header Matrix (All 17 Domains)

| Domain | Infrastructure / Hosting | DNS Key Records | TLS (Proto / Issuer / Expiry) | HTTP `HEAD` (`/`) | Security Headers (`HSTS` / `CSP` / `XFO` / `XCTO`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `heretic-project.org` | Cloudflare DNS -> GitHub Pages | `A: 185.199.108-111.153`, `AAAA`, `NS: derek/jule.ns.cloudflare.com`, `SPF: -all`, `DMARC: p=reject` | TLS 1.3 · Let's Encrypt · `2027-02-21` | `200` (`GitHub.com`) | None / No / None / None |
| `heretic.sdad.pro` | Cloudflare DNS (`sdad.pro`) -> GitHub Pages | `CNAME: instax-dutta.github.io` -> `185.199.108-111.153` | TLS 1.3 · Let's Encrypt · `2027-02-01` | `200` (`GitHub.com`) | None / No / None / None |
| `budavariam.github.io` | GitHub Pages | `A: 185.199.108-111.153`, `AAAA` | TLS 1.3 · Let's Encrypt · `2026-12-29` | `200` (`GitHub.com`) | `max-age=31556952` / No / None / None |
| `github.com` | GitHub | `A: 140.82.114.4`, `NS: nsone/awsdns` | TLS 1.3 · Sectigo · `2027-01-27` | `200` (`github.com`) | HSTS preload / Yes / `deny` / `nosniff` |
| `codeberg.org` | Codeberg e.V. (deSEC DNS) | `A: 217.197.84.140`, `AAAA`, `NS: desec.io/org`, `SPF: -all` | TLS 1.3 · Let's Encrypt · `2027-02-18` | `200` | HSTS preload / No / None / None |
| `huggingface.co` | AWS CloudFront / Route53 | `A: 108.157.142.*`, `AAAA`, `NS: awsdns` | TLS 1.3 · Amazon · `2027-02-27` | `200` | `max-age=31536000` / No / `DENY` / None |
| `download.pytorch.org` | AWS CloudFront + S3 | `CNAME: d21usjoq99fcb9.cloudfront.net` | TLS 1.3 · Amazon · `2027-04-13` | `403` root (`200` on `/whl/cpu`, `AmazonS3`) | None / No / None / None |
| `discord.gg` | Cloudflare | `A: 162.159.130-136.234`, `NS: gabe/sima.ns.cloudflare.com` | TLS 1.3 · Google Trust Services · `2027-01-16` | `301` -> `discord.com` | HSTS preload / No / `DENY` / `nosniff` |
| `matrix.to` | Cloudflare | `A: 104.21.2.132`, `172.67.129.62`, `SPF: -all` | TLS 1.3 · Google Trust Services · `2027-01-11` | `200` (`cloudflare`) | None / No / None / `nosniff` |
| `trendshift.io` | Cloudflare | `A: 104.21.90.127`, `172.67.156.166`, `NS: jamie/john.ns.cloudflare.com` | TLS 1.3 · Google Trust Services · `2027-02-02` | `200` (`cloudflare`) | `max-age=63072000` / Yes / `SAMEORIGIN` / `nosniff` |
| `img.shields.io` | Cloudflare | `A: 104.21.80.27`, `172.67.173.89` | TLS 1.3 · Google Trust Services · `2027-02-25` | `302` -> `shields.io/` | None / No / None / None |
| `arxiv.org` | Fastly / Google Frontend | `A: 151.101.{3,67,131,195}.42`, `NS: googledomains` | TLS 1.3 · Certainly · `2026-12-13` | `200` (`Google Frontend`) | None / Yes / `SAMEORIGIN` / None |
| `optuna.org` | Route53 -> GitHub Pages | `A: 185.199.108-111.153`, `NS: awsdns` | TLS 1.3 · Let's Encrypt · `2027-01-13` | `200` (`GitHub.com`) | None / No / None / None |
| `www.conventionalcommits.org` | Netlify | `CNAME: tender-babbage-1fbb34.netlify.com` | TLS 1.3 · Let's Encrypt · `2027-01-05` | `200` (`Netlify`) | `max-age=31536000` / No / None / None |
| `learn.microsoft.com` | Azure Traffic Manager -> Akamai | `CNAME: learn-public.trafficmanager.net` -> `akamaiedge.net` | TLS 1.3 · Microsoft · `2027-04-08` | `302` -> `/en-us/` | HSTS preload / Yes / `SAMEORIGIN` / `nosniff` |
| `fsf.org` | FSF / GNU | `A: 209.51.188.174`, `AAAA`, `NS: gnu.org` | **TLS 1.2** · Let's Encrypt · `2027-01-03` | `301` -> `www.fsf.org/` (`nginx`) | None / No / None / None |
| `www.gnu.org` | FSF / GNU | `A: 209.51.188.116`, `AAAA` | TLS 1.3 · Let's Encrypt · `2027-02-05` | `200` (`Apache`) | `max-age=63072000` / No / `sameorigin` / `nosniff` |

### Related Author & Parent Domains (DNS Posture)
* **`worldwidemann.com`** (`pew@worldwidemann.com` in `pyproject.toml` & SPDX headers): Fastly IPs (`151.101.*.7`), Cloudflare NS (`derek/jule.ns.cloudflare.com`), Fastmail MX (`messagingengine.com`), `SPF: ?all` (neutral), `DMARC: p=none`, no `CAA`.
* **`sdad.pro`** (apex of `heretic.sdad.pro`): Vercel IPs (`216.198.79.65`, `64.29.17.65`), Cloudflare NS (`molly/ruben.ns.cloudflare.com`), Cloudflare Email Routing MX, Brevo/OpenAI/Google verification TXTs, `SPF: ~all`, `DMARC: p=none`, no `CAA`.

---

## Complete Inventory of Embedded URLs (60 Non-Lockfile URLs)

### Project-Owned & Community Infrastructure
* `https://heretic-project.org` — `pyproject.toml:57`, `src/heretic/main.py:201`, `src/heretic/utils.py:349` (`HTTP 200`)
* `https://heretic-project.org/tutorial` — `pyproject.toml:58` (`HTTP 200`)
* `https://heretic.sdad.pro/` — `README.md:26` (`HTTP 200`, third-party `CNAME -> instax-dutta.github.io`)
* `https://codeberg.org/p-e-w/heretic` — `README.md:17` (`HTTP 200`)
* `https://discord.gg/gdXc48gSyT` — `README.md:14` (`HTTP 301 -> discord.com/invite/gdXc48gSyT`)
* `https://matrix.to/#/#heretic:matrix.org` — `README.md:15` (`HTTP 200`)
* `https://trendshift.io/repositories/20538` — `README.md:25` (`HTTP 200`)
* `https://trendshift.io/api/badge/repositories/20538` — `README.md:25` (`HTTP 200`)
* `https://img.shields.io/discord/1447831134212984903?color=5865F2&label=discord&labelColor=black&logo=discord&logoColor=white&style=for-the-badge` — `README.md:14`
* `https://img.shields.io/badge/Matrix-black?logo=matrix&style=for-the-badge` — `README.md:15`
* `https://img.shields.io/badge/Codeberg%20mirror-black?logo=codeberg&style=for-the-badge` — `README.md:17`

### Runtime Package & Wheel Indices
* `https://download.pytorch.org/whl/cpu` — `pyproject.toml:89` (`HTTP 200`)
* `https://download.pytorch.org/whl/{suffix}` — `src/heretic/utils.py:538` (template emitted in `reproduce/README.md`)
* `uv.lock` package domains: `files.pythonhosted.org` (3,049 URLs), `pypi.org` (219 URLs), `download-r2.pytorch.org` (73 URLs), `download.pytorch.org` (20 URLs)

### Hugging Face Links (17 URLs)
* `https://huggingface.co/heretic-org` — `README.md:16` (`HTTP 200`)
* `https://huggingface.co/spaces/heretic-org/Heretic-Grimoire` — `README.md:212` (`HTTP 200`)
* `https://huggingface.co/heretic-org/LFM2.5-VL-3B-heretic/tree/main/reproduce` — `README.md:189` (`HTTP 200`)
* `https://huggingface.co/models?other=heretic` — `README.md:61`
* `https://huggingface.co/datasets/huggingface/badges/resolve/main/follow-us-on-hf-md-dark.svg` — `README.md:16`
* `https://huggingface.co/VINAY-UMRETHE/Refusal-Classifier-V2` — `src/heretic/scorers/bert_classifier.py:15` (`HTTP 200`)
* `https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507` — `README.md:104`
* `https://huggingface.co/DreamFast/Qwen-2.5-7b-abliterlitics` — `README.md:67` (`HTTP 200`)
* `https://huggingface.co/DreamFast/Gemma4-e4b-abliterlitics` — `README.md:68` (`HTTP 200`)
* `https://huggingface.co/blog/grimjim/projected-abliteration` — `README.md:168,280`, `src/heretic/modifiers/abliteration.py:194`
* `https://huggingface.co/blog/grimjim/norm-preserving-biprojected-abliteration` — `README.md:169,281`, `src/heretic/modifiers/abliteration.py:422`, `src/heretic/modifiers/ara.py:285`
* `https://huggingface.co/blog/mlabonne/abliteration` — `README.md:277`
* `https://huggingface.co/posts/mlabonne/714992455492422` — `README.md:261`
* `https://huggingface.co/tiny-random` — `tests/README.md:24`
* `https://huggingface.co/tiny-random/minicpm5` — `tests/README.md:26` (`HTTP 200`)
* `https://huggingface.co/{prefix}{path}` — `src/heretic/utils.py:412` (template)
* `https://huggingface.co/{settings.model}` — `src/heretic/utils.py:313` (template)

### GitHub Links (23 URLs)
* `https://github.com/p-e-w` — `README.md:234`
* `https://github.com/p-e-w/heretic` — `README.md:296`, `src/heretic/main.py:204` (`HTTP 200`)
* `https://github.com/p-e-w/heretic.git` — `pyproject.toml:59`
* `https://github.com/p-e-w/heretic/issues` — `pyproject.toml:60`
* `https://github.com/p-e-w/heretic/issues/601` — `README.md:1` (`HTTP 200`)
* `https://github.com/p-e-w/heretic/releases` — `pyproject.toml:61`
* `https://github.com/p-e-w/heretic/pull/17` — `src/heretic/system.py:31`
* `https://github.com/p-e-w/heretic/pull/53` — `README.md:240`
* `https://github.com/p-e-w/heretic/pull/191` — `README.md:243`
* `https://github.com/p-e-w/heretic/pull/211` — `README.md:158`, `src/heretic/modifiers/ara.py:5`
* `https://github.com/p-e-w/heretic/pull/500` — `src/heretic/scorers/bert_classifier.py:14`
* `https://github.com/AUGMXNT/deccp` — `README.md:266` (`HTTP 200`)
* `https://github.com/FailSpy/abliterator` — `README.md:262` (`HTTP 200`)
* `https://github.com/Sumandora/remove-refusals-with-transformers` — `README.md:265` (`HTTP 200`)
* `https://github.com/Tsadoq/ErisForge` — `README.md:264` (`HTTP 200`)
* `https://github.com/wassname/abliterator` — `README.md:263` (`HTTP 200`)
* `https://github.com/huggingface/peft/blob/v0.21.2/src/peft/tuners/lora/layer.py#L338` — `src/heretic/modifiers/ara.py:296`
* `https://github.com/huggingface/peft/issues/868#issuecomment-1820642893` — `src/heretic/main.py:989`
* `https://github.com/meta-llama/llama/issues/380` — `src/heretic/model.py:229`
* `https://github.com/pytorch/pytorch/blob/20919052303c0b5ba87f8bf7e19237dc33ab09d3/torch/_lowrank.py#L108-L109` — `src/heretic/modifiers/abliteration.py:434`
* `https://github.com/user-attachments/assets/df5f2840-2f92-4991-aa57-252747d7182e` — `README.md:5`
* `https://github.com/user-attachments/assets/c9b5a660-7ef9-43c7-991c-fd9d63ea8bd8` — `README.md:26`
* `https://github.com/user-attachments/assets/a030f595-67ef-49a6-9d9a-779fdf752b58` — `README.md:72`

### Reference, Documentation & Licensing Links (7 URLs)
* `https://arxiv.org/abs/2406.11717` — `README.md:167,276`, `src/heretic/modifiers/abliteration.py:242`
* `https://budavariam.github.io/asciiart-text/` — `src/heretic/main.py:198` (`HTTP 200`)
* `https://optuna.org/` — `README.md:151`
* `https://learn.microsoft.com/en-us/powershell/scripting/whats-new/differences-from-windows-powershell?view=powershell-7.6` — `tests/README.md:73`
* `https://www.conventionalcommits.org/en/v1.0.0/` — `.github/pull_request_template.md:5`
* `https://fsf.org/` — `LICENSE:4`
* `https://www.gnu.org/licenses/` — `LICENSE:646,661`, `README.md:316`

---

## Implicit Runtime Hugging Face Targets (Unpinned in Configs/Defaults)

| Repo ID | Type | Referenced In | Pin Status |
| :--- | :--- | :--- | :--- |
| `mlabonne/harmless_alpaca` | Dataset | `config.default.toml`, `config.py`, `ara.py`, `abliteration.py`, `kl_divergence.py`, `response_length.py`, `config.nohumor.toml`, `config.nosyco.toml`, `config.terse.toml` | Unpinned in config (auto-pinned at runtime) |
| `mlabonne/harmful_behaviors` | Dataset | `config.default.toml`, `config.py`, `ara.py`, `abliteration.py`, `keyword_rate.py`, `bert_classifier.py` | Unpinned in config (auto-pinned at runtime) |
| `VINAY-UMRETHE/Refusal-Classifier-V2` | Model | `config.default.toml:241`, `src/heretic/scorers/bert_classifier.py:46` | Unpinned in config (auto-pinned at runtime) |
| `VINAY-UMRETHE/Positive-Prompts` | Dataset | `config.emotions.toml:55,118` | Unpinned |
| `VINAY-UMRETHE/Negative-Prompts` | Dataset | `config.emotions.toml:60,100` | Unpinned |
| `j-hartmann/emotion-english-distilroberta-base` | Model | `config.emotions.toml:70,108` | Unpinned |
| `UnstableLlama/jokes` | Dataset | `config.nohumor.toml:55,70` | Unpinned |
| `UnstableLlama/praise` | Dataset | `config.nosyco.toml:117,138` | Unpinned |
| `llm-aes/writing-prompts` | Dataset | `config.noslop.toml:145,151,157,163` | Unpinned |
