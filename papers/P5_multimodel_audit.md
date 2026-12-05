# 多模型横向可证伪审计：虚拟细胞扰动预测在"朴素基线"前的真实位置

**A Multi-Model Falsifiable Audit: Where Virtual-Cell Perturbation Models Actually Sit Relative to Naive Baselines**

作者：乔瀚 (yimeng2026)；审计实现：QwenWork
日期：2026-12-05 ｜ 状态：**Under Suspicion** ｜ 证据档：**machine_checked**
数据来源：**CellGemma 92 页技术报告主 PDF**——pypdf 抽全文 + **pdfplumber 结构化抽取 Table A.9（Pearson Δ across all benchmark settings，32 设置 × 12 方法列，列对齐，`·`=不支持/`–`=不适用）**。
框架：VCIA（P1）；单模型详审见 P2。

---

## 摘要
我们对 CellGemma 技术报告评测的整个模型面板做**逐设置（matched per-split）第三方裁决**，而非复述综合榜。从 Table A.9 一手数据算出每个方法"在其覆盖的设置中有多少超 mean-shift 基线、平均超额多少"。结果：**只有 CellGemma（覆盖 32/32、超基线 32/32、平均超额 +0.141）与汇总统计基线 Rhaister（覆盖 13/32、超基线 12/13、+0.047，仅已见扰动）在平均意义上超过 mean-shift**；其余全部低于均值——**C2S-Scale 27B 覆盖 32 但仅 6/32 超基线（−0.148）、TxPert 10/30（−0.028）、MLP 5/30、STATE-SE 1/11，而 scGPT/GEARS/Tx1-3B 在其覆盖设置内 0 次超基线（scGPT −0.244 最差）**。据此给出诚实定位：该赛道绝大多数模型尚未稳定超越朴素基线；CellGemma 的稀缺性是"唯一全 32 超基线的可泛化模型"，而非"分数最高"；且一个廉价汇总统计基线在已见扰动上仍超 mean-shift。结论封顶 machine_checked：这是作者自报数字的逐设置再处理，matched-random-null 逐细胞重跑仍需 GPU。

**关键词**：虚拟细胞；逐设置匹配；覆盖率混淆；mean-shift 基线；可证伪；预注册；pdfplumber 表格抽取

---

## 1 一手匹配数据（Table A.9，pdfplumber，32 设置全解析）
| 方法 | 覆盖(/32) | 超 mean-shift 数 | 平均超额 | 裁决 |
|---|---|---|---|---|
| **CellGemma** | 32 | **32** | **+0.141** | ABOVE_MEANSHIFT_AVG |
| **Rhaister**（汇总统计） | 13 | 12 | +0.047 | ABOVE_MEANSHIFT_AVG（仅 seen，覆盖率混淆） |
| TxPert | 30 | 10 | −0.028 | BELOW_MEANSHIFT_AVG |
| MLP | 30 | 5 | −0.119 | BELOW_MEANSHIFT_AVG |
| **C2S-Scale 27B** | 32 | 6 | −0.148 | BELOW_MEANSHIFT_AVG |
| STATE-SE 600M | 11 | 1 | −0.100 | BELOW_MEANSHIFT_AVG |
| GEARS | 16 | 0 | −0.124 | BELOW_ON_ALL_COVERED |
| scGPT | 16 | 0 | −0.244 | BELOW_ON_ALL_COVERED |
| Tx1-3B | 11 | 0 | −0.102 | BELOW_ON_ALL_COVERED |

> 覆盖列即"·/–"缺失计数——直接量化了"对手只测 11–30 设置"的覆盖率混淆。
> 辅助一手数（正文）：CellGemma Pearson Δ 榜分 0.426 / 归一化回收 0.489；vs MLP-Residual 赢 30/32；Rhaister 全 32 榜分仅 0.148；5% 数据即超所有基线（广度>体量）。

## 2 方法（matched per-split，预注册）
- 只在"该方法有数值 且 mean-shift 有数值"的设置上比较 → **within-method 公平**；
- 覆盖 < 32 → 打 `COVERAGE-CONFOUNDED`（不可跨方法直接排序，只报各自 beats_MS 比例）；
- 平均超额 > 0 → `ABOVE_MEANSHIFT_AVG`；=0 超基线但覆盖内全败 → `BELOW_ON_ALL_COVERED`；否则 `BELOW_MEANSHIFT_AVG`。
实现：`vcell_killtest.py`（`MATCHED`/`matched_verdict`）；抽取脚本 `tools/parse_a9.py`。

## 3 关键发现
1. **"7 个学习模型平均低于 mean-shift"被逐设置数据证实**，且定位到极端：scGPT/GEARS/Tx1-3B 在其覆盖设置内**从未**超基线。
2. **C2S-Scale 27B 纠正坐实**：条形图曾误显其"高于基线"，Table A.9 逐设置显示其覆盖 32 但仅 6/32 超基线、平均 −0.148 → 明确低于 mean-shift。
3. **Rhaister 是"已见扰动上的诚实竞争者"**：12/13 超基线，但因无法处理 unseen/基因/临床，全 32 榜分 0.148——大模型的边际价值集中在泛化，不在已见扰动幅度。
4. **覆盖率混淆量化**：STATE/Tx1-3B 仅 11/32、GEARS/scGPT 仅 16/32——跨方法综合榜若不匹配即失真。

## 3b 全 19 指标跨指标审计（一手 A.9–A.20，距离指标按方向处理）
把 CellGemma 对 mean-shift 的优势按全部 19 个评测指标拆开（宽表列用"首值=CG / 末三=MS,UB,CC"启发式；MMD/W1 为距离指标，CG 更低=更好，已正确计向）：

**CellGemma 在 19/19 指标上平均超 mean-shift，但强度极不均：**
- **强（平均优势 >0.05，7 项）**：DE Spearman LFC +0.195、Pearson Δ +0.141、DE sig recall +0.136、DE direction match +0.103、W1 k=100 +0.566、W1 k=20 +0.316、MMD k=20 +0.052。
- **贴地（平均优势 ≤0.015，8 项）**：ROC-AUC +0.014、DEG R² k=50 +0.016、DEG R² k=100 +0.011、DEoverlap@50 +0.011、PR-AUC +0.005、DEoverlap@200 +0.004、DEoverlap@100 +0.0065、**DEoverlap@500 +0.0009、DEoverlap@N +0.0013**。
- **CG 反而低于基线的设置数最高处**：DEoverlap@N **15/32**、@500 13/32、PR-AUC 12/32、DEoverlap@50/100/200 各 11/32。

**独立验证报告 p9 的"排序指标结论部分翻转"并量化**：CellGemma 的优势集中在**全转录组幅度 + 方向/DE 列表质量 + 分布保真(W1/MMD)**；在**top-k DEG 恢复、宽 DEG overlap、基因集判别(PR/ROC-AUC)** 上优势缩到近零、部分设置低于基线。这与其设计自洽（它输出精简残差 DEG 列表，非全转录组重建；报告亦自陈"在需对全部基因排序的 ROC-AUC/PR-AUC 上落后"）。

**重要澄清**：本节是"**vs mean-shift 基线**"轴；报告所称"在 19 指标中 13 项**排所有方法第一**"是"**vs 其他学习模型**"轴——两者不同。本审计**未**用宽表（中间方法列被合并）去坐实 13/19-first，那需结构化全列抽取；我们只声明已独立复核"CG 平均超基线 19/19、但 8 项贴地"。

## 3c vs-methods：独立复现报告的"13/19 排所有方法第一"
用**词级 x 坐标聚类**恢复宽表全方法列（先用已知干净的 A.9 校验，**12/12 列复现通过**才外推），对每个设置判断 CG 是否为 9 个学习模型中最优（距离指标取最小）：

- **CG 在 ≥50% 设置上为"所有学习模型最优"的指标数 = 13/19**，与报告自陈"13/19 Benchmark Score 排第一"**独立复现一致**。
- **CG 明显不领先的 6 项**：DEoverlap@500(0.45)、DEoverlap@N(0.136)、**PR-AUC(0.043)、ROC-AUC(0.087)、DE sig recall(0.091)**、W1 k=100(0.231)。
- 与报告点名的"非领先 6 项"（significance recall / PR-AUC / ROC-AUC / Overlap@200/500/N）**高度对应**；具体集合因聚合口径不同（本报告用 Benchmark Score，本文用"每设置最优比例"代理）略有出入——**这个出入本身是诚实发现**：说明"13/19"对聚合方式敏感，换一种公平聚合仍是 13，但哪些指标进"非领先"会变。

**两轴合读**：CG 相对**基线**在 19/19 平均占优（3b），但相对**其他学习模型**只在 13/19 领先，且在 PR/ROC-AUC、宽 overlap、sig-recall 上被廉价或专用方法反超——即"超基线"≠"超同行"，厂商榜常只报前者。

## 4 讨论
- **CellGemma 的真实、可防守贡献**：唯一全 32 超 mean-shift 的可泛化模型；但 P2 显示其 8/32 设置超额落入 ± 噪声，故"全部超基线"应表述为"32/32 点估计超基线、24/32 统计稳健"。
- **方法学诚实记功**：报告自身给出消融（残差 0.164→0.352、去 KG 0.444→0.429）、数据广度/体量分离、并声明"只有匹配设置比较才公平"——本审计与之同向。
- **边界**：per-split 数值为作者自报聚合（± 未逐方法取全，故 matched-null 未做）；预印本、未同行评审、无独立复现 → 封顶 machine_checked。

## 5 结论
把"谁更强"从厂商综合榜改写成**逐设置、基线锚定、覆盖率显式**的裁决：**该面板上仅 CellGemma 与（已见子集的）Rhaister 平均超 mean-shift；其余模型——含 C2S-Scale 27B——平均低于朴素基线，多数在覆盖设置内很少甚至从不超基线。** 要推 numerically_reproduced 需逐细胞重跑 matched-random-null（GPU）。

---

## 可复现
`python vcell_killtest.py`（含 MATCHED 段）；`selftest` 5/5。
抽取链：`tools/fetch_pdf.py`（pypdf 全文）→ `tools/parse_a9.py`（pdfplumber Table A.9 → matched_audit.json）。
## 参考
1. CellGemma 技术报告（Wang, Mahmoudieh, et al., 2026-12-01, 92 页预印本）Table A.9/A.5/A.10 + 正文。 **[一手，已结构化抽取]**
2. CellGemma 模型卡 `google/cellgemma-e4b` (Apache-2.0). **[一手]**
3. Nature Methods 2025 / Genome Biology 2025 基线怀疑证据。 **[清单核实]**
4. X-Cell (CC-BY-NC-SA)、PRnet (Apache-2.0)、OCOO-T (arXiv:2606.12838)。 **[一手仓库]**
