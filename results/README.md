# Archived Benchmark Evaluation Results

This directory stores the machine-readable evaluation outputs for the eight agent–model configurations reported in Section 5 (Table 1) of the paper:

- `evaluation_summary.json`: Aggregated pass counts over the fixed 301-method denominator across all 8 configurations (70 Specs × 8 configurations = 560 runs; 301 × 8 = 2,408 functional-point evaluations).
- `instance_metrics.jsonl`: Per-instance, per-configuration method pass counts and execution status records.

## Accounting & Provenance Disclosure

All metrics follow the fixed-301-denominator rule: missing, unbuilt, or unexecuted functional points count as non-passing.

As transparently reported in Section 5 and Section 6 (Limitations) of the paper:
- The archived method-level records in `instance_metrics.jsonl` **exactly reproduce all six non-GPT configurations** (`GLM-5.2`, `MiniMax-M3`, `Kimi-2.7` × `OpenCode`, `Pi`).
- For the two `GPT-5.6-Sol` configurations, the surviving method-level archive reconstructs **113/301** passing points (**11/70** full Specs) for OpenCode and **97/301** (**7/70** full Specs) for Pi, whereas the frozen aggregate recorded at evaluation time (reported in Table 1) is **118/301 (13/70)** and **107/301 (10/70)** respectively (total 583/2,408 archived vs. 598/2,408 frozen aggregate). Rather than silently overwriting either figure, both the paper and this archive preserve the verified per-method records and document the discrepancy explicitly.
