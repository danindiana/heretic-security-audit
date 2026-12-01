# Graphviz Security & Forensic Diagrams

This directory contains Graphviz `.dot` source diagrams along with pre-rendered **PNG** (180 DPI) and **SVG** assets visualizing the attack surface, execution paths, trust boundaries, privacy leakage vectors, and remediation roadmap of `p-e-w/heretic` (`v2.2.0.dev0`, commit `cd315cb`).

## Diagram Index

| # | Diagram | DOT Source | PNG (Raster) | SVG (Vector) |
| :-: | :--- | :---: | :---: | :---: |
| **01** | **System Architecture & Attack Surface** | [`01_architecture_attack_surface.dot`](01_architecture_attack_surface.dot) | [`01_architecture_attack_surface.png`](01_architecture_attack_surface.png) | [`01_architecture_attack_surface.svg`](01_architecture_attack_surface.svg) |
| **02** | **Manifest & Checkpoint RCE / File Read Flow (`F-01`, `F-04`, `F-06`)** | [`02_reproduce_plugin_rce_flow.dot`](02_reproduce_plugin_rce_flow.dot) | [`02_reproduce_plugin_rce_flow.png`](02_reproduce_plugin_rce_flow.png) | [`02_reproduce_plugin_rce_flow.svg`](02_reproduce_plugin_rce_flow.svg) |
| **03** | **`trust_remote_code=True` TOCTOU Lifecycle (`F-02`)** | [`03_trust_remote_code_toctou.dot`](03_trust_remote_code_toctou.dot) | [`03_trust_remote_code_toctou.png`](03_trust_remote_code_toctou.png) | [`03_trust_remote_code_toctou.svg`](03_trust_remote_code_toctou.svg) |
| **04** | **Privacy Leakage, Path Traversal & Output Injection (`F-03`, `F-07`, `F-08`, `F-09`)** | [`04_privacy_data_exfiltration_map.dot`](04_privacy_data_exfiltration_map.dot) | [`04_privacy_data_exfiltration_map.png`](04_privacy_data_exfiltration_map.png) | [`04_privacy_data_exfiltration_map.svg`](04_privacy_data_exfiltration_map.svg) |
| **05** | **Prioritized Remediation Roadmap (`P0`–`P3`)** | [`05_remediation_roadmap.dot`](05_remediation_roadmap.dot) | [`05_remediation_roadmap.png`](05_remediation_roadmap.png) | [`05_remediation_roadmap.svg`](05_remediation_roadmap.svg) |
| **06** | **External Network, DNS Attribution & Embedded Link Topology** | [`06_external_network_topology.dot`](06_external_network_topology.dot) | [`06_external_network_topology.png`](06_external_network_topology.png) | [`06_external_network_topology.svg`](06_external_network_topology.svg) |
| **07** | **Unpinned Third-Party Hugging Face ML Supply-Chain Graph** | [`07_hf_supply_chain_dependencies.dot`](07_hf_supply_chain_dependencies.dot) | [`07_hf_supply_chain_dependencies.png`](07_hf_supply_chain_dependencies.png) | [`07_hf_supply_chain_dependencies.svg`](07_hf_supply_chain_dependencies.svg) |
| **08** | **Deep Forensic Integrity & Suspicious-Behavior Verification Matrix** | [`08_forensic_verification_matrix.dot`](08_forensic_verification_matrix.dot) | [`08_forensic_verification_matrix.png`](08_forensic_verification_matrix.png) | [`08_forensic_verification_matrix.svg`](08_forensic_verification_matrix.svg) |
| **09** | **`uv.lock` SBOM Transitive Dependency OSV CVE Surface** | [`09_dependency_cve_sbom.dot`](09_dependency_cve_sbom.dot) | [`09_dependency_cve_sbom.png`](09_dependency_cve_sbom.png) | [`09_dependency_cve_sbom.svg`](09_dependency_cve_sbom.svg) |
| **10** | **Modified-Model Compromise & Covert Vulnerability Vectors** | [`10_model_compromise_covert_vectors.dot`](10_model_compromise_covert_vectors.dot) | [`10_model_compromise_covert_vectors.png`](10_model_compromise_covert_vectors.png) | [`10_model_compromise_covert_vectors.svg`](10_model_compromise_covert_vectors.svg) |
| **11** | **Model Attribution & Artifact Integrity: Current Gaps vs. Hardened Provenance** | [`11_model_provenance_integrity_gaps.dot`](11_model_provenance_integrity_gaps.dot) | [`11_model_provenance_integrity_gaps.png`](11_model_provenance_integrity_gaps.png) | [`11_model_provenance_integrity_gaps.svg`](11_model_provenance_integrity_gaps.svg) |

## Regenerating Diagrams

Requires [Graphviz](https://graphviz.org/) (`dot`):

```bash
cd diagrams
for f in *.dot; do
    base="${f%.dot}"
    dot -Tpng -Gdpi=180 "$f" -o "${base}.png"
    dot -Tsvg "$f" -o "${base}.svg"
done
```
