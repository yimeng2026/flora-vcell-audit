# 多模型横向可证伪审计：虚拟细胞扰动预测在"朴素基线"前的真实位置

**A Multi-Model Falsifiable Audit: Where Virtual-Cell Perturbation Models Actually Sit Relative to Naive Baselines**

作者：乔瀚 (yimeng2026)；审计实现：QwenWork
日期：2026-12-05 ｜ 状态：**Under Suspicion** ｜ 证据档：**machine_checked**（一手报告数字经 ≥3 一致二手源转述；92 页主 PDF 未直接解析；无独立复现）
框架：VCIA（P1）；单模型详审见 P2（CellGemma）。

---

## 摘要
我们对 Google DeepMind CellGemma 技术报告所评测的**整个模型面板**（CellGemma、C2S-Scale 27B、scGPT、TxPert、GEARS、STATE-SE 600M、Tx1-3B、Rhaister 等）做覆盖率感知的第三方横向裁决，而非复述厂商榜。三条一手级发现：**(1) 在 Google 自己的面板上，全部 7 个深度学习/基础模型在幅度指标上平均低于 mean-shift 基线，其中 6 个甚至低于"预测零变化"对照**——独立佐证领域"花哨模型打不过朴素基线"的公开结论；**(2) CellGemma 是唯一在全部 32 留出设置上超基线的模型**，但其优势集中在"细胞背景熟悉、扰动新"的泛化轴，在 Dong 等 ±0.06–0.11 的轴上超额落入噪声（P2：24/32 稳健、8/32 脆弱）；**(3) 跨模型榜（0.426 vs 0.250）非匹配比较**——对手仅覆盖 32 设置中的 11–30 个，Google 本人亦声明只有匹配子集比较才公平。据此我们给出诚实定位：CellGemma 的**真实、可防守的贡献是"在熟悉细胞背景下对新扰动的泛化"**，而非"整体碾压对手"；且一个简单汇总统计基线（Rhaister）在已见扰动子集上仍与基线相当。所有结论封顶 machine_checked：逐 split per-model 数字需解析主 PDF，matched-random-null 需逐细胞重跑。

**关键词**：虚拟细胞；横向基准；覆盖率混淆；朴素基线；mean-shift；可证伪；预注册

---

## 1 数据与出处（诚实标注）
| 数字 | 值 | 来源层级 |
|---|---|---|
| 归一化回收率 Pearson Δ | CellGemma 0.489 / mean-shift 0.327 / TxPert 0.308 | 报告，≥3 二手源一致 |
| 综合榜分 | CellGemma 0.426 / mean-shift 0.285 / TxPert 0.250 | 同上 |
| 7 个 DL/FM 平均低于 mean-shift；6 个低于零变化对照 | 报告原话 | 同上 |
| 对手覆盖 11–30/32；仅 CellGemma 与 C2S-Scale 覆盖 32 | 报告 | 同上 |
| Rhaister（汇总统计）13 个 seen 设置 0.43 vs mean-shift 0.38 vs CellGemma 0.51 | 报告 | 同上 |
| 5% 训练数据 → 0.453 vs 全量 0.489（多样性 > 体量） | 报告 | 同上 |

**未直接解析 92 页主 PDF**；per-model 逐 split 回收率多数不在转述源内 → 标 `NOT-AUDITABLE`。

## 2 方法（覆盖率感知裁决，预注册）
对每个对手：
- 覆盖率 < 32 → 打 `COVERAGE-CONFOUNDED` 旗（榜值非匹配，不可与 CellGemma 直接排序）；
- 有 per-model recovery 且 < mean-shift → `BELOW_MEANSHIFT_BASELINE`；
- 无 per-model recovery → `NOT-AUDITABLE`（不默认放行、不臆测）；
- 汇总统计基线（Rhaister）→ 单列 `BASELINE-COMPETITIVE-ON-SEEN`。
实现见 `vcell_killtest.py`（`audit_rival`），自检含此四类判定。

## 3 结果
| 模型 | 类 | 覆盖 | 裁决 |
|---|---|---|---|
| **CellGemma** | FM | 32/32 | **SURVIVES_WITH_FRAGILE**（点估计全超；24/32 稳健，8/32 噪声内） |
| TxPert | DL | 30/32 | **BELOW_MEANSHIFT_BASELINE**（0.308<0.327）+ 覆盖率混淆 |
| scGPT / GEARS / STATE-SE / Tx1-3B / C2S-Scale | DL/FM | 11–32 | **NOT-AUDITABLE**（per-model 数字未取，需 PDF）；但落入"7 个平均低于基线"总体 |
| Rhaister | 汇总统计 | 13/32 | **BASELINE-COMPETITIVE-ON-SEEN**（0.43>0.38，但 <CellGemma 0.51；unseen 不可泛化） |

**领域级发现**：厂商榜"CellGemma 0.426 ≫ TxPert 0.250"读起来像碾压，但**同一报告里 7 个学习模型平均都低于 mean-shift 基线、6 个低于"什么都不预测"**——即**该赛道绝大多数模型尚未稳定超越朴素基线**，CellGemma 的稀缺性恰在于它是唯一全 32 超基线者，而非"分数最高"。

## 4 讨论
1. **真实贡献被榜分误述**：CellGemma 的价值在"泛化到未见扰动"（熟悉细胞背景下约 2× 基线），而非综合分；在**新检测/新供体/新细胞系**（正是工作组最需要的场景）优势缩到 2–3 点甚至噪声内，且解码器不跨测定迁移。
2. **覆盖率混淆是隐性刷分通道**：跨模型榜若不匹配设置即失真——Google 自己点明，我们把它编成 `COVERAGE-CONFOUNDED` 硬旗，任何后续模型都须先过这关。
3. **简单基线的竞争力是警报也是机会**：Rhaister（汇总统计）在已见扰动上接近基线之上，提示"语义/大模型"未必在每档胜过廉价方法——与 VCIA 的"强制基线"判据一致。
4. **诚实边界**：per-model 逐 split 未取全 → 多数对手 `NOT-AUDITABLE`；主 PDF 未解析；预印本、未同行评审、无独立复现 → 封顶 machine_checked。

## 5 结论
把"谁更强"从厂商综合榜，改写成**覆盖率感知、基线锚定**的裁决：CellGemma 是该面板上唯一稳定超朴素基线者，其可防守的贡献是"熟悉细胞背景 × 新扰动"的泛化；对手多数尚未证明稳定超基线，且跨模型直接排序被覆盖率混淆污染。要钉死 per-model 排序需解析主 PDF + 逐细胞重跑。

---

## 可复现
`python vcell_killtest.py`（含 RIVALS 横向 + FIELD 发现）；`selftest` 4/4。
## 参考（标注核实状态）
1. CellGemma 技术报告（Wang, Mahmoudieh, et al., DeepMind+Penn+Google Research+Michigan, 2026-12-01, 92 页预印本）+ 模型卡 `google/cellgemma-e4b` (Apache-2.0). **[一手模型卡已拉；报告数字经二手转述]**
2. *Deep-learning-based gene perturbation effect prediction does not yet outperform simple linear baselines*, Nature Methods 2025. **[清单核实]**
3. *Zero-shot evaluation reveals limitations of single-cell foundation models*, Genome Biology 2025. **[清单]**
4. 二手一致源：OrcaRouter / drozdogan.com / epyhia.com（均引报告数字）。**[二手，已标注]**
5. X-Cell (Xaira, CC-BY-NC-SA)、PRnet (Apache-2.0)、OCOO-T (arXiv:2606.12838) 等同期模型。 **[一手仓库]**
