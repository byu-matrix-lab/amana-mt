# AmanaMT

Research code and correction materials for a multilingual machine-translation
metric meta-evaluation.

The [published WMT 2026 paper](https://aclanthology.org/2026.wmt-main.42/),
**AmanaMT: Translation Direction Predicts Automatic Metric Reliability**,
reported results over 730,748 segments and 10 metrics. A full audit subsequently
identified errors in MQM assembly, MetricX-24 formatting, statistical formulas,
and metric inclusion. The corrected manuscript, **AmanaMT: Translation
Direction, Label Quality, and Automatic Metric Reliability**, is in
[`arxiv_submission/`](arxiv_submission/) and is not yet the version hosted by
ACL Anthology.

The corrected analysis spans **725,566 segments, 33 languages, three annotation
tiers, and 8 automatic metrics**. Its generated macros are the source of these
counts, and its version note enumerates every corrected and withdrawn claim.
[REPRODUCE.md](REPRODUCE.md) explains how to regenerate the analysis.

## Corrected findings

- The published headline claim that translation direction itself predicts
  metric reliability is withdrawn. The direction effect visible under WMT
  Direct Assessment does not replicate consistently under expert MQM labels on
  the same segments; label protocol and quality explain much of the apparent
  effect.
- Correcting MQM assembly changes the published Russian, Hebrew, Spanish,
  Ukrainian, and resource-tier interpretations. These were not reliable
  findings about the languages themselves.
- Neural metrics still outperform surface-overlap metrics in every annotation
  tier and direction. MetricX-24 has the highest mean correlation in every tier,
  although its training-data overlap with the test sets is an important caveat.
- Pooling WMT years can conceal year-level variation even when the aggregate
  correlation appears stable.

The direction, morphology, and metric-selection analyses still rely heavily on
crowd DA labels. The expert-MQM control covers fewer pairs, and the synthetic
Tier-2 labels remain exploratory and unvalidated against human judgment.

## Evaluation design

| Tier | Annotation source | Role |
| --- | --- | --- |
| 1a | Professional WMT MQM | Human-annotated core evaluation |
| 1b | WMT Direct Assessment | Broader human-annotated coverage |
| 2 | Llama-3.1-8B synthetic MQM | Exploratory extension only |

Tier 2 is explicitly labeled synthetic and unvalidated against human judgment.
GEMBA is excluded from that tier to avoid judging Llama-generated annotations
with a closely related LLM-based procedure. It is also excluded from DA tiers,
where its MQM-oriented backbone is not directly comparable.

The evaluated suite includes lexical metrics (BLEU, chrF), learned reference-
based metrics (COMET, xCOMET, MetricX-24), reference-free quality estimation,
and GEMBA-MQM where the design permits it. Analyses report Pearson and Spearman
correlations, Kendall variants, soft pairwise accuracy, bootstrap confidence
intervals, direction/morphology cells, and year-stratified robustness checks.

## Repository map

```text
src/mqmbench/
  data/       dataset loading, normalization, and MQM span conversion
  metrics/    lexical, neural, and LLM-based metric adapters
  analysis/   correlations, confidence intervals, and plots
  pipeline.py end-to-end orchestration and cache-aware execution
scripts/
  run_pipeline.py       primary CLI
  slurm/                cluster launchers
tests/
  test_converter.py     MQM aggregation regression tests
settings.toml           experiment configuration
```

Large datasets, model caches, and generated results are intentionally excluded
from Git. The paper's generated tables and claims are produced from pipeline
outputs rather than being hand-entered into analysis code.

## Setup

Python 3.9 or newer is supported. The project uses
[uv](https://docs.astral.sh/uv/), although a standard editable pip install also
works.

```bash
uv venv --python 3.11
uv pip install -e ".[metrics,dev]"
```

For the lightweight MQM conversion tests, only pandas and pytest are needed:

```bash
python -m pytest -q
```

## Running the benchmark

Start with the inexpensive lexical metrics:

```bash
.venv/bin/python scripts/run_pipeline.py \
  --settings settings.toml \
  --only-metrics bleu chrf
```

The GPU-backed workflow is split into cacheable SLURM stages:

```bash
sbatch scripts/slurm/run_nllb.sh
sbatch scripts/slurm/run_synthetic_mqm.sh
sbatch scripts/slurm/run_comet.sh
```

Review `settings.toml` before execution. Model identifiers, enabled metrics,
language pairs, cache paths, and output paths are configuration rather than
library constants. Hugging Face weights must be downloaded where network
access is available before starting offline cluster jobs.

## Reproducibility notes

- The three annotation tiers remain separate in outputs; do not pool synthetic
  and human judgments without preserving the tier label.
- Year-stratified analyses are necessary for multi-year WMT language pairs.
- Some neural metric checkpoints require accepting upstream model licenses.
- Full reproduction requires substantial model storage and GPU time. Unit
  tests exercise data conversion without downloading models.

## License

Code is released under the [MIT License](LICENSE). Upstream datasets and model
weights retain their own licenses and terms of use.
