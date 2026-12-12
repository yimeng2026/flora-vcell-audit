#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""celleval_vcc_audit.py — VCIA v2：虚拟细胞主张的 Cell-Eval/VCC 集成判据。

与 vcell_killtest.py（CellGemma 数值复算）互补：本件审"主张结构"，
锚点为 VCC 2025/2026 官方事实（data/celleval-vcc-anchors.json）。

判据（全部作用于结构化主张记录，零网络）：
  VCIA-C-COMPOSITE  综合分主张必须并列分解指标，且不得把综合分读作准确率
  VCIA-C-BGSPEC     "可泛化/虚拟细胞"主张必须按细胞背景分解报告
  VCIA-C-CALIB      DE 基因检出主张必须报告精确率（过报控制），只报召回=缺陷

用法（stdlib）：
  python celleval_vcc_audit.py selftest
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ANCHORS = os.path.join(HERE, "data", "celleval-vcc-anchors.json")


def composite_judgment(rec):
    out = []
    for c in rec.get("claims", []):
        comp = c.get("composite_score")
        if comp and c.get("headline"):
            if not c.get("per_metric_breakdown"):
                out.append({"j": "VCIA-C-COMPOSITE",
                            "detail": "综合分 %s 作标题主张但未并列分解指标"
                                      % comp})
            if c.get("read_as_accuracy") and not c.get("not_accuracy_disclaimer"):
                out.append({"j": "VCIA-C-COMPOSITE",
                            "detail": "综合分被读作准确率且无免责说明"})
    return out


def bg_specificity_judgment(rec):
    out = []
    for c in rec.get("claims", []):
        if c.get("generalization_claim") and not c.get("per_background_reported"):
            out.append({"j": "VCIA-C-BGSPEC",
                        "detail": "泛化主张未按细胞背景分解——Arc 官方发现头部模型"
                                  "跨背景预测高度相似，均值掩盖背景特异性缺失"})
    return out


def calibration_judgment(rec):
    out = []
    for c in rec.get("claims", []):
        de = c.get("de_detection")
        if de and de.get("recall") is not None and de.get("precision") is None:
            out.append({"j": "VCIA-C-CALIB",
                        "detail": "DE 检出只报召回不报精确率——过报显著基因"
                                  "是本届官方点名的校准失效模式"})
    return out


def audit(rec):
    return composite_judgment(rec) + bg_specificity_judgment(rec) \
        + calibration_judgment(rec)


# ---------------------------------------------------------------- 锚点回归
# 正例：VCC 2026 官方发布形态（综合分+六指标分解+免责+跨背景任务定义）
VCC_OFFICIAL = {
    "id": "ANCHOR-VCC2026-OFFICIAL",
    "claims": [
        {"text": "CellularAI 综合分 0.4399 夺冠", "headline": True,
         "composite_score": 0.4399,
         "per_metric_breakdown": ["DES", "PDS", "MAE", "fc", "dir", "jaccard"],
         "read_as_accuracy": False, "not_accuracy_disclaimer": True},
        {"text": "任务=跨细胞系零样本", "generalization_claim": True,
         "per_background_reported": True},
        {"text": "DE 检出", "de_detection": {"recall": 0.4, "precision": 0.5}},
    ],
}
# 反例：某论文式主张（假想但符合常见失效模式）——三判据应全触发
BAD_PAPER = {
    "id": "ANCHOR-BAD-PATTERN",
    "claims": [
        {"text": "我们的虚拟细胞达到 44% 准确率", "headline": True,
         "composite_score": 0.44, "read_as_accuracy": True},
        {"text": "模型可泛化到任意细胞类型", "generalization_claim": True},
        {"text": "DE 基因检出召回领先", "de_detection": {"recall": 0.8}},
    ],
}


def selftest():
    ok = True
    if audit(VCC_OFFICIAL):
        ok = False
        print("FAIL vcc-official 误报:", audit(VCC_OFFICIAL))
    else:
        print("PASS vcc-official: 官方分解形态零误报")
    got = sorted({f["j"] for f in audit(BAD_PAPER)})
    want = ["VCIA-C-BGSPEC", "VCIA-C-CALIB", "VCIA-C-COMPOSITE"]
    if got != want:
        ok = False
        print("FAIL bad-pattern: expect", want, "got", got)
    else:
        print("PASS bad-pattern: 三失效模式全捕获")
    if os.path.exists(ANCHORS):
        json.load(open(ANCHORS, encoding="utf-8"))
        print("PASS anchors json 合法")
    else:
        ok = False
        print("FAIL anchors 缺失")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(selftest() if len(sys.argv) > 1 and sys.argv[1] == "selftest"
                     else selftest())
