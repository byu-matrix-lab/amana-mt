#!/bin/bash
#SBATCH --job-name=AM_regen_mx1536
#SBATCH --partition=m9
#SBATCH --time=3:15:00
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=64G
#SBATCH --output=logs/regen_mx1536_%j.out
# Regenerate v2 analysis + paper stats after patching the 9 MetricX-24 scores rescored at 1,536 tokens
# (Isaac 2026-12-05). Same steps as run_regen_v2_fixes.sh (measured 2:35, AM_regen 15224383), except:
# the paper is NOT touched. Macros render into a preview dir and are diffed against arxiv_submission/;
# figures are not copied. Isaac sees the changed numbers before anything is rendered into the paper.
set -euo pipefail
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONPATH=src
cd "$SLURM_SUBMIT_DIR"
PY=.venv/bin/python
SNAP=results/backup_pre_metricx1536_2026-12-05
PREVIEW=results/regen_metricx1536_preview
mkdir -p $SNAP $PREVIEW
echo "=== 0. tests + snapshot $(date)"
$PY -m pytest tests/ -q --deselect tests/test_metricx_batch_invariance.py
[ -f $SNAP/scores_metricx.csv ] || cp results/scores_metricx.csv $SNAP/scores_metricx.csv
tar czf $SNAP/analysis_outputs.tgz --exclude='results/scores_*.csv' --exclude='results/backup*' \
    --exclude='results/span_block*' --exclude='results/gemba_cache*' --exclude='results/external_refs' \
    --exclude='results/regen_*' results/*.csv results/paper_stats.json results/predictor
cp results/paper_stats.json $SNAP/paper_stats.json
echo "=== 1. patch the 9 scores $(date)"
$PY -I scripts/audit/apply_metricx_1536.py
echo "=== 2. pipeline --analysis-only $(date)"
$PY scripts/run_pipeline.py --settings settings.toml --analysis-only
echo "=== 3. direction-separated $(date)"
$PY scripts/analyze_direction_separated.py
echo "=== 4. surface similarity / mt-metrics-eval validation $(date)"
$PY scripts/analyze_surface_similarity.py
$PY scripts/validate_against_mt_metrics_eval.py
echo "=== 5. paper stats, pass 1 $(date)"
$PY scripts/generate_paper_stats.py > logs/regen_mx1536_stats_pass1_${SLURM_JOB_ID}.txt 2>&1
echo "=== 6. abjad + Ridge predictor, then paper stats pass 2 $(date)"
$PY scripts/analyze_abjad_mechanism.py
$PY scripts/build_metric_reliability_predictor.py
$PY scripts/generate_paper_stats.py
echo "=== 7. macros into the PREVIEW dir only, then diff against the paper $(date)"
PAPER_DIR=$PREVIEW $PY scripts/render_macros.py
diff arxiv_submission/macros_generated.tex $PREVIEW/macros_generated.tex > $PREVIEW/macros.diff || true
echo "changed macro lines: $(grep -c '^>' $PREVIEW/macros.diff || true)"
$PY -I - <<'EOF'
import json
a = json.load(open("results/backup_pre_metricx1536_2026-12-05/paper_stats.json"))
b = json.load(open("results/paper_stats.json"))
ch = {k: (a.get(k), b.get(k)) for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)}
json.dump(ch, open("results/regen_metricx1536_preview/paper_stats_changes.json", "w"), indent=1, default=str)
print(len(ch), "paper_stats keys changed")
EOF
echo "=== done $(date)"
