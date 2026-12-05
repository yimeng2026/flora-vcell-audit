# VCIA：面向虚拟细胞扰动响应模型的可证伪第三方审计框架

**Virtual-Cell Integrity Audit (VCIA): A Falsifiable Third-Party Audit Framework for Perturbation-Response Foundation Models**

作者：乔瀚 (yimeng2026)；方法学与实现：QwenWork 协助
单位：个人研究生态（TOE-SYLVA / evidence-schema / flora-vcell-audit）
日期：2026-12-05
状态：**Under Suspicion**（框架本身可被反驳；每条判据附"必然失败句"）
证据档：**machine_checked**（本框架代码可复算；不含逐细胞重跑，故未达 numerically_reproduced）

---

## 摘要
虚拟细胞（AI Virtual Cell, AIVC）模型正快速涌现（CellGemma、Arc State、scGPT、Tahoe-x1、C2S-Scale 等），但领域自身的证据显示**多数模型未必稳定超过朴素基线**，且**评测指标权重会显著改变结论**。本框架不训练新模型，而是提供一个**独立、可复算、预注册**的第三方审计台：把任意 AIVC 模型当作被测引擎，用 (i) 强制基线（mean-shift / 线性）、(ii) 匹配随机零模型、(iii) 置换检验 + Benjamini–Hochberg、(iv) 基率感知精确率(PPV/NRR)、(v) 预注册整数 KILL、(vi) 指标权重与不确定度敏感性，统一裁决"该模型相对基线到底注入了多少真信号、在哪些泛化轴上塌、换榜规则结论是否翻转"。框架**构建于 Apache-2.0/MIT 开源模型之上、仅署名引用、不复制权重或受限代码**，从而在合规前提下占据领域稀缺的"可信审计"位。我们以 CellGemma 官方模型卡的一手数据演示（见姊妹篇）。

**关键词**：虚拟细胞；扰动响应预测；可证伪；匹配随机零模型；基率感知；预注册；证据分级；开源合规

---

## 1 引言
### 1.1 问题
AIVC 赛道的默认叙事是"造更大的模型"。但三组一手证据表明真正的缺口是**可信评估**：
- *Nature Methods* 2025：《Deep-learning-based gene perturbation effect prediction does not yet outperform simple linear baselines》。
- *Genome Biology* 2025：《Zero-shot evaluation reveals limitations of single-cell foundation models》。
- Arc Institute 2025 Virtual Cell Challenge 复盘：纯 AI 方法并非在所有指标稳定超朴素基线，**指标权重显著影响结论**。

→ 缺的不是模型，是**第三方独立、可复算、防刷分的判别力/失效边界审计**。

### 1.2 贡献
1. 一套把上述缺口变成**可执行判据**的框架（代码 `vcell_killtest.py`，零依赖）。
2. 一个**合规定位**：站在开源模型肩上做审计，而非复制/冒充（规避 Arc State"仅限非商业"等许可证污染）。
3. 一条**证据阶梯**，明确每级需要什么才算闭合，禁止跳级。

### 1.3 边界（先声明）
本框架**不宣称**任何模型"被证明有效/无效"到外部验证级；它只把"作者自报聚合"升级为"独立统计再处理"，并如实封顶。

---

## 2 方法
### 2.1 最小判定单元 (P, D, o, m)
每条被审主张 = 谓词 P（"模型 M 在 split S 上超基线"）、域 D（数据集/泛化轴）、观测量 o（留出指标）、方法 m（判据）。**采纳判据**：写不出一句"必然失败句"的主张不进 Metric 档。

### 2.2 判据集（预注册，整数 KILL）
| 判据 | 定义 | 必然失败句 |
|---|---|---|
| C1 强制基线 | 模型指标须 > mean-shift/线性基线 | "去掉基线对照仍能'超'" → 不成立 |
| C2 匹配随机零模型 | 层内置换标签得零分布 | "真信号≤零分布" → 判无信号 |
| C3 不确定度分层 | z = 超额 / 合并SE；z≥1.96 记稳健 | "超额落在 ~2SE 内" → 记 FRAGILE |
| C4 指标权重敏感性 | 仅取最难轴重算排序 | "换权重结论翻转" → 标注不可靠 |
| C5 基率感知 PPV | 按目标场景 π 换算 PPV/NRR | "低基率下 PPV 逼近随机" → 不可独立分诊 |
| C6 整数 KILL | hard 轴超额≤0 → NO-SIGNAL；无逐轴数据 → NOT-AUDITABLE | 预先写死，不许事后挪 |

### 2.3 证据阶梯（禁跳级）
`generated → machine_checked（自报聚合+我方统计再处理）→ numerically_reproduced（拉公开 checkpoint 逐细胞重跑 matched-null）→ externally_validated（独立湿实验/前瞻盲对照）`。
**machine_checked 永不自动跳 externally_validated。**

### 2.4 合规与溯源
- 被测模型仅以**公开权重/公开数字**为对象；Apache-2.0/MIT 允许署名二次开发；受限代码（如 Arc State 非商业）**不集成**，只引用其公开数字。
- 每次引擎调用记 provenance（模型 ID + commit + prompt 模板哈希），复用 FLORA lineage 脊柱。

### 2.5 实现
`vcell_killtest.py`：stdlib-only；输入各家公布的 per-split 指标(含 ±)；输出 `kill`、稳健/噪声内 split 计数、`evidence_ceiling`。自检含"合成负信号→NO-SIGNAL""仅 composite→NOT-AUDITABLE"两断言。

---

## 3 结果（框架可运行性）
- 自检 3/3 通过，`exit=0`。
- 对 CellGemma 一手 32-split 数据：框架给出 `SURVIVES_WITH_FRAGILE`、`machine_checked`（详见姊妹篇）。
- 对仅有 composite 的对手：正确判 `NOT-AUDITABLE`（拒绝给自报榜盖章）。

## 4 讨论与局限
- **± 语义假设**：卡片"±"当作 SE；若为 95%CI/SD，z 变 → 需逐细胞重跑确认（这正是封顶 machine_checked 的理由）。
- 框架价值在**方法可复用**，不在某模型结论；任何"全超基线"叙事都应被 C3/C4 拆成"点估计 vs 统计稳健"。
- 撤稿/自报指标只是 problematic 的代理；非普适定律。

## 5 结论
VCIA 把"谁更强"从各家自报排行榜，变成第三方独立可复算、防刷分、合规的裁决。它不造更大的细胞模型，而是占住所有细胞模型都需要、却无人坐稳的**可信审计位**。

---

## 可复现
```
python vcell_killtest.py          # 审计已登记引擎
python vcell_killtest.py selftest # 自检（必须能抓出无信号/不可审）
```
仓库：https://github.com/yimeng2026/flora-vcell-audit （Apache-2.0；NOTICE 列第三方归属）

## 参考文献（标注核实状态）
1. CellGemma model card, `google/cellgemma-e4b`, Apache-2.0, Google DeepMind, 2026-12. **[一手核实：HF raw]**
2. *Deep-learning-based gene perturbation effect prediction does not yet outperform simple linear baselines*, Nature Methods, 2025. **[清单核实]**
3. *Zero-shot evaluation reveals limitations of single-cell foundation models*, Genome Biology, 2025. **[清单]**
4. Arc Institute, *State / cell-eval*, Cell 2026. **[一手：cell-eval README 已拉]**
5. scGPT, Nature Methods 2024, MIT. **[一手：模型卡/镜像]**
6. 全景清单 `MohammadUsman0/single-cell-foundation-models` (CC0, 183 模型). **[一手：exports/models.csv 已拉]**
