# VCIA 技术报告：虚拟细胞扰动响应模型的可证伪第三方审计

**Virtual-Cell Integrity Audit (VCIA): A Falsifiable, Reproducible Third-Party Audit of Perturbation-Response Foundation Models**

版本 v1.0 ｜ 日期 2026-12-05 ｜ 作者 乔瀚 (yimeng2026)；方法学与实现 QwenWork
许可证 Apache-2.0（本审计代码）；第三方模型归属见 §13 与仓库 NOTICE
状态 **Under Suspicion** ｜ 证据档 **machine_checked**（作者自报一手数字 + 我方统计再处理；未逐细胞重跑）

---

## 摘要
本报告汇编我们对当前开源虚拟细胞/扰动响应基础模型（以 Google DeepMind **CellGemma E4B** 为主案例，含 C2S-Scale 27B、scGPT、TxPert、GEARS、STATE-SE 600M、Tx1-3B、Rhaister 等）的**独立、可复算、预注册**第三方审计。我们**不训练新模型**，而是构建并执行一套可证伪判据（强制基线 / 匹配随机零 / 不确定度分层 / 指标权重敏感性 / 基率感知 PPV / 整数 KILL），全部输入取自**一手源**（官方模型卡 + 92 页技术报告 PDF + CC0 全景清单），抽取链可复现且经 A.9 表 12/12 列校验。

**四项主要发现**
1. **CellGemma 相对 mean-shift 基线**：32/32 留出设置点估计超基线，但按官方 ± 做不确定度分层后仅 **24/32 统计稳健、8/32 落入 ~2SE 噪声**（Dong 四档全脆弱）。
2. **领域级**：报告自己的面板上，**7 个深度学习/基础模型平均都低于 mean-shift 基线，6 个低于"预测零变化"对照**；逐设置匹配证实——scGPT/GEARS/Tx1-3B 在其覆盖设置内**从不**超基线，**C2S-Scale 27B 亦低于基线**（纠正了条形图易读的假象）。
3. **指标特定性**：CG 对基线在 19/19 指标平均占优，但强度极不均——幅度/方向/分布保真强（+0.10~+0.57），**PR-AUC/ROC-AUC/宽 DEG overlap 贴地（≤0.015）且在部分设置低于基线**。
4. **vs-methods**：独立复现报告"CG 在 **13/19** 指标排所有方法第一"，并定位其**不领先的 6 项**（PR-AUC 0.043、ROC-AUC 0.087、DE sig recall 0.091、DEoverlap@N 0.136、W1 k100 0.231、@500 0.45）。

**核心立场**：CellGemma 的可防守贡献是"**在熟悉细胞背景下对新扰动的泛化**"，而非"整体碾压"；"超基线"≠"超同行"，厂商榜常只报前者。

---

## 1 范围与定位
- **做什么**：对开源虚拟细胞模型做第三方判别力/失效边界审计，输出可复算裁决与证据分级。
- **不做什么**：不训练/发布细胞基础模型；不复制他人权重或受限代码；不把"审计结论"冒充为"新科学发现"。
- **为何占这个位**：领域自身证据（Nature Methods 2025、Genome Biology 2025、Arc Challenge 复盘）表明缺的不是模型，是**可信评估**。

## 2 方法（VCIA 框架）
**最小判定单元** (P, D, o, m)；**采纳判据**：写不出"必然失败句"的主张不进 Metric 档。
**判据集（预注册）**：C1 强制基线（mean-shift/线性）；C2 匹配随机零模型（层内置换）；C3 不确定度分层（z=超额/合并SE，z≥1.96 稳健）；C4 指标权重敏感性；C5 基率感知 PPV/NRR；C6 整数 KILL（hard 轴超额≤0→NO-SIGNAL；无逐轴→NOT-AUDITABLE）。
**证据阶梯（禁跳级）**：generated → machine_checked → numerically_reproduced（逐细胞重跑）→ externally_validated（独立湿实验/前瞻）。
**合规**：Apache-2.0/MIT 允许署名二次开发；Arc State 代码"仅限非商业"→ 只引用其公开数字、不集成。

## 3 数据与抽取链（一手）
| 源 | 取法 | 校验 |
|---|---|---|
| CellGemma 模型卡 `google/cellgemma-e4b` | HF raw（urllib） | 32-split 表直读 |
| 92 页技术报告 PDF | `storage.googleapis.com/deepmind-media/gemma/cellgemma-report.pdf`（18 MB）→ pypdf 全文 327 KB | 页/字数核对 |
| Table A.9（Pearson Δ 全设置） | pdfplumber `extract_tables` text 策略 | 列对齐 12 列 |
| A.10–A.20（其余 18 指标，宽表） | **词级 x 坐标聚类**恢复全方法列 | **A.9 校验 12/12** 后外推 |
| CC0 全景清单 | GitHub raw `exports/models.csv`（183 模型） | 行数/字段核对 |

## 4 案例：CellGemma 逐设置裁决
32/32 点估计超基线；**24/32 稳健、8/32 噪声内**：Dong/Unseen Cell Type(z0.35)、Norman/One Gene Seen(1.06)、Dong/Unseen Perturbation(1.30)、Norman/Both Genes Unseen(1.20)、Dong/Unseen Pert./Cell(1.14)、Dong/Unseen Donor(1.41)、L1000/Unseen Cell Line(1.41)、Parse/Unseen Donor(1.79)。裁决 **SURVIVES_WITH_FRAGILE**。

## 5 跨模型匹配（Table A.9）
| 方法 | 覆盖/32 | 超基线 | 平均超额 |
|---|---|---|---|
| CellGemma | 32 | 32 | +0.141 |
| Rhaister(汇总统计) | 13 | 12 | +0.047 |
| TxPert | 30 | 10 | −0.028 |
| MLP | 30 | 5 | −0.119 |
| C2S-Scale 27B | 32 | 6 | −0.148 |
| STATE-SE | 11 | 1 | −0.100 |
| GEARS / scGPT / Tx1-3B | 16/16/11 | 0/0/0 | −0.124/−0.244/−0.102 |

**纠正**：条形图易误读 C2S-Scale"高于基线"，逐设置数据判其 −0.148 低于基线。

## 6 跨指标（19 项，方向感知）
CG 对 mean-shift 平均超额：Pearson Δ +0.141、DE Spearman LFC +0.195、DE sig recall +0.136、DE direction match +0.103、W1 k100 +0.566、W1 k20 +0.316、MMD k20 +0.052（强）；PR-AUC +0.005、DEoverlap@500 +0.001、@N +0.001、ROC-AUC +0.014（贴地，且部分设置低于基线，如 TISCH 研究内 ROC-AUC 0.391<0.489）。

## 7 vs-methods 排名
CG 在 ≥50% 设置上为"所有学习模型最优"的指标 = **13/19**（独立复现报告声明）。不领先 6 项：PR-AUC、ROC-AUC、DE sig recall、DEoverlap@N/@500、W1 k100。两轴合读：**超基线(19/19) ≠ 超同行(13/19)**。

## 8 全景与许可证
CellGemma **Apache-2.0**（权重公开，可逐细胞重跑）；scGPT **MIT**；Geneformer 开放；Arc State 代码**非商业**（仅引用数字）；Tahoe-100M 数据开放、模型偏专有；X-Cell **CC-BY-NC-SA**；PRnet Apache-2.0。可审计性分级：可逐细胞重跑 / 仅自报聚合 / 受限。

## 9 判据跨域迁移
本审计的判据源自同生态 CTIA（临床试验诚信：混杂控制/基率 PPV/编排校准）与 SFRA（统计法证：匹配随机零/双通道/预注册 KILL/intra≠inter-rater）。迁移的是**判据与封顶规则**，非结论；新域特有陷阱：自报聚合当证据、± 语义、指标权重刷分、许可证污染。

## 10 局限与证据封顶
- 全部为**作者自报一手数字**的再处理 → 封顶 **machine_checked**；± 语义（SE/CI/SD）未逐方法确认；per-model 逐 split 因宽表合并用坐标聚类（已 A.9 校验，残余风险存）。
- 预印本、未同行评审、无独立复现；"13/19"对聚合口径敏感。
- 推 numerically_reproduced 需逐细胞重跑 matched-random-null（GPU）；externally_validated 需独立湿实验/前瞻盲对照。

## 11 复现指南
```bash
# 环境：python 3.11；pip install pypdf pdfplumber
# 1) 取一手源
python tools/fetch_pdf.py            # 下载 92 页报告 PDF + pypdf 抽全文
# 2) 结构化抽取
python tools/parse_a9.py             # A.9 全方法列（列对齐）→ matched_audit.json
python tools/parse_crossmetric.py    # A.10/A.13 CG-vs-MS（首/末三启发式）
python tools/parse_all_metrics.py    # A.9–A.20 全 19 指标（方向感知）
python tools/parse_full_columns.py   # 词坐标全列 + A.9 校验 12/12 → vs_methods_19.json
# 3) 审计裁决（零依赖，可单测）
python vcell_killtest.py             # 输出 CellGemma/对手/匹配/跨指标/vs-methods
python vcell_killtest.py selftest    # 8/8 断言全过，exit 0
```
预期：CellGemma SURVIVES_WITH_FRAGILE；C2S 纠正为低于基线；CG vs-methods 领先 13/19；距离指标方向正确。

## 12 结论
把"谁更强"从厂商综合榜改写成**逐设置、跨指标、覆盖率与不确定度显式**的裁决：CellGemma 是该面板上唯一全 32 超 mean-shift 的可泛化模型，但优势指标特定、约 1/4 设置统计脆弱、且对同行仅在 13/19 领先。审计链全可复算，结论 Under Suspicion，欢迎被逐细胞重跑或澄清 ± 语义推翻。

---

## 13 合规与归属
本仓仅含审计代码/数据/文档，**不含任何第三方模型权重或受限代码**。第三方模型按其各自许可证**引用/署名**：CellGemma(Apache-2.0, DeepMind)、scGPT(MIT)、Arc State(非商业代码，仅引用公开数字)、Tahoe-100M、X-Cell(CC-BY-NC-SA)、PRnet(Apache-2.0) 等。商标归各自所有者；提及不代表背书。

## 参考
1. CellGemma 技术报告（Wang, Mahmoudieh, et al., DeepMind+Penn+Google Research+Michigan, 2026-12-01, 92 页预印本）+ 模型卡 `google/cellgemma-e4b` (Apache-2.0). **[一手，已结构化抽取]**
2. *…does not yet outperform simple linear baselines*, Nature Methods 2025；*Zero-shot … limitations of scFMs*, Genome Biology 2025. **[清单核实]**
3. Arc State / cell-eval (Cell 2026, 非商业代码)；scGPT (Nat Methods 2024, MIT)；X-Cell (CC-BY-NC-SA)；PRnet (Apache-2.0)；OCOO-T (arXiv:2606.12838)。
4. 全景清单 `MohammadUsman0/single-cell-foundation-models` (CC0, 183 模型). **[一手]**
5. 本生态姊妹规范：SID v2（R1–R8）、evidence-schema 五级量表、CTIA、SFRA。
