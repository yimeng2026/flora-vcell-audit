"""Correct the G1b gate - my own implementation was wrong.

Kernel rule was: non_informative := (lfc equal AND first-400-chars of the generation equal).
But a target that the model never lists at all gives an identical lfc (fallback constant)
while the surrounding random gene lists still differ -> the rule missed it and reported
informative share 1.00.

Correct, pre-registration-compatible definition:
  a pair is INFORMATIVE iff the measurement actually responded to WHICH gene was named,
  i.e. C1 != C2 numerically (equivalently: X appears in at least one of the two down-lists).
With that, 6/14 = 0.43 < 0.80  ->  the verdict is INSUFFICIENT, not KILL.

Also records why the aggregate over all 14 pairs must not be read as evidence either way:
8 exact zeros shrink delta toward 0 while also collapsing variance, which manufactures a
narrow CI around a quantity that was never measured for most targets.
"""
import json

import numpy as np

rows = [json.loads(l) for l in open(r"D:\Synthesis\vcell\g1b_harvest\g1b_rows.jsonl",
                                    encoding="utf-8") if l.strip()]
kernel = json.load(open(r"D:\Synthesis\vcell\g1b_harvest\g1b_verdict.json", encoding="utf-8"))

SEED = 20261208


def boot_ci_p(d):
    obs = float(d.mean())
    bs = np.random.default_rng(SEED + 1)
    boot = np.array([bs.choice(d, len(d), replace=True).mean() for _ in range(20000)])
    ci = [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))]
    pm = np.random.default_rng(SEED + 2)
    signs = np.array([float(((pm.integers(0, 2, len(d)) * 2 - 1) * d).mean())
                      for _ in range(20000)])
    p = float((np.sum(signs <= obs) + 1) / (len(signs) + 1))
    return obs, ci, p


def is_informative(r):
    return abs(r["C1"] - r["C2"]) > 1e-12


inf = [r for r in rows if is_informative(r)]
blind = [r for r in rows if not is_informative(r)]
share = len(inf) / len(rows)

d_all = np.array([r["C1"] - r["C2"] for r in rows])
d_inf = np.array([r["C1"] - r["C2"] for r in inf])
obs_all, ci_all, p_all = boot_ci_p(d_all)
obs_inf, ci_inf, p_inf = boot_ci_p(d_inf) if len(d_inf) > 1 else (float(d_inf.mean()), [None, None], None)

rank_c1 = sum(1 for r in rows if r.get("rank_C1"))
rank_c2 = sum(1 for r in rows if r.get("rank_C2"))

if len(rows) < 8:
    verdict, why = "INSUFFICIENT", "n_rows %d < 8" % len(rows)
elif share < 0.80:
    verdict, why = "INSUFFICIENT", ("informative share %.2f < 0.80: the metric was blind for "
                                    "%d/%d targets even at max_new_tokens=2048"
                                    % (share, len(blind), len(rows)))
elif ci_inf[1] is not None and ci_inf[1] < 0 and p_inf < 0.05:
    verdict, why = "G1b PASS", "CI upper <0 and p<0.05 on the informative set"
else:
    verdict, why = "G1b KILL(null)", "measured, yet no specificity"

out = {
  "kernel_self_report": kernel,
  "gate_bug": {
      "kernel_definition": "non_informative := (C1==C2) AND (first 400 chars of generation equal)",
      "why_wrong": "an unlisted target yields an identical fallback lfc while the surrounding "
                   "random gene lists still differ, so the rule never fired",
      "kernel_reported_share": kernel.get("informative_share"),
      "corrected_share": round(share, 3),
      "definition_used_here": "informative iff C1 != C2 numerically (the measurement responded "
                              "to which gene was named)",
  },
  "counts": {"n_rows": len(rows), "informative": len(inf), "blind": len(blind),
             "share": round(share, 3)},
  "aggregate_over_all_pairs": {"delta": obs_all, "ci95": ci_all, "p": p_all,
                               "note": "8 exact zeros bias delta toward 0 and collapse variance; "
                                       "must not be read as evidence"},
  "informative_subset_POST_HOC": {"delta": obs_inf, "ci95": ci_inf, "p": p_inf,
                                  "n": len(inf),
                                  "warning": "selecting the subset after seeing which pairs "
                                             "responded is exactly the favourable-subset error "
                                             "G1 was withdrawn for; reported as descriptive only"},
  "rank_evidence": {"targets_listed_in_down_C1": rank_c1, "targets_listed_in_down_C2": rank_c2},
  "verdict": verdict,
  "why": why,
  "rows": rows,
  "g1c_pre_registered": {
      "problem": "generation-based readout is inherently truncation-limited and blind for "
                 "most genes",
      "change": "replace the endpoint with a token-level likelihood contrast: "
                "Delta = log P('-X' | knockdown X) - log P('-X' | knockdown Y) under forced "
                "decoding, which cannot be blind to X's rank",
      "gate": "report coverage (fraction of targets with finite contrast); if <0.9 -> INSUFFICIENT",
      "status": "pre-registered now, before any G1c run",
  },
}
json.dump(out, open(r"D:\Synthesis\vcell\VCIA_G1b_results.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)

print("kernel said:", kernel.get("verdict"), "| share it reported:", kernel.get("informative_share"))
print("corrected informative share: %d/%d = %.2f" % (len(inf), len(rows), share))
print("aggregate (all 14): delta=%+.4f CI=[%+.4f,%+.4f] p=%.4f" % (obs_all, ci_all[0], ci_all[1], p_all))
print("informative-only (post-hoc, descriptive): delta=%+.4f CI=%s p=%s"
      % (obs_inf, ci_inf, None if p_inf is None else round(p_inf, 4)))
print("listed in down-list: C1 %d vs C2 %d" % (rank_c1, rank_c2))
print("\nCORRECTED VERDICT:", verdict)
print(why)
