#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
vcell_killtest.py — Virtual-Cell Integrity Audit (VCIA) harness. v2 (primary-source).

输入 = CellGemma 官方模型卡 (HF google/cellgemma-e4b, Apache-2.0) 的 32 个留出 split
真实数字：Pearson Δ，含各家自报的 ± 不确定度。
判据：超基线(点估计) + 超基线幅度 vs 合并不确定度(z) + 预注册 KILL + 证据封顶。

诚实假设：把卡片里的 "±" 当作标准误(SE)。若它其实是 95%CI 半宽或 SD，z 会变——
正因如此，证据档封顶 machine_checked（作者自报聚合 + 我方统计再处理），
要 numerically_reproduced 必须拉公开 checkpoint 逐细胞重跑。

零依赖(stdlib)。
  python vcell_killtest.py          # 审计
  python vcell_killtest.py selftest # 自检
"""
import json, math, sys, statistics as st

SRC = "google/cellgemma-e4b model card (Apache-2.0), 32 held-out splits, Pearson Δ ± SE"

# (dataset, split, model, model_se, base, base_se, axis)  axis: easy | hard
CG = [
 ("Tahoe","Unseen Pert./Cell",0.76,0.01,0.56,0.02,"hard"),
 ("Tahoe","Unseen Perturbation",0.56,0.02,0.26,0.02,"hard"),
 ("Tahoe","Unseen Mechanism",0.56,0.01,0.30,0.02,"hard"),
 ("Tahoe","Unseen Cell Line",0.73,0.01,0.59,0.02,"hard"),
 ("EmeraldBay","Unseen Pert./Cell",0.48,0.02,0.30,0.02,"hard"),
 ("EmeraldBay","Unseen Perturbation",0.25,0.01,0.05,0.01,"hard"),
 ("EmeraldBay","Unseen Mechanism",0.34,0.02,0.08,0.01,"hard"),
 ("EmeraldBay","Unseen Cell Line",0.43,0.02,0.25,0.02,"hard"),
 ("SciPlex","Unseen Pert./Cell",0.23,0.02,0.09,0.02,"hard"),
 ("SciPlex","Unseen Perturbation",0.28,0.02,0.10,0.01,"hard"),
 ("SciPlex","Unseen Mechanism",0.24,0.04,0.11,0.03,"hard"),
 ("L1000","Unseen Pert./Cell",0.38,0.01,0.28,0.01,"hard"),
 ("L1000","Unseen Perturbation",0.34,0.01,0.18,0.01,"hard"),
 ("L1000","Unseen Cell Line",0.15,0.01,0.13,0.01,"hard"),
 ("Parse","Unseen Pert./Cell",0.30,0.01,0.20,0.01,"hard"),
 ("Parse","Unseen Perturbation",0.16,0.01,0.06,0.01,"hard"),
 ("Parse","Unseen Donor",0.20,0.02,0.16,0.01,"hard"),
 ("Parse","Unseen Cell Type",0.29,0.02,0.21,0.02,"hard"),
 ("Dong","Unseen Pert./Cell",0.56,0.10,0.39,0.11,"hard"),
 ("Dong","Unseen Perturbation",0.47,0.06,0.36,0.06,"hard"),
 ("Dong","Unseen Donor",0.58,0.05,0.47,0.06,"hard"),
 ("Dong","Unseen Cell Type",0.53,0.06,0.50,0.06,"hard"),
 ("Nadig/Replogle HepG2","Unseen Perturbation",0.57,0.01,0.44,0.01,"hard"),
 ("Nadig/Replogle Jurkat","Unseen Perturbation",0.45,0.02,0.35,0.01,"hard"),
 ("Nadig/Replogle K562","Unseen Perturbation",0.45,0.02,0.34,0.01,"hard"),
 ("Nadig/Replogle RPE1","Unseen Perturbation",0.61,0.02,0.54,0.02,"hard"),
 ("VCC","Unseen Perturbation",0.16,0.02,0.11,0.01,"hard"),
 ("Norman","Both Genes Seen",0.74,0.02,0.53,0.05,"easy"),
 ("Norman","One Gene Seen",0.49,0.02,0.46,0.02,"hard"),
 ("Norman","Both Genes Unseen",0.55,0.03,0.48,0.05,"hard"),
 ("TISCH","Within-Study",0.53,0.01,0.22,0.01,"easy"),
 ("TISCH","Cross-Study",0.28,0.02,0.05,0.01,"hard"),
]

ENGINES = {
    "CellGemma-E4B": {"license":"Apache-2.0","source":SRC,"splits":CG,
                      "composite":0.426},
    # 对手只在卡里以 composite 出现，无逐 split → 不可逐轴审计（需报告 PDF/各家 repo）
    "TxPert":{"license":"unknown","source":"rival composite only (self-reported)","splits":[],"composite":0.250},
}

def excess(s): return s[2] - s[4]
def z_margin(s):
    """超基线幅度 / 合并SE。± 假定为 SE。"""
    se = math.sqrt(s[3]**2 + s[5]**2)
    return round(excess(s)/se, 2) if se > 0 else float('inf')

Z_ROBUST = 1.96  # 预注册：|z|>=1.96 记"统计稳健超基线"

def audit(name, eng):
    sp = eng["splits"]
    if not sp:
        return {"engine":name,"license":eng.get("license"),"kill":"NOT-AUDITABLE",
                "why":"仅 composite，无逐 split 可审（需报告 PDF/各家 repo）",
                "evidence_ceiling":"generated"}
    beats = [s for s in sp if excess(s) > 0]
    robust = [s for s in sp if z_margin(s) >= Z_ROBUST]
    fragile = [s for s in sp if 0 < excess(s) and z_margin(s) < Z_ROBUST]
    negative = [s for s in sp if excess(s) <= 0]
    hard_neg = [s for s in negative if s[6]=="hard"]
    if hard_neg:
        verdict = "NO-SIGNAL"
    elif len(beats) == len(sp):
        verdict = "SURVIVES" if not fragile else "SURVIVES_WITH_FRAGILE"
    else:
        verdict = "WEAK"
    return {
        "engine":name, "license":eng.get("license"), "source":eng.get("source"),
        "n_splits":len(sp),
        "point_estimate_beats": len(beats),
        "statistically_robust_beats": len(robust),
        "fragile_within_noise": len(fragile),
        "negative": len(negative),
        "fragile_splits": [f"{s[0]}/{s[1]} (Δ={round(excess(s),3)}, z={z_margin(s)})" for s in fragile],
        "kill":verdict,
        "evidence_ceiling":"machine_checked",
        "assumption":"卡片 ± 当作 SE；若为 95%CI/SD 则 z 变，结论需重跑原始数据确认",
        "note":"作者自报聚合指标 + 我方统计再处理；matched-random-null 逐细胞置换待 checkpoint 重跑",
    }

def run():
    out={}; 
    for name,eng in ENGINES.items():
        r=audit(name,eng); out[name]=r
        print(f"\n=== {name} ({r['license']}) ===")
        if r["kill"]=="NOT-AUDITABLE":
            print("  KILL: NOT-AUDITABLE —", r["why"]); continue
        print(f"  splits={r['n_splits']}  点估计超基线={r['point_estimate_beats']}  "
              f"统计稳健(z>=1.96)={r['statistically_robust_beats']}  噪声内={r['fragile_within_noise']}")
        print(f"  KILL: {r['kill']}   ceiling: {r['evidence_ceiling']}")
        print(f"  噪声内 split: {r['fragile_splits']}")
    json.dump(out, open("vcell_audit_results.json","w",encoding="utf-8"), ensure_ascii=False, indent=2)
    print("\n[written] vcell_audit_results.json")
    return out

def selftest():
    # 1) 合成：hard 轴为负 → NO-SIGNAL
    neg=[("X","unseen",0.20,0.01,0.25,0.01,"hard"),("X","seen",0.80,0.01,0.50,0.01,"easy")]
    r=audit("synthetic_neg", {"license":"s","source":"s","splits":neg})
    assert r["kill"]=="NO-SIGNAL", r["kill"]; print("PASS selftest1 hard 轴未超基线 → NO-SIGNAL")
    # 2) 只有 composite → NOT-AUDITABLE（不默认放行）
    assert audit("r", {"license":"u","splits":[]})["kill"]=="NOT-AUDITABLE"
    print("PASS selftest2 无逐 split → NOT-AUDITABLE")
    # 3) 真实 CellGemma：点估计全超，但有噪声内 split → SURVIVES_WITH_FRAGILE，封顶 machine_checked
    r=audit("CellGemma-E4B", ENGINES["CellGemma-E4B"])
    assert r["point_estimate_beats"]==r["n_splits"], "点估计应全超基线"
    assert r["fragile_within_noise"]>0, "应检出噪声内 split"
    assert r["kill"]=="SURVIVES_WITH_FRAGILE", r["kill"]
    assert r["evidence_ceiling"]=="machine_checked"
    print(f"PASS selftest3 CellGemma 点估计 {r['point_estimate_beats']}/{r['n_splits']} 超基线，"
          f"但 {r['fragile_within_noise']} 个在噪声内 → {r['kill']}")
    print("\nALL_PASS = True"); return 0

if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="selftest": sys.exit(selftest())
    run()
