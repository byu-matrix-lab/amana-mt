"""Patch the 9 MetricX-24 scores rescored at 1,536 tokens into results/scores_metricx.csv.

Input: results/diagnostics/v2_metricx_1536_rescore.csv (scripts/audit/rescore_metricx_1536.py, job 16107162,
whose 1,024 control reproduced all 9 stored values exactly). Refuses to run unless every target row still
holds its old value (so it cannot double-apply or patch a regenerated file), and changes nothing else.
Usage: python -I scripts/audit/apply_metricx_1536.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]


def main():
    path = ROOT / "results" / "scores_metricx.csv"
    fix = pd.read_csv(ROOT / "results" / "diagnostics" / "v2_metricx_1536_rescore.csv")
    s = pd.read_csv(path)
    before = s.copy()
    rows = fix.row.to_numpy()
    assert len(fix) == 9 and (s.metricx.iloc[rows].to_numpy() == fix.v2_stored.to_numpy()).all(), \
        "target rows no longer hold the old values; not patching"
    s.loc[rows, "metricx"] = fix.rescored_1536.to_numpy()
    changed = (s.metricx != before.metricx)
    assert changed.sum() == (fix.delta_1536 != 0).sum() and set(s.index[changed]) <= set(rows)
    assert s.drop(columns="metricx").equals(before.drop(columns="metricx"))
    tmp = path.with_suffix(".csv.tmp")
    s.to_csv(tmp, index=False)
    tmp.replace(path)
    print(f"patched {int(changed.sum())} of {len(s)} rows (one 1,536 score equals the old value)")


if __name__ == "__main__":
    main()
