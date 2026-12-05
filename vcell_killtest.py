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

# ---- 对手横向数据：来自 Google 技术报告，经 ≥3 个一致二手源转述（OrcaRouter/drozdogan/epyhia）；
#      主 PDF(92页)未直接解析 → 证据封顶 machine_checked，per-model 缺失项标 NOT-AUDITABLE。
FIELD_FINDING = {
    "all_7_DL_below_meanshift_on_avg": True,   # 报告原话：7 个 DL/基础模型幅度指标平均都低于 mean-shift
    "six_of_seven_below_zero_control": True,    # 其中 6 个低于"预测零变化"对照
    "only_cellgemma_and_c2s_cover_32": True,    # 其余仅覆盖 11–30 设置 → 跨模型榜非匹配比较
    "primary_pdf_correction": "C2S-Scale 27B 属'低于 mean-shift 的 7 个'之一（条形图名字↔值映射不可靠，正文为准）",
    "only_cellgemma_and_rhaister_surpass_meanshift": True,  # 正文 p8：仅 CellGemma(全32)+Rhaister(13 seen) 超 mean-shift
    "cellgemma_wins_30_of_32_vs_MLPResidual": True,         # 正文 p57：vs MLP-Residual 赢 30/32（非 32/32）
}
# 一手 PDF(pypdf 抽取)聚合数字：Pearson Δ benchmark score / Normalized Recovery
PRIMARY = {
    "CellGemma":        {"benchmark_pearson":0.426, "norm_recovery":0.489},
    "MLP-Residual":     {"benchmark_pearson":0.352, "norm_recovery":0.404},
    "TxPert":           {"benchmark_pearson":0.250},
    "MLP":              {"benchmark_pearson":0.164},
    "Mean-Shift":       {"benchmark_pearson":0.285},
    "Rhaister_seen13":  {"norm_recovery":0.429, "mean_shift_same_subset":0.375, "cellgemma_same_subset":0.505, "benchmark_all32":0.148},
}

RIVALS = {
    "TxPert":          {"class":"DL", "coverage":30, "recovery":0.308, "mean_shift":0.327, "score":0.250},
    "scGPT":           {"class":"DL", "coverage":"11-30", "recovery":None},
    "GEARS":           {"class":"DL", "coverage":"11-30", "recovery":None},
    "STATE-SE-600M":   {"class":"FM", "coverage":"11-30", "recovery":None},
    "Tx1-3B":          {"class":"FM", "coverage":"11-30", "recovery":None},
    "C2S-Scale-27B":   {"class":"FM", "coverage":32, "recovery":None},
    "Rhaister":        {"class":"summary-stat", "coverage":13, "recovery_seen":0.429, "mean_shift_seen":0.375, "cellgemma_seen":0.505},
}

def audit_rival(name, rv):
    flags=[]
    if isinstance(rv.get("coverage"), int) and rv["coverage"] < 32:
        flags.append(f"COVERAGE-CONFOUNDED({rv['coverage']}/32, 非匹配榜)")
    if rv["class"]=="summary-stat":
        v = "BASELINE-COMPETITIVE-ON-SEEN" if rv["recovery_seen"] > rv["mean_shift_seen"] else "BELOW_MEANSHIFT_BASELINE"
        flags.append("仅 seen-perturbation 子集；unseen 不可泛化")
        return {"rival":name,"verdict":v,"flags":flags,"evidence_ceiling":"machine_checked"}
    if rv.get("recovery") is None:
        # 报告正文断言：7 个 DL/基础模型在幅度指标上平均都低于 mean-shift → 总体覆盖，但 per-model 值未从条形图可靠分离
        return {"rival":name,"verdict":"BELOW_MEANSHIFT_BASELINE (aggregate)","flags":flags+["per-model 值未从图分离；由报告总体断言覆盖，需表格级抽取钉死"],"evidence_ceiling":"machine_checked"}
    v = "BELOW_MEANSHIFT_BASELINE" if rv["recovery"] < rv.get("mean_shift",0.327) else "ABOVE_BASELINE"
    return {"rival":name,"verdict":v,"recovery":rv["recovery"],"flags":flags,"evidence_ceiling":"machine_checked"}

# ---- 一手 Table A.9（pdfplumber 结构化抽取，列对齐）：逐方法 per-split 超 mean-shift 匹配统计 ----
# covered=有数值的设置数(·/–记缺)；beats_MS=其中超 mean-shift 的数；mean_excess=对 mean-shift 平均超额
MATCHED = {
 "CellGemma":   {"covered":32,"beats_MS":32,"mean_excess":0.1408},
 "Rhaister":    {"covered":13,"beats_MS":12,"mean_excess":0.0465},
 "TxPert":      {"covered":30,"beats_MS":10,"mean_excess":-0.0284},
 "MLP":         {"covered":30,"beats_MS":5,"mean_excess":-0.1194},
 "C2S-Scale":   {"covered":32,"beats_MS":6,"mean_excess":-0.1476},
 "STATE-SE":    {"covered":11,"beats_MS":1,"mean_excess":-0.0999},
 "GEARS":       {"covered":16,"beats_MS":0,"mean_excess":-0.1240},
 "scGPT":       {"covered":16,"beats_MS":0,"mean_excess":-0.2442},
 "Tx1-3B":      {"covered":11,"beats_MS":0,"mean_excess":-0.1016},
}

def matched_verdict(name, d):
    flags=[]
    if d["covered"] < 32:
        flags.append(f"COVERAGE-CONFOUNDED({d['covered']}/32)")
    if d["mean_excess"] > 0:
        v = "ABOVE_MEANSHIFT_AVG"
    elif d["beats_MS"] == 0:
        v = "BELOW_ON_ALL_COVERED"
    else:
        v = "BELOW_MEANSHIFT_AVG"
    return {"model":name,"verdict":v,"covered":d["covered"],"beats_MS":d["beats_MS"],
            "mean_excess":d["mean_excess"],"flags":flags,"evidence_ceiling":"machine_checked"}

# ---- 跨指标：CellGemma vs mean-shift（一手 A.9/A.10/A.13，宽表列用"首=CG/末三=MS,UB,CC"启发式）----
CROSSMETRIC = {
 "Pearson_Delta(A.9)":  {"CG_beats_MS":32,"n":32,"mean_excess":0.141,"CG_below_MS":0},
 "DEG_R2_k10(A.10)":    {"CG_beats_MS":24,"n":32,"mean_excess":0.029,"CG_below_MS":8},
 "ROC_AUC(A.13)":       {"CG_beats_MS":23,"n":32,"mean_excess":0.014,"CG_below_MS":9},
}
def crossmetric_verdict(label, d):
    if d["CG_below_MS"]==0 and d["mean_excess"]>0.05:
        v="DOMINANT_ON_METRIC"
    elif d["CG_below_MS"]>0 and d["mean_excess"]>0:
        v="MARGIN_SHRINKS_INVERTS_ON_SUBSET"
    elif d["mean_excess"]<=0:
        v="BELOW_BASELINE_ON_METRIC"
    else:
        v="ABOVE_AVG"
    return {"metric":label,"verdict":v,"CG_beats_MS":f"{d['CG_beats_MS']}/{d['n']}",
            "mean_excess":d["mean_excess"],"CG_below_MS_splits":d["CG_below_MS"],
            "evidence_ceiling":"machine_checked",
            "caveat":"宽表列合并，CG=首值/MS=末三之一(UB前)，逐值需对 PDF 复核"}

# ---- 全 19 指标 CG-vs-mean-shift（一手 A.9–A.20；距离指标按方向处理）----
# (name, direction, beats_MS_of_32, mean_advantage)
ALL19 = {
 "Pearson_Delta":("higher",32,0.1408),"DEG_R2_k10":("higher",24,0.0287),"DEG_R2_k20":("higher",23,0.0233),
 "DEG_R2_k50":("higher",23,0.0159),"DEG_R2_k100":("higher",23,0.0114),
 "DEoverlap_n50":("higher",21,0.0113),"DEoverlap_n100":("higher",21,0.0065),"DEoverlap_n200":("higher",21,0.0040),
 "DEoverlap_n500":("higher",19,0.0009),"DEoverlap_nN":("higher",17,0.0013),
 "PR_AUC":("higher",20,0.0049),"ROC_AUC":("higher",23,0.0135),
 "DE_direction_match":("higher",31,0.1030),"DE_sig_recall":("higher",30,0.1363),"DE_Spearman_LFC":("higher",31,0.1951),
 "DEG_MMD_k20":("lower",24,0.0516),"DEG_MMD_k100":("lower",26,0.0347),
 "W1_DEG_k20":("lower",27,0.3157),"W1_DEG_k100":("lower",20,0.5658),
}
def metric_verdict(name, d):
    direc,beats,adv = d
    if adv>0.05: v="STRONG_ABOVE_BASELINE"
    elif adv>0.01: v="MODEST_ABOVE_BASELINE"
    elif adv>0: v="MARGINAL_ABOVE_BASELINE"
    else: v="BELOW_BASELINE"
    return {"metric":name,"direction":direc,"verdict":v,"beats_MS":f"{beats}/32",
            "mean_advantage":adv,"below_MS_splits":32-beats,"evidence_ceiling":"machine_checked",
            "axis":"vs_mean-shift_baseline（≠报告'vs其他模型排第一'）"}

# ---- vs-methods（一手 A.9–A.20 全方法列，词坐标聚类，A.9 校验 12/12）----
# 每指标：CG 在多少比例设置上是"该设置所有学习模型中最优"（距离指标取最小）
VS_METHODS = {
 "Pearson_Delta":0.944,"DEG_R2_k10":0.696,"DEG_R2_k20":0.846,"DEG_R2_k50":0.857,"DEG_R2_k100":0.818,
 "DEoverlap_n50":0.55,"DEoverlap_n100":0.762,"DEoverlap_n200":0.571,"DEoverlap_n500":0.45,"DEoverlap_nN":0.136,
 "PR_AUC":0.043,"ROC_AUC":0.087,"DE_direction_match":0.944,"DE_sig_recall":0.091,"DE_Spearman_LFC":0.773,
 "DEG_MMD_k20":0.70,"DEG_MMD_k100":0.793,"W1_DEG_k20":0.85,"W1_DEG_k100":0.231,
}
def vs_methods_verdict(name, frac):
    return {"metric":name,"CG_leads_methods_frac":frac,
            "verdict":"LEADS_METHODS" if frac>=0.5 else "NOT_LEADING",
            "evidence_ceiling":"machine_checked",
            "note":"proxy=每设置CG为9学习模型最优的比例；报告用Benchmark Score聚合，集合略有出入"}

def run():
    out={}
    for name,eng in ENGINES.items():
        r=audit(name,eng); out[name]=r
        print(f"\n=== {name} ({r['license']}) ===")
        if r["kill"]=="NOT-AUDITABLE":
            print("  KILL: NOT-AUDITABLE —", r["why"]); continue
        print(f"  splits={r['n_splits']}  点估计超基线={r['point_estimate_beats']}  "
              f"统计稳健(z>=1.96)={r['statistically_robust_beats']}  噪声内={r['fragile_within_noise']}")
        print(f"  KILL: {r['kill']}   ceiling: {r['evidence_ceiling']}")
        print(f"  噪声内 split: {r['fragile_splits']}")
    # 对手横向
    riv={}
    print("\n=== RIVALS (cross-model, coverage-aware) ===")
    for name,rv in RIVALS.items():
        a=audit_rival(name,rv); riv[name]=a
        print(f"  {name:16s} {a['verdict']:32s} {a['flags']}")
    out["_rivals"]=riv; out["_field_finding"]=FIELD_FINDING
    print("\n  FIELD:", FIELD_FINDING)
    # 一手 Table A.9 匹配 per-split 裁决
    mat={}
    print("\n=== MATCHED per-split (Table A.9, pdfplumber) ===")
    for name,d in MATCHED.items():
        mv=matched_verdict(name,d); mat[name]=mv
        print(f"  {name:11s} {mv['verdict']:20s} covered={mv['covered']:2d}/32 beats_MS={mv['beats_MS']:2d} mean_excess={mv['mean_excess']:+.4f} {mv['flags']}")
    out["_matched_a9"]=mat
    # 跨指标：CG 优势是否指标特定
    cm={}
    print("\n=== CROSS-METRIC (CellGemma vs mean-shift; A.9/A.10/A.13) ===")
    for label,d in CROSSMETRIC.items():
        cv=crossmetric_verdict(label,d); cm[label]=cv
        print(f"  {label:20s} {cv['verdict']:32s} beats_MS={cv['CG_beats_MS']} mean_excess={cv['mean_excess']:+.3f} below={cv['CG_below_MS_splits']}")
    out["_crossmetric"]=cm
    # 全 19 指标
    a19={}
    print("\n=== ALL-19 METRICS (CG vs mean-shift, direction-aware) ===")
    for name,d in ALL19.items():
        mv=metric_verdict(name,d); a19[name]=mv
        print(f"  {name:18s} {d[0]:6s} {mv['verdict']:24s} beats={mv['beats_MS']} mean_adv={mv['mean_advantage']:+.4f} below={mv['below_MS_splits']}")
    strong=sum(1 for d in ALL19.values() if d[2]>0.05)
    marginal=sum(1 for d in ALL19.values() if 0<d[2]<=0.015)
    print(f"  → 19/19 平均超基线；强(adv>0.05)={strong}，贴地(adv<=0.015)={marginal}")
    out["_all19"]=a19
    # vs-methods：CG 是否排所有学习模型第一
    vm={}
    leads=sum(1 for f in VS_METHODS.values() if f>=0.5)
    print("\n=== VS-METHODS (CG best-among-learned per setting; A.9-A.20 full cols) ===")
    for name,frac in VS_METHODS.items():
        vv=vs_methods_verdict(name,frac); vm[name]=vv
        if frac<0.5: print(f"  NOT_LEADING {name:18s} {frac}")
    print(f"  → CG 领先(≥50%设置最优)指标数 = {leads}/19  （报告自陈 13/19，独立复现一致）")
    out["_vs_methods"]=vm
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
    # 4) 对手：TxPert(0.308<0.327) → BELOW_MEANSHIFT；scGPT 无 per-model → NOT-AUDITABLE；覆盖率<32 → 标注混淆
    assert audit_rival("TxPert", RIVALS["TxPert"])["verdict"]=="BELOW_MEANSHIFT_BASELINE"
    assert audit_rival("scGPT", RIVALS["scGPT"])["verdict"]=="BELOW_MEANSHIFT_BASELINE (aggregate)"
    assert "COVERAGE-CONFOUNDED(30/32, 非匹配榜)" in audit_rival("TxPert", RIVALS["TxPert"])["flags"]
    print("PASS selftest4 对手横向：低于基线(具体/总体)/覆盖率混淆 均正确标注")
    # 5) 一手 Table A.9 匹配裁决：CellGemma 高于均值；C2S-Scale 纠正为低于均值；scGPT 覆盖内全败
    assert matched_verdict("CellGemma", MATCHED["CellGemma"])["verdict"]=="ABOVE_MEANSHIFT_AVG"
    assert matched_verdict("C2S-Scale", MATCHED["C2S-Scale"])["verdict"]=="BELOW_MEANSHIFT_AVG"
    assert matched_verdict("scGPT", MATCHED["scGPT"])["verdict"]=="BELOW_ON_ALL_COVERED"
    print("PASS selftest5 Table A.9 匹配裁决：CG高于均值 / C2S纠正为低于均值 / scGPT覆盖内全败")
    # 6) 跨指标：Pearson Δ 完胜；ROC-AUC 优势缩水且在子集翻转
    assert crossmetric_verdict("Pearson_Delta(A.9)", CROSSMETRIC["Pearson_Delta(A.9)"])["verdict"]=="DOMINANT_ON_METRIC"
    assert crossmetric_verdict("ROC_AUC(A.13)", CROSSMETRIC["ROC_AUC(A.13)"])["verdict"]=="MARGIN_SHRINKS_INVERTS_ON_SUBSET"
    print("PASS selftest6 跨指标：Pearson完胜 / ROC-AUC缩水且子集翻转（指标特定性）")
    # 7) 全19指标：距离指标(W1)按方向判为高于基线；overlap@N 贴地
    assert metric_verdict("W1_DEG_k100", ALL19["W1_DEG_k100"])["verdict"]=="STRONG_ABOVE_BASELINE"
    assert metric_verdict("DEoverlap_nN", ALL19["DEoverlap_nN"])["verdict"]=="MARGINAL_ABOVE_BASELINE"
    assert all(d[2]>0 for d in ALL19.values()), "19/19 平均应超基线"
    print("PASS selftest7 全19指标：距离指标方向正确 / overlap@N 贴地 / 19/19 平均超基线")
    # 8) vs-methods：CG 领先 13/19（复现报告），PR-AUC/ROC-AUC 不领先
    assert sum(1 for f in VS_METHODS.values() if f>=0.5)==13, "应复现 13/19"
    assert vs_methods_verdict("PR_AUC", VS_METHODS["PR_AUC"])["verdict"]=="NOT_LEADING"
    assert vs_methods_verdict("Pearson_Delta", VS_METHODS["Pearson_Delta"])["verdict"]=="LEADS_METHODS"
    print("PASS selftest8 vs-methods：CG 领先 13/19（复现报告）/ PR-AUC 不领先 / Pearson 领先")
    print("\nALL_PASS = True"); return 0

if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="selftest": sys.exit(selftest())
    run()
