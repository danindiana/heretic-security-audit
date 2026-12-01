# Forensic Inventory & Cryptographic Chain of Custody

This document records the exact forensic snapshot of [`p-e-w/heretic`](https://github.com/p-e-w/heretic) analyzed during this audit, enabling independent verification of every file, line reference, and locked dependency version.

## Repository Snapshot Metadata

| Field | Value |
| :--- | :--- |
| **Upstream URL** | `https://github.com/p-e-w/heretic` |
| **Upstream Status** | Archived (see upstream issue `#601`) |
| **Audited Commit SHA** | `cd315cbceb0232755a1e4402ac42a5ffb10398e1` |
| **Commit Date** | `2026-11-28 16:02:25 +0530` |
| **Commit Message** | `Update README.md (#602)` |
| **Audit Date** | `2026-12-01` |
| **Total Non-Git Files** | `96` |
| **Source Python Files (`src/heretic/`)** | `21` files (`7,385` lines) |
| **Test Python Files (`tests/`)** | `7` files (`891` lines) |

---

## Source File Cryptographic Manifest (SHA-256)

Every file in `src/heretic/` plus key build, configuration, and CI files was hashed prior to analysis:

| File Path | Lines | Bytes | SHA-256 Digest |
| :--- | ---: | ---: | :--- |
| `src/heretic/__init__.py` | 0 | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `src/heretic/config.py` | 646 | 22,017 | `ed950aee25fcf9a68d5d679a30d4fda9e8e130701543b7d693e23050d7697e5e` |
| `src/heretic/evaluator.py` | 239 | 8,355 | `6d1e9035466d3b9277b9c6cc79f8323098b837b383bf7691d69273d1911b1bd8` |
| `src/heretic/main.py` | 1,568 | 69,256 | `18a4403139fbb9dcfa8a0346de9c4378909a34ce6eccec9d49104e3436f9fd6f` |
| `src/heretic/model.py` | 1,013 | 40,477 | `d5349c9ef51a473a7d3f38d7d24b0c588265b324f6d24c79001f457ad8939f86` |
| `src/heretic/modifier.py` | 185 | 5,617 | `ff34112d13d974ea2bc7c80923f5311ad8a4ff7c04ae0e03429b31c043515ecb` |
| `src/heretic/modifiers/__init__.py` | 0 | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `src/heretic/modifiers/abliteration.py` | 466 | 19,765 | `9ed86121098ac1c1ce8d5b96d05bfcdf265154ab76a9ff4bed54b4002ceb8fcd` |
| `src/heretic/modifiers/ara.py` | 396 | 16,012 | `e641fa89b4ff82c8266fda38f9ec6da75e9c589e94a5a694da893d4f4bbb33aa` |
| `src/heretic/plugin.py` | 405 | 14,554 | `4ac0e9944f36076910b21e87ae6fa641e6266af3efd312427f99332c799a0c6d` |
| `src/heretic/progress.py` | 40 | 1,314 | `e08422474fcf20880c216ffac2086676255b7522537517a9c5c5a6cc9cbf1a48` |
| `src/heretic/reproduce.py` | 385 | 11,953 | `f234eae55b678771783b8b62a003eb23e0585639a2972a9a538ed79c06246494` |
| `src/heretic/scorer.py` | 65 | 1,771 | `79b1f930e8ea012c25f745a6b9f58708de6248353510162fdf082c1d43b89cdc` |
| `src/heretic/scorers/__init__.py` | 0 | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `src/heretic/scorers/benchmark_score.py` | 77 | 2,254 | `b9e2674542b5718fdffe1c0c0fddb53a60b05057906b947e6114c1aa22a6fdff` |
| `src/heretic/scorers/bert_classifier.py` | 276 | 10,311 | `b24066d2b29bfb4028b38b8e042b7065f69f3fe757a885c8313d8e86d7a61c75` |
| `src/heretic/scorers/keyword_rate.py` | 158 | 4,696 | `77b49acc30cae82d16740942557731344c7895f1345c6063dd13fc60db95a8d0` |
| `src/heretic/scorers/kl_divergence.py` | 77 | 2,395 | `b224eaedbb6bde36082f6f7351c6cd1313f8d3b1b4703ec59612d73c02c2f982` |
| `src/heretic/scorers/response_length.py` | 101 | 3,449 | `bc46e5f2cfd944067b84945b8a81ea536d066a342619966f700348370edb10a0` |
| `src/heretic/system.py` | 478 | 15,825 | `1475a08a582060f2d18d13071412481500e0e2924f21d60692735f9861c39118` |
| `src/heretic/utils.py` | 810 | 27,579 | `b4916c032e206a251f4294219f792394746ce82036b77374428834c5f65d3104` |
| `pyproject.toml` | 93 | 2,602 | `5ed6c5a84d91b48454d02d0105b8da5135181f51475ae770875179e6dca07445` |
| `.github/workflows/ci.yml` | 60 | 1,516 | `6a29ae8e55681a4bccedd988be9304ebf0fdc7c7a1295e0445271700892171e9` |
| `config.default.toml` | 398 | 13,832 | `e882ad218d627389accfecc6dae405e60a65f14d3460229ab06018436848ac90` |
| `README.md` | 326 | 15,430 | `257dd9b8baf3d29a57fc031b92f264667d814e2539eea821e1f5394abd94b2eb` |

---

## Security-Relevant Locked Dependency Snapshot (`uv.lock`)

| Package | Locked Version | Security Relevance |
| :--- | :--- | :--- |
| `torch` | `2.14.1` (`+cpu`) | Model tensor runtime; **unversioned** in `pyproject.toml` (PyTorch `< 2.6` defaults to unsafe `weights_only=False` pickle loading) |
| `transformers` | `5.18.0` (`[kernels]`) | Model & tokenizer loading (`trust_remote_code`, Jinja2 chat templates, dynamic Hub `kernels` execution) |
| `datasets` | `5.0.1` | Prompt dataset loading (`datasets>=4.0` removed legacy Python dataset loading scripts, reducing script RCE surface) |
| `huggingface-hub` | `1.33.0` | Hub API, file downloads, model card & artifact uploads, token retrieval |
| `lm-eval` | `0.4.13` | Benchmark execution via `BenchmarkScore` scorer and interactive benchmark menu |
| `optuna` | `5.0.0` | Study checkpoint serialization (`JournalFileBackend` / `.jsonl`) |
| `peft` | `0.21.2` | LoRA adapter wrapping, merging, and export |
| `accelerate` | `1.15.0` | Multi-device mapping and memory dispatch |
| `bitsandbytes` | `0.50.2` | 4-bit NF4 quantization & dequantization |
| `pydantic` | `2.13.5` | Settings validation (`extra="allow"`, `model_validate_init_only`) |
| `ipython` | `8.39.0` | Opt-in interactive debug shell (`enable_shell`, excluded from serialized settings) |
| `jinja2` | `3.1.6` | Chat template rendering (invoked via `transformers` sandboxed environment) |
| `requests` / `urllib3` / `aiohttp` | `2.34.2` / `2.8.0` / `3.14.4` | Transitive HTTP stacks |
| `filelock` | `4.0.8` | Cache / checkpoint locking |

---

## Module Attack-Surface Classification

| Module | Untrusted Input Accepted | Sensitive Sinks | Associated Findings |
| :--- | :--- | :--- | :--- |
| `plugin.py` | Plugin spec strings from config, checkpoints, `reproduce.json` | `spec.loader.exec_module()`, `importlib.import_module()` | `F-01`, `F-05` |
| `main.py` | CLI args, `reproduce.json`, checkpoints, HF API metadata | File write/hash, Hub upload, Rich console, `from_pretrained` | `F-01`, `F-02`, `F-03`, `F-04`, `F-08` |
| `model.py` | Model IDs/commits, remote model configs & chat templates | `from_pretrained(trust_remote_code=...)`, `TextStreamer` stdout | `F-02`, `F-08` |
| `reproduce.py` | Remote URLs, HF API `list_models`, `reproduce.json` fields | `urlopen()`, `shutil.copyfile()`, Rich `Table` output | `F-03`, `F-06`, `F-08` |
| `config.py` | `./config.toml`, env vars, CLI args, manifest JSON dicts | `Settings` hydration (`extra="allow"`, non-excluded control fields) | `F-04`, `F-05`, `F-07` |
| `utils.py` | Dataset specs, model/trial metadata | Local `open()`, `load_dataset()`, `reproduce/` & `README.md` generation | `F-04`, `F-07`, `F-09` |
| `system.py` | `direct_url.json`, OS/driver binaries | `subprocess.check_output()` (`shell=False`), Git URL export | `F-07`, `F-10` |
| `scorers/bert_classifier.py` | Classifier model ID/path, `id2label` metadata | `transformers.pipeline()`, Rich console, reproducibility flag | `F-02`, `F-07`, `F-08` |
| `scorers/benchmark_score.py` | Benchmark `task` string | `lm_eval.simple_evaluate()` | `F-04` |
