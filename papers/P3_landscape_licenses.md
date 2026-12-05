# 开源虚拟细胞 / 单细胞基础模型的可核实全景与许可证图（2026-12）

**A Verifiable Landscape and License Map of Open Virtual-Cell & Single-Cell Foundation Models (Dec 2026)**

作者：乔瀚 (yimeng2026)；数据抽取：QwenWork
日期：2026-12-05 ｜ 状态：**Under Suspicion**（清单随上游演化，需定期重拉）
数据来源：CC0 清单 `exports/models.csv`（255 KB，183 模型）+ 各模型官方模型卡/仓库一手核对。

---

## 摘要
虚拟细胞/AI 扰动预测模型激增，但"谁真开源、许可证几何、能否被第三方审计"缺乏一份**可核实、带出处**的地图。本文以机器可读 CC0 清单为底座、对关键模型逐一回官方源核对（模型卡/仓库/许可证），给出**许可证 × 可审计性 × 类别**三维表，并指出审计缺口。所有条目区分"一手核实"与"清单/二手"，可复算、可被推翻。

**关键词**：虚拟细胞；单细胞基础模型；许可证；可复现；开源治理

---

## 1 方法
1. 拉 `MohammadUsman0/single-cell-foundation-models` 的 `exports/models.csv`（CC0，字段含 name/venue/year/category/link_code/link_weights/code_status/…）。
2. 对扰动/虚拟细胞关键模型，回官方源核对许可证与权重可得性（HF raw / GitHub API）。
3. 按"可审计性"分级：`可逐细胞重跑(公开权重+公开评测数据)` / `仅自报聚合` / `受限(非商业/无权重)`。

## 2 全景（节选，许可证为核实重点）
| 模型 | 机构 | 年 | 类别 | 许可证 | 权重 | 可审计性 |
|---|---|---|---|---|---|---|
| **CellGemma E4B** | Google DeepMind | 2026 | 扰动/虚拟细胞 | **Apache-2.0**[一手] | HF `google/cellgemma-e4b` | 可逐细胞重跑 |
| C2S-Scale 27B | Google+Yale | 2025 | 语言-细胞 | 部分开放[二手] | — | 仅自报 |
| **Arc State / cell-eval** | Arc Institute | 2026 (Cell) | 扰动 | 代码**仅限非商业**[一手:cell-eval README] | HF `arcinstitute/*` | 评测可引用，代码勿集成 |
| **scGPT** | U.Toronto (Bo Wang) | 2024 (Nat Methods) | scFM | **MIT**[一手] | 公开 | 可重跑 |
| Geneformer | Broad/Stanford | 2023 (Nature) | scFM | 开放(注意版本条款)[清单] | HF | 可重跑 |
| Tahoe-x1 / Rhaister | Tahoe Therapeutics | 2025/26 | 扰动 | 数据开放、模型偏专有[清单/二手] | Tahoe-100M 数据开放 | 数据可审、模型受限 |
| TxPert / GEARS / Nadig-Replogle / VCC | 多 | 2024–26 | 扰动/数据集 | 各异[清单] | — | 多为自报 |

> 清单规模：**183 模型**，其中"Perturbation Prediction & Virtual Cell / World Models"类 **63 个**；数据集侧 Tahoe-100M、scBaseCount、X-Atlas/Orion、Replogle/Nadig、Parse、Norman、VCC 等为公开评测常用源。

## 3 可审计性分布（关键结论）
- **可逐细胞重跑**（公开权重 + 公开评测数据）：CellGemma、scGPT、Geneformer 等——**这些才是 VCIA 能做真 matched-null 的对象**。
- **仅自报聚合**：多数厂商对比只给 composite（如 CellGemma 0.426 vs TxPert 0.250，二手）→ 当前只能 machine_checked 级审计。
- **受限**：Arc State 代码非商业、部分模型无权重 → 只引用公开数字，不集成（合规红线）。

## 4 领域自陈的"评估缺口"（一手证据）
- Nature Methods 2025：深度学习扰动预测尚未稳定超简单线性基线。
- Genome Biology 2025：零样本评测暴露 scFM 局限。
- Arc Challenge 复盘：指标权重显著改变结论。
→ 这三条共同说明：**赛道缺的是可信第三方评估，不是又一个模型**——正是本文与 VCIA 的落点。

## 5 局限
- 清单为社区维护、随时间演化；许可证以官方源为准，本文逐条标注核实状态。
- "可审计性"是当下快照；新权重/新评测会改变分级。
- 部分 composite 来自二手转述，已显式标注，不作独立结论。

## 6 结论
给出一张**带出处、区分一手/二手、按可审计性分级**的开源虚拟细胞模型地图；结论是：真正能被独立逐细胞审计的模型是少数（CellGemma/scGPT/Geneformer 等），而**审计位本身**是当前最稀缺、最可防守的公共品。

---

## 数据与复现
`exports/models.csv`（CC0）+ 各官方模型卡 raw。本生态 `flora-vcell-audit/LANDSCAPE.md` 为工作版。
## 参考
1. `MohammadUsman0/single-cell-foundation-models` (CC0). **[一手：CSV 已拉]**
2. CellGemma model card (Apache-2.0). **[一手]**
3. Arc cell-eval README (non-commercial code). **[一手]**
4. scGPT Nature Methods 2024 (MIT). **[一手]**
5. Nature Methods 2025 / Genome Biology 2025 baseline-skepticism papers. **[清单核实]**
