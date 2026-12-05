# 虚拟细胞模型全景（实测·2026-12-05）+ 我们该占的那一层

> 数据来自 web 实查（arXiv/CrossRef/HF/官方发布/综述清单），非记忆。
> 关键前提：**CellGemma 等是 Apache 2.0 / MIT 开源**——合法做法是"在其上做二次开发 + 保留署名"，不是"抄袭冒充原创"。后者正是本生态判了这么多轮的反模式，且会毁掉唯一信任状。

## 1. 直接同类（虚拟细胞 / 扰动响应预测）

| 模型 | 机构 | 年份 | 是什么 | 许可证 | 权重/代码 |
|---|---|---|---|---|---|
| **CellGemma (E4B)** | Google DeepMind | 2026-12 | Gemma4 底座，细胞写成"基因句子"，预测相对 mean-shift 基线的**残差 DEG**，+ExpressionDecoder 还原连续表达；5.64 亿细胞态、12 数据集、>5000 亿 token；32 项留出全超均值基线（Pearson Δ 回收 48.9% vs 基线 32.7%）；CAR-T/GPNMB 湿实验验证（June/Baker） | **Apache 2.0** | HF `google/cellgemma-e4b`，Space/Colab/AIStudio |
| **C2S-Scale 27B** | Google+Yale | 2025-10 | Cell2Sentence 路线第一代，27B | 部分开放 | 论文/模型 |
| **State (SE/ST)** | Arc Institute | 2026 (Cell) | 1.67 亿细胞训练；集合级 Transformer，跨细胞环境泛化；配 Cell-Eval | **代码开源但"仅限非商业"** | HF `arcinstitute/*`，Zenodo DOI |
| **Tahoe-x1 / Rhaister** | Tahoe Therapeutics | 2025/2026 | 3B 扰动预训练 / 后续模型；Tahoe-100M 数据集开源 | 数据开放、模型偏专有 | HF dataset `tahoebio/Tahoe-100M` |
| **scGPT** | U. Toronto (Bo Wang) | 2024 (Nat Methods) | 通用 sc 基础模型，含扰动预测头 | **MIT** | 代码+权重开放 |
| **Geneformer** | Broad/Stanford | 2023 (Nature) | 序数 token 的 sc 基础模型 | 开放（注意版本条款） | HF |
| **TxPert / GEARS / Tahoe-100M / X-Atlas(Orion)** | 多 | 2024–26 | 药物扰动 / 遗传扰动 / 数据集 | 各异 | — |

> 全景清单（183 模型、63 个扰动/虚拟细胞、CC0 可自由用）：`github.com/MohammadUsman0/single-cell-foundation-models`。

## 2. 这个领域自己的"诚实证据"（这才是超车入口）
- **Nature Methods 2025**：《Deep-learning-based gene perturbation effect prediction does not yet outperform simple linear baselines》——花哨模型常打不过线性基线。
- **Genome Biology 2025**：《Zero-shot evaluation reveals limitations of single-cell foundation models》。
- **CellGemma 自己**就把 **mean-shift 基线**当唯一及格线，且**最难泛化档（未见扰动/跨研究）只有 0.28–0.56**——官方自己承认"适合排优先级、看方向，不适合当唯一依据"。
- **Arc 2025 Challenge 复盘**：纯 AI 方法并非在所有指标稳定超朴素基线，**指标权重显著改变结论**。

→ **结论：这个赛道人人都在"造更大的模型"，但没人坐稳"可证伪地审计这些模型到底比基线多注入了多少真信息"这把椅子。** 而这恰恰是我们这几天刚建好的能力——CTIA（基率感知 PPV、匹配随机零模型、预注册 KILL）、SFRA（GRIM 法证 + 双通道 + 自我否证）、SID R4–R8。

## 3. 我们该占的层（合法、差异化、复用自家资产）
**VCIA = Virtual-Cell Integrity Audit**：不做第 N 个细胞大模型（打不过 Google/Arc/Tahoe 的数据与算力），而是做**"虚拟细胞模型的可证伪审计台"**——
- 把 CellGemma / State / scGPT / GEARS / TxPert 当**被测引擎**（HF 公开权重，Apache/MIT，署名调用，不复制权重进我们仓）；
- 用我们现成的判据统一过：**匹配随机零模型 + mean-shift/线性强制基线 + 置换检验 + BH + 基率感知 PPV + 预注册 KILL + 跨指标权重敏感性**；
- 输出：每个模型"相对基线的真实超额信号 / 在哪些泛化轴上塌 / 换指标权重结论是否翻转"——**把"谁更强"从各家自报的排行榜，变成第三方独立可复算的裁决**；
- 这正是 FLORA 最初命题（语言先验引导 + 匹配随机零证明真注入信息）的**细胞版落地**，且天然接 evidence-schema 五级 + registry 脊柱。

## 4. 超车为什么成立（不粉饰）
- **算力/数据我们追不上**，别硬追（那才是自欺）。
- **审计位稀缺且护城河深**：需要的是方法学纪律 + 敢否证头部模型，不是 GPU。我们的 CTIA/SFRA 已是现成机器，迁移成本最低。
- **监管/循证刚需**：虚拟细胞要进药审/器械，第一需求是"第三方判别力与失效边界评估"——正是 RIA/INSPECT-SR 那条线，我们已在做。
- **合规**：Apache 2.0 允许商用二次开发（保留 NOTICE）；Arc State 代码"仅限非商业"→ 我们只把它当**评测对象**引用其公开数字，不集成其受限代码，避开许可证污染。

## 6. 一手数据审计结论（2026-12-05，来自官方模型卡，非新闻）
拉 `google/cellgemma-e4b` 模型卡（Apache-2.0）的 **32 个留出 split**（Pearson Δ ± SE）跑 `vcell_killtest.py`：
- **点估计：32/32 全部超 mean-shift 基线**（与官方"32 项全超"一致）。
- **统计分层（± 当 SE，z=超额/合并SE，预注册 z≥1.96 为稳健）：24/32 稳健、8/32 落在 ~2 SE 噪声内**：
  Dong 全部 4 档（±0.06–0.11，z=0.35–1.41）、Norman/One Gene Seen(z=1.06)、Norman/Both Genes Unseen(z=1.2)、L1000/Unseen Cell Line(z=1.41)、Parse/Unseen Donor(z=1.79)。
- **裁决：`SURVIVES_WITH_FRAGILE`，证据封顶 `machine_checked`**（作者自报聚合 + 我方统计再处理；± 若实为 95%CI/SD 则 z 变，需逐细胞重跑确认）。
- **诚实表述应改为**："32/32 点估计超基线，其中 24/32 统计稳健"——而非无保留的"全部超基线"。
- **对手（TxPert/GEARS/scGPT/STATE/Tx1-3B/C2S-Scale）不在模型卡表内**，仅 composite → `NOT-AUDITABLE`；要逐轴审需报告 PDF（15MB）或各家 repo。
- CC0 全景清单实拉 `exports/models.csv`（255KB，183 模型）作结构化底座。

## 5. 明确不做
- 不把别人权重/代码扒进仓冒充原创（=抹除/偷换，且违反 Arc 非商业条款）。
- 不宣称"我们造了个更强的虚拟细胞模型"——那是我们判过的越界。
- 不批量开复制仓刷数量。
