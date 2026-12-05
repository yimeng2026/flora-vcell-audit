#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
vcell_killtest.py — Virtual-Cell model integrity audit (VCIA) harness.

复用本生态现成判据（SID R4-R8 / CTIA 基率感知 / SFRA 匹配随机零模型+预注册KILL），
把"虚拟细胞模型"当被测引擎，统一过一遍可证伪裁决。

零依赖（stdlib）。当前用各家**官方公布的留出泛化指标**（Pearson Δ vs mean-shift 基线）作输入；
真正的 matched-random-null（逐细胞置换）需要公开 checkpoint 重跑，本脚本据此把证据档
诚实封顶为 machine_checked，不假装到 numerically_reproduced。

用法：
    python vcell_killtest.py            # 审计已登记的引擎（CellGemma 等）
    python vcell_killtest.py selftest   # 自检：必须能抓出"过拟合/无信号"引擎
"""
import json, sys, statistics as st

# ---- 已登记引擎：数值来自官方发布/报告（见 LANDSCAPE.md 来源），非本脚本臆造 ----
# 每个 split: (name, model_pearson_delta, meanshift_baseline_pearson_delta, axis)
#   axis: "easy"=已见扰动/已见基因组合; "hard"=未见扰动/未见细胞系/跨研究
ENGINES = {
    "CellGemma-E4B": {
        "license": "Apache-2.0",
        "source": "DeepMind 2026-12 report (published held-out Pearson Δ vs mean-shift)",
        "composite": 0.426,
        "splits": [
            ("tahoe/unseen_perturbation", 0.56, 0.26, "hard"),
            ("tahoe/unseen_cell_line",    0.73, 0.59, "hard"),
            ("norman/both_genes_seen",    0.74, 0.53, "easy"),
            ("tisch/cross_study",         0.28, 0.05, "hard"),
        ],
    },
    # 对手只有 composite 榜值（各家自报），无逐 split 公布 → 只登记、判"不可逐轴审计"
    "TxPert": {"license": "unknown", "source": "rival composite only (self-reported)",
               "composite": 0.250, "splits": []},
}

# ---- 判据 ----
def excess(s):
    return s[1] - s[2]

def beats_baseline(s):
    return s[1] > s[2]

def sign_consistency(splits):
    """所有留出轴超额符号是否一致（>0）。真 matched-null 需逐细胞数据，这里用符号检验作下限代理。"""
    if not splits: return None
    pos = sum(1 for s in splits if excess(s) > 0)
    return pos / len(splits)

def metric_weight_sensitivity(splits):
    """换指标权重（只看最难轴）结论是否翻转：返回 hard 轴平均超额 vs easy 轴平均超额。"""
    hard = [excess(s) for s in splits if s[3] == "hard"]
    easy = [excess(s) for s in splits if s[3] == "easy"]
    return {
        "hard_mean_excess": round(st.mean(hard), 4) if hard else None,
        "easy_mean_excess": round(st.mean(easy), 4) if easy else None,
        "ranking_robust_on_hard": (bool(hard) and all(e > 0 for e in hard)),
    }

def kill_verdict(engine):
    """预注册 KILL（事前写死）：
       - 若任一 hard 留出轴超额 <= 0 → NO-SIGNAL（该轴塌，不宣称稳健）
       - 若无逐 split 可审数据 → NOT-AUDITABLE（不默认放行）
       - 否则 SURVIVES（在公布留出轴上稳定超 mean-shift 基线）
    """
    sp = engine["splits"]
    if not sp:
        return "NOT-AUDITABLE", "仅 composite，无逐留出轴可审"
    hard = [s for s in sp if s[3] == "hard"]
    if hard and any(excess(s) <= 0 for s in hard):
        return "NO-SIGNAL", "存在 hard 留出轴未超基线"
    if all(beats_baseline(s) for s in sp):
        return "SURVIVES", "全部公布留出轴稳定超 mean-shift 基线"
    return "WEAK", "部分轴未超基线"

def evidence_ceiling(engine, verdict):
    """诚实封顶：只用官方聚合指标 → 最高 machine_checked；
       numerically_reproduced 需拉公开 checkpoint 逐细胞重跑；externally_validated 需同行/前瞻。"""
    if verdict == "NOT-AUDITABLE":
        return "generated"
    return "machine_checked"

def audit(name, engine):
    sp = engine["splits"]
    v, why = kill_verdict(engine)
    rec = {
        "engine": name, "license": engine.get("license"),
        "source": engine.get("source"), "composite": engine.get("composite"),
        "n_splits": len(sp),
        "sign_consistency": (round(sign_consistency(sp), 4) if sp else None),
        "per_split_excess": {s[0]: round(excess(s), 4) for s in sp},
        "metric_weight": metric_weight_sensitivity(sp),
        "kill": v, "why": why,
        "evidence_ceiling": evidence_ceiling(engine, v),
        "note": "Pearson Δ vs mean-shift；matched-random-null 逐细胞置换待公开 checkpoint 重跑",
    }
    return rec

def run():
    out = {}
    for name, eng in ENGINES.items():
        r = audit(name, eng)
        out[name] = r
        print(f"\n=== {name} ({r['license']}) ===")
        print(f"  source      : {r['source']}")
        print(f"  composite   : {r['composite']}")
        print(f"  per-split Δ : {r['per_split_excess']}")
        print(f"  sign-consist: {r['sign_consistency']}")
        print(f"  metric-wt   : {r['metric_weight']}")
        print(f"  KILL        : {r['kill']} — {r['why']}")
        print(f"  ceiling     : {r['evidence_ceiling']}")
    json.dump(out, open("vcell_audit_results.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print("\n[written] vcell_audit_results.json")
    return out

def selftest():
    """自检：审计器必须能抓出'过拟合/无信号'引擎，且对真实引擎诚实封顶。"""
    ok = True
    # 1) 一个在 hard 轴塌掉的合成弱引擎 → 必须 NO-SIGNAL
    weak = {"license": "synthetic", "source": "selftest", "composite": 0.4,
            "splits": [("a/unseen", 0.30, 0.31, "hard"),   # 未超基线
                       ("b/seen",   0.80, 0.50, "easy")]}
    v, _ = kill_verdict(weak)
    assert v == "NO-SIGNAL", f"应抓出无信号，得 {v}"
    print("PASS  selftest1: hard 轴未超基线 → NO-SIGNAL")
    # 2) 只有 composite 的对手 → NOT-AUDITABLE（不默认放行）
    v2, _ = kill_verdict({"splits": [], "composite": 0.25})
    assert v2 == "NOT-AUDITABLE", v2
    print("PASS  selftest2: 无逐轴数据 → NOT-AUDITABLE（不默认放行）")
    # 3) 真实 CellGemma → SURVIVES 但 ceiling 必须停在 machine_checked（不许跳级）
    r = audit("CellGemma-E4B", ENGINES["CellGemma-E4B"])
    assert r["kill"] == "SURVIVES", r["kill"]
    assert r["evidence_ceiling"] == "machine_checked", r["evidence_ceiling"]
    print("PASS  selftest3: CellGemma SURVIVES 且封顶 machine_checked（未跳级）")
    print("\nALL_PASS =", ok)
    return 0

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "selftest":
        sys.exit(selftest())
    run()
