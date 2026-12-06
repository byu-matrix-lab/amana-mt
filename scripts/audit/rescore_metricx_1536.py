"""Rescore the v2 MetricX-24 inputs longer than 1,024 tokens at the official MetricX-24 limit (1,536).

v2 truncated MetricX-24 inputs at 1,024 tokens (MetricX-23's setting; src/mqmbench/metrics/metricx.py).
The 2026-12-05 input audit found 9 such rows (WMT DA tier: tr, kk, ha; 1,033-1,091 tokens incl. EOS).
This scores those rows at 1,024 (must reproduce results/scores_metricx.csv exactly: same code, model,
tokenizer) and at 1,536 (official). It writes a diagnostics CSV only; it does not touch scores_metricx.csv.

Inputs: the audit's dumped pipeline inputs (one row per scores_metricx.csv row, same order) and flags.
Usage: python -I scripts/audit/rescore_metricx_1536.py <scratch_v2mx dir>
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from mqmbench.metrics import metricx

MODEL = "google/metricx-24-hybrid-large-v2p6-bfloat16"   # settings.toml [metrics.metricx]


def split_input(s: str):
    """'source: S candidate: H reference: R' -> (S, H, R); refuses ambiguous strings."""
    assert s.startswith("source: ") and s.count(" candidate: ") == 1 and s.count(" reference: ") == 1, s[:80]
    src, rest = s[len("source: "):].split(" candidate: ")
    hyp, ref = rest.split(" reference: ")
    return src, hyp, ref


def main(scratch: Path):
    inp = pd.read_parquet(scratch / "v2_mx_inputs.parquet")
    flags = pd.read_parquet(scratch / "v2_mx_flags.parquet")
    scores = pd.read_csv(ROOT / "results" / "scores_metricx.csv")
    assert len(inp) == len(flags) == len(scores)
    idx = flags.index[flags.n_tok > 1024]
    # Same row order; the pipeline dump appends a per-row "_<n>" to DA ids that scores_metricx.csv stores
    # at dataset level (tr-en_2017_news_310 vs tr-en_2017_news); MQM ids already end in _<n> in both.
    a, b = scores.segment_id.to_numpy(), flags.segment_id.to_numpy()
    base = flags.segment_id.str.replace(r"_\d+$", "", regex=True).to_numpy()
    assert ((a == b) | (a == base)).all(), "row order differs from the audit dump"
    assert (scores.lang.to_numpy() == flags.lang.to_numpy()).all()
    assert (scores.annotation_tier.to_numpy() == flags.annotation_tier.to_numpy()).all()
    s, h, r = zip(*(split_input(x) for x in inp.input.iloc[idx]), strict=True)
    s, h, r = list(s), list(h), list(r)
    at1024 = metricx.score(s, h, r, model_name=MODEL, batch_size=1, max_length=1024)
    at1536 = metricx.score(s, h, r, model_name=MODEL, batch_size=1, max_length=1536)
    out = pd.DataFrame({"row": idx, "segment_id": flags.segment_id.iloc[idx].to_numpy(),
                        "lang": flags.lang.iloc[idx].to_numpy(), "n_tok": flags.n_tok.iloc[idx].to_numpy(),
                        "v2_stored": scores.metricx.iloc[idx].to_numpy(), "rescored_1024": at1024,
                        "rescored_1536": at1536})
    out["delta_1536"] = out.rescored_1536 - out.v2_stored
    dest = ROOT / "results" / "diagnostics" / "v2_metricx_1536_rescore.csv"
    out.to_csv(dest, index=False)
    print(out.to_string())
    reproduced = (out.rescored_1024 - out.v2_stored).abs().max()
    print(f"max |rescored_1024 - v2_stored| = {reproduced}")
    assert reproduced < 1e-6, "1,024 rescore does not reproduce the stored v2 values; do not use the 1,536 values"


if __name__ == "__main__":
    main(Path(sys.argv[1]))
