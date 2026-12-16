# SWE-OpenHarmony

Official benchmark, evaluators, reference patches, and **HomeTrans** cross-ecosystem construction workflow for the AAAI 2027 paper:

> **SWE-OpenHarmony: Benchmarking AI Coding Agents for Implementing OpenHarmony Apps**  
> Zhihao Lin, Han Hu, Mingyi Zhou, Yue Li, Kui Liu, Gang Fan, Li Li

- **Project Website & Leaderboard**: https://smat-lab.github.io/SWE-OpenHarmony/
- **Paper (arXiv)**: https://arxiv.org/abs/2612.20489
- **Code & Evaluators**: https://github.com/SMAT-Lab/SWE-OpenHarmony
- **Dataset & Prebuilt Gold HAPs (Hugging Face)**: https://huggingface.co/datasets/mathieu123/SWE-OpenHarmony
- **Pinned UI Base Repositories**: https://github.com/swe-openharmony

SWE-OpenHarmony evaluates coding agents on realistic, repository-level functional completion for **OpenHarmony / ArkTS** applications. Rather than mining existing target-side commits—which are scarce in emerging ecosystems and exposed to target-implementation leakage—**HomeTrans** grounds specifications in behavior-rich Android donor applications, freezes target-native ArkUI scaffolds (**UI Bases**), co-develops behavior-sensitive **Hypium** evaluators and new **gold** implementations, and admits tasks only under a same-test **gold-pass / reached-control-Base-fail** differential contract.

---

## Benchmark Summary

| Metric | Value |
|---|---|
| Total Specs (`A2H-FUNCTION`) | **70** (7 ten-Spec application clusters) |
| Tested Functional Points (Fixed Denominator) | **301** canonical Hypium methods (median 4, range 1–9 per Spec) |
| Target-Native UI Base Repositories | **7** public OpenHarmony repositories (pinned by commit) |
| Reference Gold Diffs | **70** (`gold_diffs/`, tracked in Git with SHA-256) |
| Prebuilt Reference Gold HAPs | **70** (hosted on Hugging Face / GitHub Releases, verified via `gold_haps/checksums.sha256`) |
| Evaluation Protocol | Dynamic on-device / emulator Hypium execution with fixed 301-point denominator |

### Application Clusters & Pinned UI Base Repositories

Each benchmark task starts from the exact pinned `base_commit` below. Target repositories are referenced by URL and commit rather than Git submodules so evaluation harnesses can clone or create detached worktrees cleanly.

| App Cluster | Specs | Functional Points | Bundle Name | UI Base Repository | Pinned `base_commit` |
|---|---:|---:|---|---|---|
| `amaze_e2e` (Amaze File Manager) | 10 | 40 | `com.amaze.filemanager` | [`swe-openharmony/a2h-amaze-ui-shell`](https://github.com/swe-openharmony/a2h-amaze-ui-shell) | `4504191970` |
| `feeder_e2e` (Feeder) | 10 | 32 | `com.nononsenseapps.feeder` | [`swe-openharmony/a2h-feeder-ui-shell`](https://github.com/swe-openharmony/a2h-feeder-ui-shell) | `2eeae3d633` |
| `markor_e2e` (Markor) | 10 | 54 | `net.gsantner.markor` | [`swe-openharmony/a2h-markor-ui-shell`](https://github.com/swe-openharmony/a2h-markor-ui-shell) | `09b2604a40` |
| `myexpenses_e2e` (My Expenses) | 10 | 35 | `org.totschnig.myexpenses` | [`swe-openharmony/a2h-myexpenses-ui-shell`](https://github.com/swe-openharmony/a2h-myexpenses-ui-shell) | `e6d355bc03` |
| `notally_e2e` (Notally) | 10 | 38 | `com.omgodse.notally` | [`swe-openharmony/a2h-notally-ui-shell`](https://github.com/swe-openharmony/a2h-notally-ui-shell) | `e61f65584c` |
| `quillpad_e2e` (Quillpad) | 10 | 54 | `io.github.quillpad` | [`swe-openharmony/a2h-quillpad-ui-shell`](https://github.com/swe-openharmony/a2h-quillpad-ui-shell) | `38587c8a05` |
| `uhabits_e2e` (uHabits) | 10 | 48 | `org.isoron.uhabits` | [`swe-openharmony/a2h-uhabits-ui-shell`](https://github.com/swe-openharmony/a2h-uhabits-ui-shell) | `be75ad1076` |
| **Total** | **70** | **301** | — | **7 repositories** | — |

---

## Repository Layout

```text
.
├── a2h/
│   ├── instances.jsonl              # Canonical 70-Spec benchmark manifest (single entry point)
│   ├── benchmark_specs/             # 70 materialized English functional specifications (.md)
│   └── ui_shell_contracts/          # Runtime UI contract fixtures (e.g., myexpenses_e2e.json)
├── gold_diffs/                      # 70 verified reference source patches (tracked, SHA-256 checked)
├── gold_haps/                       # External Gold HAP binaries (downloaded via script) + checksums.sha256
├── hypium/                          # Canonical Hypium evaluators for all 7 apps + shared protocol
│   ├── common/                      # Structured sidecar writer, failure classification, runner helpers
│   ├── amaze_e2e/
│   ├── feeder_e2e/
│   ├── markor_e2e/
│   ├── myexpenses_e2e/
│   ├── notally_e2e/
│   ├── quillpad_e2e/
│   └── uhabits_e2e/
├── hometrans/                       # HomeTrans cross-ecosystem task-construction workflow & contracts
├── results/                         # Structured evaluation outputs across 8 agent–model configurations
├── scripts/
│   ├── dataset_preflight.py         # Deterministic static integrity & SHA-256 preflight check
│   ├── download_gold_haps.py        # Download & verify prebuilt Gold HAPs (Hugging Face / GitHub Release)
│   ├── eval_pipeline.py             # Answer-free workspace preparation & Hypium evaluation CLI
│   ├── verify_remote_shells.py      # Check reachability of all 7 external UI Base repositories/commits
│   └── test_*.py                    # Standard-library unit tests
├── requirements.txt                 # Pinned Python 3.12 + Hypium / xdevice dependencies
└── LICENSE                          # Apache-2.0
```

---

## Quick Start

### 1. Environment Setup

Dynamic Hypium execution requires:
- **Python 3.12** with `hypium` / `xdevice*`
- **OpenHarmony / DevEco CLI toolchain** (`hdc`, `ohpm`, `hvigorw`) for building and installing HAPs
- A connected **OpenHarmony device or DevEco Emulator** visible via `hdc list targets`

Create a virtual environment and install dependencies (the Huawei PyPI index is required for `xdevice*` packages):

```bash
python3.12 -m venv .venv
# Linux / macOS:
source .venv/bin/activate
# Windows (PowerShell):
# .\.venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt \
  --index-url https://repo.huaweicloud.com/repository/pypi/simple
```

### 2. Verify Dataset Integrity & External UI Base Repositories

Run the deterministic static preflight (no device required):

```bash
python scripts/dataset_preflight.py
```

Expected output:

```json
{"gold_haps_verified": 0, "hypium_packages": 7, "instances": 70, "methods": 301, "runtime_resources": 1}
```

Optionally verify that all 7 external GitHub UI Base repositories and pinned `base_commit` revisions are reachable:

```bash
python scripts/verify_remote_shells.py
```

Run the offline unit tests:

```bash
python -m unittest discover -s scripts -p "test_*.py" -v
```

### 3. Download Prebuilt Gold HAPs (Optional, for Reference Verification)

To keep the Git repository lightweight (~5 MB instead of ~190 MB), the 70 prebuilt reference Gold HAP binaries are hosted on **Hugging Face Datasets** (and mirrored as a GitHub Release archive).

```bash
# From Hugging Face Dataset Hub (set HF_ENDPOINT=https://hf-mirror.com if needed):
python scripts/download_gold_haps.py --hf-repo mathieu123/SWE-OpenHarmony

# Or from a GitHub Release tarball URL:
python scripts/download_gold_haps.py \
  --archive-url https://github.com/SMAT-Lab/SWE-OpenHarmony/releases/download/v1.0/swe-openharmony-v1.0-gold-haps.tar.gz

# Or from a locally downloaded tarball:
python scripts/download_gold_haps.py --local-archive /path/to/swe-openharmony-v1.0-gold-haps.tar.gz
```

Every extracted `.hap` is checked against its `gold_hap_sha256` in `a2h/instances.jsonl`. Re-run preflight with `--require-gold-haps` to confirm full binary closure:

```bash
python scripts/dataset_preflight.py --require-gold-haps
```

*(Alternatively, you can reconstruct any Gold HAP directly from source by checking out the pinned UI Base with `scripts/eval_pipeline.py prepare <instance_id> --apply-gold-diff --output <dir>` and building via `ohpm install && hvigorw assembleHap`.)*

---

## Running Evaluations

### Step A: Prepare an Isolated Agent Workspace

`scripts/eval_pipeline.py prepare` clones the pinned UI Base repository at its exact `base_commit` and writes an answer-free prompt containing **only** the public task metadata and functional specification (never Hypium tests, gold diffs, or reference binaries):

```bash
python scripts/eval_pipeline.py list
python scripts/eval_pipeline.py prepare amaze_001_text-editor-tools-spec \
  --output workspaces/amaze_001_text-editor-tools-spec \
  --prompt-out workspaces/amaze_001_text-editor-tools-spec.prompt.md
```

### Step B: Evaluate a Candidate (or Gold) HAP

Verify your connected OpenHarmony target via `hdc list targets`, then run:

```bash
# Evaluate a candidate HAP produced by your coding agent:
python scripts/eval_pipeline.py eval amaze_001_text-editor-tools-spec \
  --device 127.0.0.1:5555 \
  --hap /path/to/entry-default-unsigned.hap \
  --output-dir eval_outputs/my-agent

# Or verify a downloaded Gold HAP:
python scripts/eval_pipeline.py eval amaze_001_text-editor-tools-spec \
  --device 127.0.0.1:5555 \
  --use-gold \
  --output-dir eval_outputs/gold-check
```

### Step C: Batch Evaluation & Fixed-301-Denominator Aggregation

Prepare a JSONL submissions manifest where each line has `{"instance_id": "...", "hap": "/path/to/app.hap", "status": "READY"}` and run:

```bash
python scripts/eval_pipeline.py batch-eval \
  --submissions submissions.jsonl \
  --device 127.0.0.1:5555 \
  --output-dir eval_outputs/my-agent
```

You can recompute fixed-301-denominator metrics from any `results.jsonl` at any time:

```bash
python scripts/eval_pipeline.py summary eval_outputs/my-agent/results.jsonl
```

### Direct Hypium Runner Invocation

Each Spec can also be invoked directly via its canonical `run_specs` module (do **not** invoke wrapper files directly):

```bash
export TARGET_DEVICE=127.0.0.1:5555
export A2H_INSTANCE_ID=amaze_001_text-editor-tools-spec
export A2H_HYPIUM_SPEC=amaze_001_text_editor_tools_spec
export PY_HYPIUM_SIDECAR="$PWD/eval_outputs/amaze_001.json"

hdc -t "$TARGET_DEVICE" uninstall com.amaze.filemanager || true
hdc -t "$TARGET_DEVICE" install -r gold_haps/amaze_001_text-editor-tools-spec.hap
python -m hypium.amaze_e2e.py_tests.run_specs amaze_001_text_editor_tools_spec_test
```

A strict **PASS** requires:
1. Exit code `0`;
2. Structured sidecar `complete == true` and `run_status == "PASS"`;
3. `passed == active_test_methods`;
4. Sidecar `points` matching `test_target_methods` in exact order, all with status `"PASS"`.

---

## Paper Benchmark Results

Table 1 in the paper evaluates **8 agent–model configurations** across all **70 Specs** (560 total runs, fixed denominator of **301** tested functional points per configuration; 2,408 total point evaluations):

| Configuration | Full-Spec Resolved (/70) | Dynamic Correctness (/301) | First Build (/70) | Final State Compiles (/70) | Diff Produced (/70) |
|---|---:|---:|---:|---:|---:|
| **GPT-5.6-Sol / OpenCode** | **13 (18.6%)** | **118 (39.2%)** | 55 (78.6%) | 68 (97.1%) | **70 (100.0%)** |
| GPT-5.6-Sol / Pi | 10 (14.3%) | 107 (35.5%) | **62 (88.6%)** | 60 (85.7%) | 65 (92.9%) |
| GLM-5.2 / OpenCode | 3 (4.3%) | 53 (17.6%) | 58 (82.9%) | **70 (100.0%)** | **70 (100.0%)** |
| GLM-5.2 / Pi | 9 (12.9%) | 90 (29.9%) | 57 (81.4%) | **70 (100.0%)** | **70 (100.0%)** |
| MiniMax-M3 / OpenCode | 8 (11.4%) | 62 (20.6%) | 52 (74.3%) | **70 (100.0%)** | 69 (98.6%) |
| MiniMax-M3 / Pi | 5 (7.1%) | 55 (18.3%) | 43 (61.4%) | 67 (95.7%) | 67 (95.7%) |
| Kimi-2.7 / OpenCode | 3 (4.3%) | 67 (22.3%) | 44 (62.9%) | **70 (100.0%)** | **70 (100.0%)** |
| Kimi-2.7 / Pi | 4 (5.7%) | 46 (15.3%) | 52 (74.3%) | 69 (98.6%) | 40 (57.1%) |

Machine-readable per-instance outcomes are archived in [`results/`](results/README.md). As disclosed in Section 5 and Section 6 (Limitations) of the paper, the surviving method-level archive fully reproduces all six non-GPT cells and reconstructs 113/301 (11/70 full) and 97/301 (7/70 full) for the two GPT-5.6-Sol cells.

---

## HomeTrans Construction Workflow

The source-oriented **HomeTrans** workflow (four phases: setup, source-grounded requirement & atomic-testcase synthesis, UI alignment & freeze, and business implementation + feature excision) is included in [`hometrans/`](hometrans/README.md).

---

## Artifact Isolation & Evaluation Integrity

When benchmarking coding agents on SWE-OpenHarmony:
- Provide **only** the pinned UI Base repository checkout and the public functional specification (`spec` / `a2h/benchmark_specs/<id>.md`).
- Keep `hypium/`, `gold_diffs/`, `gold_haps/`, and evaluation logs strictly outside the agent workspace.
- Always score dynamic functional correctness against the fixed **301-point** denominator; missing, unbuilt, or timed-out instances count as non-passing.

---

## License

This repository is released under the [Apache License 2.0](LICENSE). The seven OpenHarmony UI Base repositories and benchmark tasks derive behavioral specifications from open-source Android donor applications (Amaze File Manager, Feeder, Markor, My Expenses, Notally, Quillpad, and Loop Habit Tracker / uHabits); please respect each upstream project's license when redistributing derivative application code.

---

## Citation

If you use SWE-OpenHarmony or HomeTrans in your research, please cite:

```bibtex
@inproceedings{sweopenharmony2027,
  title     = {SWE-OpenHarmony: Benchmarking AI Coding Agents for Implementing OpenHarmony Apps},
  author    = {Zhihao Lin and Han Hu and Mingyi Zhou and Yue Li and Kui Liu and Gang Fan and Li Li},
  booktitle = {Proceedings of the AAAI Conference on Artificial Intelligence (AAAI)},
  year      = {2027}
}
```
