# Prebuilt Gold HAP Binaries

The 70 prebuilt reference Gold HAP files (~185 MB uncompressed, ~63 MB compressed as `swe-openharmony-v1.0-gold-haps.tar.gz`) are intentionally excluded from Git history to keep this repository lightweight.

## Downloading and Verifying

Use `scripts/download_gold_haps.py` from the repository root:

```bash
# Option 1: Hugging Face Dataset Hub (recommended)
python scripts/download_gold_haps.py --hf-repo mathieu123/SWE-OpenHarmony

# Option 2: GitHub Release archive URL
python scripts/download_gold_haps.py \
  --archive-url https://github.com/SMAT-Lab/SWE-OpenHarmony/releases/download/v1.0/swe-openharmony-v1.0-gold-haps.tar.gz

# Option 3: Extract only selected instances from the archive
python scripts/download_gold_haps.py --hf-repo mathieu123/SWE-OpenHarmony \
  --instances amaze_001_text-editor-tools-spec

# Option 4: Already-downloaded local tarball
python scripts/download_gold_haps.py --local-archive /path/to/swe-openharmony-v1.0-gold-haps.tar.gz
```

Every file is verified against both `gold_haps/checksums.sha256` and `gold_hap_sha256` in `a2h/instances.jsonl`.

To verify all 70 binaries after download:

```bash
python scripts/dataset_preflight.py --require-gold-haps
```

## Rebuilding from Source

If you prefer not to download prebuilt binaries, every Gold HAP can be rebuilt from the pinned UI Base repository plus its tracked `gold_diffs/<instance_id>.patch`:

```bash
python scripts/eval_pipeline.py prepare amaze_001_text-editor-tools-spec \
  --output workspaces/gold_amaze_001 \
  --apply-gold-diff
cd workspaces/gold_amaze_001
ohpm install
hvigorw assembleHap --mode module -p module=entry@default -p product=default --no-daemon
```
