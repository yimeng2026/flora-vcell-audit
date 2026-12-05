# 一手数据独立裁决：CellGemma (E4B) 相对 mean-shift 基线的真实判别力与失效边界

**A Primary-Source Adjudication of CellGemma (E4B): How Much Signal Beyond the Mean-Shift Baseline, and Where It Is Statistically Fragile**

作者：乔瀚 (yimeng2026)；审计实现：QwenWork
日期：2026-12-05 ｜ 状态：**Under Suspicion** ｜ 证据档：**machine_checked**（作者自报聚合 + 我方统计再处理；未逐细胞重跑）
方法框架见姊妹篇 P1（VCIA）。被测模型：`google/cellgemma-e4b`（Apache-2.0，Google DeepMind, 2026-12）。

---

## 摘要
我们用 CellGemma **官方模型卡**公布的 32 个留出泛化 split（指标 Pearson Δ，含各家自报 ± ）做独立裁决，而非转述新闻或厂商榜。结果：**点估计上 32/32 全部超 mean-shift 基线**（与官方"32 项全超"一致）；但把"±"当作标准误做不确定度分层后，**仅 24/32 在 z≥1.96 下统计稳健，8/32 的超额落在 ~2 SE 噪声内**——尤其 **Dong 数据集全部 4 档**（±0.06–0.11）以及 Norman One-Gene-Seen / Both-Genes-Unseen、L1000 Unseen-Cell-Line、Parse Unseen-Donor。据此我们主张：CellGemma 的诚实表述应为"**32/32 点估计超基线，其中 24/32 统计稳健**"，而非无保留的"全部超基线"。对手模型（TxPert/GEARS/scGPT/STATE/Tx1-3B/C2S-Scale）不在模型卡逐 split 表内、仅有 composite，故判 **NOT-AUDITABLE**——审计器拒绝给自报榜盖章。结论封顶 machine_checked：证实/推翻需拉公开 checkpoint 逐细胞重跑。

**关键词**：CellGemma；虚拟细胞；mean-shift 基线；不确定度；预注册 KILL；可证伪

---

## 1 被测对象（一手事实）
- 架构：Gemma 4 E4B（Dense），总参 8B（含嵌入）/ 有效参 4.5B，42 层，滑窗 512，上下文 16K，词表 282K（含 ~20K 人类蛋白编码基因单 token）。
- 训练：scBaseCount/HCA/CellxGene 非扰动单细胞预训练 → 10 个公开扰动数据集微调（小分子/CRISPR 单敲与组合/细胞因子/临床队列）。
- 机制：**两段式**——Stage1 预测相对 mean-shift 基线的**残差 DEG 排序**（+GENE/-GENE），Stage2 数据集专属 ExpressionDecoder 还原连续表达/LFC。
- 许可：Apache-2.0；权重 `google/cellgemma-e4b`。
- 官方自陈局限：仅限研究、非临床；预测反映高通量筛选中学到的统计规律，须独立湿实验验证；解码器不跨测定转移。

## 2 方法（引自 VCIA）
对每个 split：`超额 = Δ_model − Δ_baseline`；`z = 超额 / sqrt(SE_model² + SE_baseline²)`；预注册 z≥1.96 为稳健。KILL：hard 轴超额≤0 → NO-SIGNAL；无逐轴 → NOT-AUDITABLE。**± 假定为 SE**（明示；若为 95%CI/SD 则 z 变）。

## 3 结果
### 3.1 汇总
| 指标 | 值 |
|---|---|
| 留出 split 数 | 32 |
| 点估计超基线 | 32/32 |
| 统计稳健 (z≥1.96) | 24/32 |
| 噪声内 (0<超额, z<1.96) | 8/32 |
| 负向 split | 0 |
| 裁决 | **SURVIVES_WITH_FRAGILE** |
| 证据封顶 | machine_checked |

### 3.2 8 个"统计脆弱"split（超额落在 ~2SE 内）
| split | Δ_model | Δ_base | 超额 | z |
|---|---|---|---|---|
| Dong / Unseen Cell Type | 0.53 | 0.50 | 0.03 | 0.35 |
| Norman / One Gene Seen | 0.49 | 0.46 | 0.03 | 1.06 |
| Dong / Unseen Perturbation | 0.47 | 0.36 | 0.11 | 1.30 |
| Norman / Both Genes Unseen | 0.55 | 0.48 | 0.07 | 1.20 |
| Dong / Unseen Pert./Cell | 0.56 | 0.39 | 0.17 | 1.14 |
| Dong / Unseen Donor | 0.58 | 0.47 | 0.11 | 1.41 |
| L1000 / Unseen Cell Line | 0.15 | 0.13 | 0.02 | 1.41 |
| Parse / Unseen Donor | 0.20 | 0.16 | 0.04 | 1.79 |

### 3.3 稳健侧（节选，z 很高）
Tahoe Unseen Perturbation (0.56 vs 0.26, z≈14)、EmeraldBay Unseen Perturbation (0.25 vs 0.05)、TISCH Cross-Study (0.28 vs 0.05)、Norman Both Genes Seen (0.74 vs 0.53) 等——多数化学/遗传扰动留出轴超额显著。

### 3.4 对手
TxPert/GEARS/scGPT/STATE-SE/Tx1-3B/C2S-Scale 仅在厂商对比中给 composite（如 CellGemma 0.426 vs TxPert 0.250，**此为二手来源**），**无逐 split 公布于模型卡** → `NOT-AUDITABLE`。逐轴裁决需 15MB 报告 PDF 或各家 repo。

## 4 讨论
1. **"全部超基线"应限定**：Dong 四档 ± 宽达 0.06–0.11，其"超基线"在当前不确定度下不可区分于零——这不是说 Dong 上模型无效，而是**卡片点估计不足以支撑无保留的稳健声称**。
2. **± 语义是关键假设**：若卡片 ± 实为 95%CI 半宽，则 SE≈±/1.96，z 会放大约 1.96 倍，脆弱数将减少——**故必须逐细胞重跑才能钉死**（这正是封顶 machine_checked 的理由，也是诚实的边界）。
3. **指标权重敏感性**：若只统计最难轴（unseen mechanism/donor/cell-line），稳健比例下降，提示"综合榜"会掩盖脆弱轴。
4. **与领域自陈一致**：官方亦称"最难泛化档适合排优先级、看方向，不适合当唯一依据"——我们的统计分层给出该自陈的**定量版本**。

## 5 结论
CellGemma 相对 mean-shift 基线**确有真实、非假象的残差信号**（多数留出轴 z 很高），但"32/32 全超"的无保留表述应细化为 **32/32 点估计、24/32 统计稳健、8/32 噪声内**。裁决可被推翻：任何人给出逐细胞预测重跑、或澄清 ± 语义，我们即改判留痕。

---

## 可复现
`vcell_killtest.py`（仓库 flora-vcell-audit）；输入 = 模型卡 32-split 表（一手）。
## 参考
1. CellGemma model card `google/cellgemma-e4b`, Apache-2.0, DeepMind 2026-12. **[一手]**
2. VCIA framework（本生态 P1）。
3. 二手 composite 对比与 CAR-T/GPNMB 湿实验：媒体转述官方发布 **[二手，标注]**。
