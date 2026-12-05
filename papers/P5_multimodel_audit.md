# 多模型横向可证伪审计：虚拟细胞扰动预测在"朴素基线"前的真实位置

**A Multi-Model Falsifiable Audit: Where Virtual-Cell Perturbation Models Actually Sit Relative to Naive Baselines**

作者：乔瀚 (yimeng2026)；审计实现：QwenWork
日期：2026-12-05 ｜ 状态：**Under Suspicion** ｜ 证据档：**machine_checked**
数据来源：**CellGemma 92 页技术报告主 PDF（pypdf 直接抽取全文）+ 官方模型卡**；条形图名字↔数值映射不可靠处，一律以正文文字为准。
框架：VCIA（P1）；单模型详审见 P2（CellGemma）。

---

## 摘要
对 Google DeepMind CellGemma 技术报告评测的整个模型面板（CellGemma、C2S-Scale 27B、scGPT、TxPert、GEARS、STATE-SE 600M、Tx1-3B、Rhaister、MLP/MLP-Residual）做覆盖率感知、基线锚定的第三方横向裁决。一手 PDF 正文的核心断言（非厂商榜话术）：**在幅度指标（Pearson Δ、DEG R²）上，全部 7 个已发表深度学习/基础模型平均都低于 mean-shift 基线，其中 6 个低于"预测零变化"对照；只有 CellGemma（全部 32 设置）与汇总统计基线 Rhaister（仅 13 个已见扰动设置）超过 mean-shift。** CellGemma 归一化回收率 0.489、Pearson Δ 榜分 0.426；即便对"喂入相同残差先验的前馈 MLP"（MLP-Residual，0.352）也只赢 **30/32** 设置（非 32/32）。Rhaister 在其 13 个已见设置回收 42.9%（同子集 mean-shift 37.5%、CellGemma 50.5%），但全 32 设置榜分仅 0.148（无法泛化到未见扰动/基因/临床）。跨模型综合榜（0.426 vs 0.250）因对手仅覆盖 11–30/32 而**非匹配比较**。诚实定位：CellGemma 的可防守贡献是"**在熟悉细胞背景下对新扰动的泛化**"，而非"整体碾压"；且**一个简单汇总统计基线在已见扰动上仍接近基线之上**。

**关键词**：虚拟细胞；横向基准；覆盖率混淆；朴素基线；mean-shift；可证伪；预注册；消融

---

## 1 一手数字（pypdf 抽取，正文为准）
| 量 | 值 | 出处 |
|---|---|---|
| CellGemma Pearson Δ 榜分 / 归一化回收 | 0.426 / 0.489 | p8/p57 |
| MLP-Residual（同残差先验前馈） | 0.352 / 0.404 | p57 |
| TxPert 榜分 | 0.250 | p58 |
| MLP（无残差） | 0.164 | p58 |
| Mean-Shift 榜分 | 0.285 | p58 |
| Rhaister：13 seen 回收 / 同子集 mean-shift / CellGemma / 全32 榜分 | 42.9% / 37.5% / 50.5% / 0.148 | p8 |
| CellGemma vs MLP-Residual 赢设置数 | 30/32（Pearson Δ） | p57 |
| 残差表述增益（喂经验 mean-shift） | 0.164→0.352（>2×） | p57 |
| 去 STRING-KG（16 遗传/细胞因子设置） | Pearson Δ 0.444→0.429；DEG R² 0.552→0.377 | p57 |
| 5% 随机数据 | 回收 0.45–0.49，"5% 即超所有基线"；广度>体量 | p56 |
| 19 指标族 CellGemma 居首 | 13/19（含全部幅度/方向指标） | p9 |

## 2 方法（覆盖率感知裁决，预注册）
- 覆盖 < 32 → `COVERAGE-CONFOUNDED`（榜值非匹配，不可与 CellGemma 直接排序）。
- 有 per-model 值且 < mean-shift → `BELOW_MEANSHIFT_BASELINE`。
- per-model 值未从条形图可靠分离、但被正文总体断言覆盖 → `BELOW_MEANSHIFT_BASELINE (aggregate)`（需表格级抽取钉死）。
- 汇总统计基线（Rhaister）→ `BASELINE-COMPETITIVE-ON-SEEN`。
实现见 `vcell_killtest.py`（`audit_rival`/`FIELD_FINDING`/`PRIMARY`），自检 4/4。

## 3 结果（对手横向）
| 模型 | 类 | 覆盖 | 裁决 |
|---|---|---|---|
| **CellGemma** | FM | 32/32 | **SURVIVES_WITH_FRAGILE**（点估计全超；24/32 稳健，8/32 噪声内） |
| TxPert | DL | 30/32 | **BELOW_MEANSHIFT_BASELINE**（0.308<0.327）+ 覆盖率混淆 |
| scGPT / GEARS / STATE-SE / Tx1-3B / C2S-Scale | DL/FM | 11–32 | **BELOW_MEANSHIFT_BASELINE (aggregate)**（正文断言覆盖；per-model 待表格抽取） |
| Rhaister | 汇总统计 | 13/32 | **BASELINE-COMPETITIVE-ON-SEEN**（42.9%>37.5% 同子集，但全 32 仅 0.148） |

**自我纠正（纪律生效）**：上一版我从条形图误读 C2S-Scale 0.429"高于 mean-shift"；一手正文表明 C2S-Scale 属"7 个低于 mean-shift"之一——条形图名字↔数值映射不可靠，已按正文更正。

## 4 讨论
1. **真实贡献被榜分误述**：CellGemma 价值在"熟悉细胞 × 新扰动"泛化；在新检测/供体/细胞系优势缩到噪声内（P2），且解码器不跨测定迁移。
2. **连"喂相同残差先验的 MLP"都只赢 30/32**：说明其优势部分来自自回归骨干而非纯残差技巧——但差距非"完胜"。
3. **覆盖率混淆是隐性刷分通道**：跨模型综合榜不匹配即失真；已编成硬旗。
4. **简单基线竞争力是警报**：Rhaister 在已见扰动上超 mean-shift，提示大模型未必每档胜过廉价方法。
5. **消融透明**：残差表述、STRING-KG、数据广度/体量分离均有量化——报告本身方法学诚实（这点值得记功）。

## 5 结论
把"谁更强"从厂商综合榜改写成覆盖率感知、基线锚定的裁决：**该面板上绝大多数学习模型尚未稳定超朴素基线；CellGemma 是唯一全 32 超 mean-shift 的泛化模型，其可防守贡献是"熟悉背景 × 新扰动"的泛化，而非整体碾压。** 要钉死 per-model 逐 split 排序需结构化表格抽取；要 matched-random-null 需逐细胞重跑（GPU）。

---

## 可复现
`python vcell_killtest.py`（含 PRIMARY/FIELD/RIVALS）；`selftest` 4/4。主 PDF 全文抽取脚本 `fetch_pdf.py`（pypdf）。
## 参考（核实状态）
1. CellGemma 技术报告（Wang, Mahmoudieh, et al., DeepMind+Penn+Google Research+Michigan, 2026-12-01, 92 页预印本）。**[一手：pypdf 全文已抽取]**
2. CellGemma 模型卡 `google/cellgemma-e4b` (Apache-2.0). **[一手]**
3. *…does not yet outperform simple linear baselines*, Nature Methods 2025；*Zero-shot … limitations of scFMs*, Genome Biology 2025. **[清单核实]**
4. X-Cell (Xaira, CC-BY-NC-SA)、PRnet (Apache-2.0)、OCOO-T (arXiv:2606.12838)。 **[一手仓库]**
