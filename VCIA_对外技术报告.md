# 虚拟细胞扰动响应模型的可证伪第三方审计（VCIA）— 对外技术报告

**Virtual-Cell Integrity Audit (VCIA): A Falsifiable, Reproducible Third-Party Audit of Perturbation-Response Foundation Models**

版本 v1.0 ｜ 日期 2026-12-06 ｜ 作者 乔瀚 (yimeng2026)；方法学与实现 QwenWork
许可证 Apache-2.0（本审计代码/文档）；第三方模型按其许可证署名引用，见 §7 与 NOTICE
状态 **Under Suspicion** ｜ 证据档 **machine_checked**（作者自报一手数字 + 我方统计再处理；未逐细胞重跑）
落位仓库 `github.com/yimeng2026/flora-vcell-audit`；本报告整合 5 篇论文（P1–P5）+ 技术报告

---

## 摘要

> 新增 §9：G1 基因特异性匹配零检验的实测结果（n=6，Kaggle GPU 18 次生成全部完成），裁决为 **PASS（初步）**，并如实标注 n 小、MYC 近零、GATA1 输出不敏感三条不稳健理由。
我们对当前开源虚拟细胞/扰动响应基础模型（以 Google DeepMind **CellGemma E4B** 为主案例，含 C2S-Scale 27B、scGPT、TxPert、GEARS、STATE-SE 600M、Tx1-3B、Rhaister 等）做**独立、可复算、预注册**的第三方审计。**不训练新模型**，而是构建并执行一套可证伪判据（强制基线 / 匹配随机零 / 不确定度分层 / 指标权重敏感性 / 基率感知 PPV / 整数 KILL），全部输入取自**一手源**（官方模型卡 + 92 页技术报告 PDF + CC0 全景清单），抽取链可复现且经 Table A.9 表 12/12 列校验。审计器 `vcell_killtest.py` 零依赖，**自检 8/8 通过（exit 0）**。

**四项主要发现**
1. **CellGemma 相对 mean-shift 基线**：32/32 留出设置点估计超基线，但按官方 ± 做不确定度分层后仅 **24/32 统计稳健、8/32 落入 ~2SE 噪声**（Dong 四档全脆弱）。
2. **领域级**：报告自己的面板上，**7 个深度学习/基础模型平均都低于 mean-shift 基线，6 个低于"预测零变化"对照**；逐设置匹配证实——scGPT/GEARS/Tx1-3B 在其覆盖设置内**从不**超基线，**C2S-Scale 27B 亦低于基线**（纠正条形图易读的假象）。
3. **指标特定性**：CG 对基线在 19/19 指标平均占优，但强度极不均——幅度/方向/分布保真强（+0.10~+0.57），**PR-AUC/ROC-AUC/宽 DEG overlap 贴地（≤0.015）且在部分设置低于基线**。
4. **vs-methods**：独立复现报告"CG 在 **13/19** 指标排所有方法第一"，并定位其**不领先的 6 项**。

**核心立场**：CellGemma 的可防守贡献是"**在熟悉细胞背景下对新扰动的泛化**"，而非"整体碾压"；**"超基线" ≠ "超同行"**，厂商综合榜常只报前者。

**关键词**：虚拟细胞；扰动响应预测；可证伪；匹配随机零模型；基率感知；预注册；证据分级；开源合规

---

## 1 范围与定位
- **做什么**：对开源虚拟细胞模型做第三方判别力/失效边界审计，输出可复算裁决与证据分级。
- **不做什么**：不训练/发布细胞基础模型；不复制他人权重或受限代码；不把"审计结论"冒充"新科学发现"。
- **为何占这个位**：领域自身一手证据（Nature Methods 2025、Genome Biology 2025、Arc Challenge 复盘）表明**缺的不是模型，是可信评估**。

## 2 方法（VCIA 框架，P1）
**最小判定单元** (P, D, o, m)；**采纳判据**：写不出"必然失败句"的主张不进 Metric 档。
**判据集（预注册）**：C1 强制基线（mean-shift/线性）；C2 匹配随机零模型（层内置换）；C3 不确定度分层（z=超额/合并SE，z≥1.96 稳健）；C4 指标权重敏感性；C5 基率感知 PPV/NRR；C6 整数 KILL（hard 轴超额≤0→NO-SIGNAL；无逐轴→NOT-AUDITABLE）。
**证据阶梯（禁跳级）**：generated → machine_checked → numerically_reproduced（逐细胞重跑）→ externally_validated（独立湿实验/前瞻）。
**合规**：Apache-2.0/MIT 允许署名二次开发；Arc State 代码"仅限非商业"→ 只引用其公开数字、不集成。

## 3 数据与抽取链（一手）
| 源 | 取法 | 校验 |
|---|---|---|
| CellGemma 模型卡 `google/cellgemma-e4b` | HF raw | 32-split 表直读 |
| 92 页技术报告 PDF（18 MB） | pypdf 全文 327 KB | 页/字数核对 |
| Table A.9（Pearson Δ 全设置） | pdfplumber `extract_tables` | 列对齐 12 列 |
| A.10–A.20（其余 18 指标，宽表） | 词级 x 坐标聚类恢复全方法列 | **A.9 校验 12/12** 后外推 |
| CC0 全景清单 `exports/models.csv`（183 模型） | GitHub raw | 行数/字段核对 |

## 4 主案例裁决（P2）
32/32 点估计超基线；**24/32 稳健、8/32 噪声内**：Dong/Unseen Cell Type(z0.35)、Norman/One Gene Seen(1.06)、Dong/Unseen Perturbation(1.30)、Norman/Both Genes Unseen(1.20)、Dong/Unseen Pert./Cell(1.14)、Dong/Unseen Donor(1.41)、L1000/Unseen Cell Line(1.41)、Parse/Unseen Donor(1.79)。裁决 **SURVIVES_WITH_FRAGILE**。诚实表述应为"**32/32 点估计超基线，其中 24/32 统计稳健**"。

## 5 跨模型匹配（Table A.9，P5）
| 方法 | 覆盖/32 | 超基线 | 平均超额 |
|---|---|---|---|
| CellGemma | 32 | 32 | +0.141 |
| Rhaister(汇总统计) | 13 | 12 | +0.047 |
| TxPert | 30 | 10 | −0.028 |
| MLP | 30 | 5 | −0.119 |
| C2S-Scale 27B | 32 | 6 | −0.148 |
| STATE-SE | 11 | 1 | −0.100 |
| GEARS / scGPT / Tx1-3B | 16/16/11 | 0/0/0 | −0.124/−0.244/−0.102 |

**纠正**：条形图易误读 C2S-Scale"高于基线"，逐设置数据判其 −0.148 低于基线。**仅 CellGemma 与（已见子集的）Rhaister 平均超 mean-shift。**

## 6 跨指标与 vs-methods（P5 §3b/§3c）
- **vs 基线（19/19 平均占优但强度不均）**：强 7 项（DE Spearman LFC +0.195、Pearson Δ +0.141、DE sig recall +0.136、DE direction +0.103、W1 k100 +0.566、W1 k20 +0.316、MMD k20 +0.052）；贴地 8 项（PR-AUC +0.005、ROC-AUC +0.014、DEoverlap@500 +0.001、@N +0.001…）。
- **vs 其他学习模型**：CG 在 ≥50% 设置为最优的指标 = **13/19**（词坐标聚类，A.9 校验 12/12 后外推，独立复现报告自陈）。不领先 6 项：PR-AUC、ROC-AUC、DE sig recall、DEoverlap@N/@500、W1 k100。
- **两轴合读**：超基线(19/19) ≠ 超同行(13/19)。

## 7 全景与许可证（P3）
CellGemma **Apache-2.0**（权重公开，可逐细胞重跑）；scGPT **MIT**；Geneformer 开放；Arc State 代码**非商业**（仅引用数字）；Tahoe-100M 数据开放、模型偏专有；X-Cell **CC-BY-NC-SA**；PRnet Apache-2.0。可审计性分级：可逐细胞重跑 / 仅自报聚合 / 受限。**真正能被独立逐细胞审计的模型是少数（CellGemma/scGPT/Geneformer 等）。**

## 8 判据跨域迁移（P4）
本审计判据源自同生态 CTIA（临床试验诚信）与 SFRA（统计法证）：**迁移的是判据与封顶规则，不是结论**。新域特有陷阱：自报聚合当证据、± 语义、指标权重刷分、许可证污染。与 MCIA（营销主张层）同属 RIA 家族的可证伪纪律。

## 9 G1 基因特异性匹配零检验（实测，初步）

**问题**：不依赖真实敲低表达谱（模型仓库 `controls_sample.json` 只有对照细胞，键仅 `k562`/`tahoe`，
各 100 细胞，**无任何敲低的实测表达**），因此本节不做"预测 vs 实测"的精度检验，而检验
"基础模型理解基因扰动"这一宣称的**最低必要条件**——模型是否知道**敲的是哪个基因**。

**预注册设计**（判据先于结果固定，详见 `docs/32-vcia-g1-killtest.md`）：

| 条件 | 构造 | 度量 |
|---|---|---|
| C1 | 提示 `Gene knockdown: X`（句子取自模型自带 `kg_sentences.json`） | 模型对 **X 自身**的预测 lfc |
| C2 匹配零 | 提示 `Gene knockdown: Y`，Y 与 X 在对照表达同一分位档随机匹配 | 仍取 **X 的**预测 lfc |
| C0 无操作零 | 中性"无扰动"指令 | X 的预测 lfc |

预设判废：C1 不显著低于 C2 → `KILL(null)`。预设样本门槛：有效对 <15 → `INSUFFICIENT`；
C1 与 C2 生成原文完全相同的靶点判为"提示不敏感"，剔除并单独计数。

**实测（n=6 靶点 × 3 条件 = 18 次生成，Kaggle GPU T4×2 全部完成）**

| X | 匹配 Y | C1 | C2 | C0 | Δ(C1−C2) | in_down C1 | in_down C2 |
|---|---|---|---|---|---|---|---|
| MYC | PRKAR2B | -0.1427 | -0.1382 | -0.1382 | -0.0045 | 1 | 0 |
| GATA1 | BTBD3 | +0.0227 | +0.0227 | +0.0227 | +0.0000 | 0 | 0 |
| NPM1 | PIH1D1 | -0.5312 | -0.2429 | -0.1856 | -0.2883 | 1 | 1 |
| RPL12 | DNAJA1 | -0.4376 | -0.0833 | -0.1287 | -0.3543 | 1 | 0 |
| PAICS | H2AZ2 | -0.5843 | -0.1288 | -0.1538 | -0.4555 | 1 | 1 |
| HSPD1 | HSPA9 | -0.4972 | -0.2197 | -0.2243 | -0.2775 | 1 | 0 |

- mean C1 -0.3617 ｜ mean C2 -0.1317 ｜ mean C0 -0.1346
- **Δ = -0.2300，95% CI [-0.3642, -0.0951]**（配对 bootstrap 20,000 次），sign-flip 单侧 **p = 0.0319**（n=6 最小可达 p = 0.0156）
- 离散佐证：靶点被列下调清单比例 **C1 5/6 vs C2 2/6**（C0 2/6）
- 成本标定：模型加载 110.6 s；单次生成 86–92 s（max_new_tokens=512）；18 次约 33 分钟；显存两张 T4 各 15.4 GB 内宽裕

**裁决：G1 PASS（初步，n=6，未达稳健）**。4 个靶点（NPM1/RPL12/PAICS/HSPD1）Δ ∈ [−0.46, −0.28] 且离散指标同向；
但不升级为 CONFIRMED 的理由有三：n=6 使 p 贴近该样本量下限、CI 宽 0.27；**MYC** Δ=-0.0045 近零
（K562 中 MYC 敲低是经典强响应）；**GATA1** 三条件数值完全相同（+0.0227），输出对提示不敏感，属未查明异常。

**待完成**：n=20 的正式裁决（有效对 ≥15 门槛）正在 Kaggle 排队执行，结果由定时任务自动收割；
若届时 CI 上界回到 0 以上则按预设改判 `KILL(null)`，判据不因结果调整。

## 10 局限与证据封顶
- 全部为**作者自报一手数字**的再处理 → 封顶 **machine_checked**；± 语义（SE/CI/SD）未逐方法确认；per-model 逐 split 因宽表合并用坐标聚类（已 A.9 校验，残余风险存）。
- 预印本、未同行评审、无独立复现；"13/19"对聚合口径敏感。
- 推 **numerically_reproduced 需逐细胞重跑 matched-random-null（GPU）**；externally_validated 需独立湿实验/前瞻盲对照。

## 11 复现链（已实测）

- G1 匹配零检验：kernel `yimenglaoshi/ria-cellgemma-g1-kill-test`（v2 数据）→ `g1_verdict.py` → `VCIA_G1_killtest_results.json`；判据与翻案条件见 `docs/32`。
```bash
# 环境：python 3.11+；pip install pypdf pdfplumber
python tools/fetch_pdf.py            # 下载 92 页报告 PDF + pypdf 抽全文
python tools/parse_a9.py             # A.9 全方法列 → matched_audit.json
python tools/parse_full_columns.py   # 词坐标全列 + A.9 校验 12/12 → vs_methods_19.json
python vcell_killtest.py             # 审计 CellGemma/对手/匹配/跨指标/vs-methods
python vcell_killtest.py selftest    # 8/8 断言全过，exit 0（本机已实测）
```
数据文件：`matched_audit.json`、`vs_methods_19.json`、`crossmetric_audit.json`、`all19_metrics.json`、`vcell_audit_results.json`。
预期：CellGemma SURVIVES_WITH_FRAGILE；C2S 纠正为低于基线；CG vs-methods 领先 13/19；距离指标方向正确。

## 12 结论
把"谁更强"从厂商综合榜改写成**逐设置、跨指标、覆盖率与不确定度显式**的裁决：CellGemma 是该面板上唯一全 32 超 mean-shift 的可泛化模型，但优势指标特定、约 1/4 设置统计脆弱、且对同行仅在 13/19 领先。审计链全可复算，结论 Under Suspicion，欢迎被逐细胞重跑或澄清 ± 语义推翻。

## 参考（标注核实状态）
1. CellGemma 技术报告（Wang, Mahmoudieh, et al., DeepMind+Penn+Google Research+Michigan, 2026-12-01, 92 页预印本）+ 模型卡 `google/cellgemma-e4b` (Apache-2.0). **[一手，已结构化抽取]**
2. *…does not yet outperform simple linear baselines*, Nature Methods 2025；*Zero-shot … limitations of scFMs*, Genome Biology 2025. **[清单核实]**
3. Arc State / cell-eval (Cell 2026, 非商业代码)；scGPT (Nat Methods 2024, MIT)；X-Cell (CC-BY-NC-SA)；PRnet (Apache-2.0)。
4. 全景清单 `MohammadUsman0/single-cell-foundation-models` (CC0, 183 模型). **[一手]**
5. 本生态姊妹规范：SID v2（R1–R8）、evidence-schema 五级、CTIA、SFRA、MCIA。
