# Defensive Remediation Guide

This guide provides concrete, defensive code-level remediation patterns and verification tests for each finding (`F-01` through `F-10`) identified in the Heretic v`2.2.0.dev0` security audit.

---

## P0 — Critical Blockers

### F-01: Enforce Static Built-in Plugin Allowlist on Untrusted Manifests & Checkpoints

Replace the loose prefix check (`name.startswith("heretic.")`) with an explicit immutable allowlist of built-in plugin class paths and enforce it **before** `load_plugin()` touches `importlib` or the filesystem.

```python
BUILTIN_SCORER_PLUGINS: frozenset[str] = frozenset({
    "heretic.scorers.benchmark_score.BenchmarkScore",
    "heretic.scorers.bert_classifier.BERTClassifier",
    "heretic.scorers.keyword_rate.KeywordRate",
    "heretic.scorers.kl_divergence.KLDivergence",
    "heretic.scorers.response_length.ResponseLength",
})

BUILTIN_MODIFIER_PLUGINS: frozenset[str] = frozenset({
    "heretic.modifiers.abliteration.Abliteration",
    "heretic.modifiers.ara.ARA",
})

def assert_builtin_plugins_only(settings: Settings) -> None:
    for scorer in settings.scorers:
        if scorer.plugin not in BUILTIN_SCORER_PLUGINS:
            raise ValueError(
                f"Untrusted scorer plugin rejected in safe/reproduce mode: {scorer.plugin!r}"
            )
    for modifier in settings.modifiers:
        if modifier.plugin not in BUILTIN_MODIFIER_PLUGINS:
            raise ValueError(
                f"Untrusted modifier plugin rejected in safe/reproduce mode: {modifier.plugin!r}"
            )
```

Call `assert_builtin_plugins_only(settings)` immediately after `Settings.model_validate_init_only(...)` in both `--reproduce` mode (`main.py:272`) and checkpoint resume mode (`main.py:407`).

---

## P1 — High-Priority Trust Boundary Hardening

### F-02: Pin Model Commit Before Initial Load & Default-Deny `trust_remote_code`

1. Resolve `settings.model_commit` **before** calling `get_model_class()` or `from_pretrained()`, and forward `revision=settings.model_commit` everywhere:
   ```python
   def get_model_class(model: str, revision: str | None = None):
       configs = PretrainedConfig.get_config_dict(model, revision=revision)
       ...
   ```
2. Default `trust_remote_code=False` across `Model.__init__`, `obtain_export_strategy`, `get_merged_model`, `reset_model`, and `BERTClassifier.init`. Require an explicit CLI flag (e.g., `--trust-remote-code`) rather than `trust_remote_code=None` interactive prompts coupled with unconditional `self.trusted_models.add(settings.model)`.
3. Enforce `use_safetensors=True` in `from_pretrained(...)` and `pipeline(...)` unless explicitly overridden.

### F-03: Strict Path Containment for Hash Verification & `--collect-reproducibles`

```python
from pathlib import Path

def resolve_contained_file(base_dir: Path, relative_name: str) -> Path:
    candidate = Path(relative_name)
    if candidate.is_absolute() or ".." in candidate.parts or len(candidate.parts) != 1:
        raise ValueError(f"Unsafe filename in manifest: {relative_name!r}")

    base_resolved = base_dir.resolve()
    full_path = (base_resolved / candidate).resolve()
    if not full_path.is_relative_to(base_resolved):
        raise ValueError(f"Path traversal detected: {relative_name!r}")

    if full_path.is_symlink() or not full_path.is_file():
        raise ValueError(f"Target is not a regular file: {relative_name!r}")

    return full_path
```

In `collect_reproducibles()`:
* Validate `model.id.count("/") == 1` and verify `file_path.resolve().is_relative_to(Path(path).resolve())`.
* Pass `revision=commit_hash` to `hf_hub_download()`.
* Check `paths_info[0].size <= 1_048_576` (1 MiB) before downloading, and validate `json.loads(...)` before moving into the archive.

### F-04: Exclude Workflow Control Settings & Block Local Dataset Paths in `--reproduce`

1. In `src/heretic/config.py`, add `exclude=True` to:
   * `export_strategy`
   * `checkpoint_action`
   * `trial_index`
   * `n_additional_trials`
   * `model_action`
   * `upload_repo_private`
   * `upload_reproducibility_information`
   * `ignore_mismatches`
2. In `--reproduce` mode, validate that `settings.model`, `BERTClassifier.settings.model`, and every `SingleDatasetSpecification` resolve to Hugging Face Hub repositories (`is_hf_path(...)`) with pinned commits—rejecting any local filesystem path.

---

## P2 — Medium-Priority Hardening

### F-05: Explicit Opt-In for Local `./config.toml` Execution
Log clearly when `./config.toml` is implicitly loaded, and require an explicit CLI flag (e.g., `--allow-external-plugins`, `--enable-shell`) before executing file-path plugins or enabling IPython from an implicit CWD config file.

### F-06: HTTPS-Only Bounded Remote Manifest Fetching

```python
from urllib.parse import urlparse, urlunparse
from urllib.request import urlopen

MAX_MANIFEST_BYTES = 2 * 1024 * 1024  # 2 MiB

def fetch_reproduce_json(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme != "https":
        raise ValueError("Only https:// URLs are permitted for remote reproduction manifests.")

    rewritten_path = (
        parsed.path.replace("/blob/", "/raw/", 1)
        .replace("/src/branch/", "/raw/branch/", 1)
    )
    safe_url = urlunparse(parsed._replace(path=rewritten_path))

    with urlopen(safe_url, timeout=15) as resp:
        data = resp.read(MAX_MANIFEST_BYTES + 1)
    if len(data) > MAX_MANIFEST_BYTES:
        raise ValueError("Remote reproduce.json exceeds maximum allowed size (2 MiB).")
    return data.decode("utf-8")
```

### F-07: Scrub Sensitive Fields Before Uploading `reproduce/` Artifacts

1. **Sanitize Git URLs (`system.py`):**
   ```python
   from urllib.parse import urlsplit, urlunsplit

   def sanitize_git_url(url: str) -> str:
       parts = urlsplit(url)
       if parts.username or parts.password:
           host = parts.hostname or ""
           netloc = f"{host}:{parts.port}" if parts.port else host
           return urlunsplit((parts.scheme, netloc, parts.path, "", ""))
       return url
   ```
2. **Export active plugin settings only:** Construct a fresh `dict` from known `Settings` fields plus only the validated settings of the *active* built-in scorers and modifier rather than dumping unfiltered `settings.model_extra`.
3. **Fix `BERTClassifier.reproducible`:**
   ```python
   @property
   def reproducible(self) -> bool:
       return is_hf_path(self.settings.model) and self.settings.model_commit is not None
   ```

### F-08: Neutralize Rich Markup & Terminal Control Sequences

```python
import re
from rich.markup import escape

_ANSI_OSC_RE = re.compile(r"\x1b(?:\][^\x07\x1b]*(?:\x07|\x1b\\)|\[[0-?]*[ -/]*[@-~]|[@-Z\\-_])")

def sanitize_terminal_text(value: object) -> str:
    cleaned = _ANSI_OSC_RE.sub("", str(value))
    cleaned = "".join(ch for ch in cleaned if ch in ("\n", "\t") or ord(ch) >= 0x20)
    return escape(cleaned)
```

Apply `sanitize_terminal_text()` to every untrusted field printed in `check_environment()`, hash verification logs, trial summaries, `BERTClassifier` predicted labels, and `TextStreamer` output.

---

## P3 — Low-Priority Hardening

### F-09: Escape Markdown Metacharacters in Model Cards
Escape `|`, `\`, `[`, `]`, `<`, `>`, and replace newlines with spaces for all dynamic values interpolated into `get_readme_intro()` and `generate_reproduce_readme()`.

### F-10: Pin PyTorch Minimum Version, Subprocess Timeouts & CI Workflow Permissions
* In `pyproject.toml`: change `"torch"` to `"torch>=2.6"`.
* In `src/heretic/system.py`: pass `timeout=5` to all `subprocess.check_output(...)` calls.
* In `.github/workflows/ci.yml`:
  ```yaml
  permissions:
    contents: read
  ```
  and pin `actions/checkout` and `astral-sh/setup-uv` to full 40-character commit SHAs.

---

## Verification Checklist

- [ ] Unit test: `--reproduce` rejects file-path plugins (`foo.py:Bar`) and non-allowlisted dotted imports (`os.system`, `heretic.main.run`) before `importlib` is called.
- [ ] Unit test: `--reproduce` rejects local file paths in `model`, `BERTClassifier.model`, and `prompts.dataset`.
- [ ] Unit test: `reproduction_information["hashes"]` rejects absolute paths (`/etc/passwd`, `/dev/zero`), `..` traversal, and symlinks.
- [ ] Unit test: `Settings.model_validate_init_only` preserves local `model_action`, `export_strategy`, and `upload_repo_private` instead of inheriting them from untrusted JSON.
- [ ] Unit test: `sanitize_git_url()` strips embedded credentials from `direct_url.json` Git URLs.
- [ ] Unit test: `BERTClassifier.reproducible` returns `False` for local directory paths.
- [ ] Unit test: `fetch_reproduce_json()` rejects `http://` URLs and responses larger than 2 MiB.
- [ ] Unit test: `check_environment()` neutralizes Rich tags (`[red]`, `[link=...]`) and ANSI/OSC escape sequences.
