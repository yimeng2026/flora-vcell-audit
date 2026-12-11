# VCIA G1 匹配零检验：CellGemma 是否知道"敲的是哪个基因"

**日期** 2026-12-08 ｜ **执行** Kaggle `yimenglaoshi/ria-cellgemma-g1-kill-test` version 2（GPU T4×2）
**判定** G1 PASS（初步，见"脆弱性"） ｜ **证据档** numerically_reproduced（实测数值 + 本审计补算 CI/p）

## 一、设计（判据先于结果固定）
`controls_sample.json` 只有对照细胞（键仅 `k562`/`tahoe`，各 100 细胞），**没有敲低的真实表达谱**，
故无法做"预测 vs 实测"的精度检验。改为检验**基因特异性**——这是"基础模型理解扰动"这一宣称的最低必要条件：

- **C1**：提示"Gene knockdown: X"，取模型对 **X 自身**的预测 lfc
- **C2（匹配零）**：提示"Gene knockdown: Y"，Y 为与 X 在对照表达同一分位档随机匹配的另一基因，
  仍取 **X 的**预测 lfc —— 若模型只知道"有个基因被敲了"而不知道是哪个，C1≈C2
- **C0（无操作零）**：中性无扰动指令，取 X 的 lfc

预设判废：**C1 不显著低于 C2 → G1 KILL(null)**。

## 二、实测（n=6 靶点 × 3 条件 = 18 次生成，全部完成）
| X | 匹配 Y | C1 | C2 | C0 | Δ(C1−C2) | X∈down(C1) | X∈down(C2) |
|---|---|---|---|---|---|---|---|
| MYC | PRKAR2B | -0.1427 | -0.1382 | -0.1382 | -0.0045 | 1 | 0 |
| GATA1 | BTBD3 | +0.0227 | +0.0227 | +0.0227 | +0.0000 | 0 | 0 |
| NPM1 | PIH1D1 | -0.5312 | -0.2429 | -0.1856 | -0.2883 | 1 | 1 |
| RPL12 | DNAJA1 | -0.4376 | -0.0833 | -0.1287 | -0.3543 | 1 | 0 |
| PAICS | H2AZ2 | -0.5843 | -0.1288 | -0.1538 | -0.4555 | 1 | 1 |
| HSPD1 | HSPA9 | -0.4972 | -0.2197 | -0.2243 | -0.2775 | 1 | 0 |

- mean C1 = **-0.3617** ｜ mean C2 = -0.1317 ｜ mean C0 = -0.1346
- **Δ(C1−C2) = -0.2300，95%CI [-0.3642, -0.0951]**（bootstrap 20,000 次）
- sign-flip 置换检验单侧 **p = 0.0319**（n=6 时最小可达 p = 0.0156）
- 离散指标：靶点被模型列入下调清单的比例 **C1 5/6 vs C2 2/6 vs C0 2/6**

计算成本标定（供后续设计）：模型加载 110.6s；单次生成 ~86–92s（max_new_tokens=512）；
单次会话 18 次生成总计 ~33 分钟；峰值显存两张 T4 各 15.4GB 内可容。

## 三、结论的强度与脆弱性（如实）
**支持方向**：4 个靶点（NPM1、RPL12、PAICS、HSPD1）呈现清晰基因特异性，Δ 在 −0.28 ~ −0.46，
且 C1 的 in_down 达 5/6 而 C2 仅 2/6 —— 方向一致、离散指标独立佐证。

**但判定很脆弱，三条理由**：
1. **n=6 太小**：p=0.0319 已接近该样本量下可达下限 0.0156，CI 宽达 0.27；再多一个反向靶点即可能翻为不显著。
2. **MYC 几乎为零**（Δ=-0.0045）：K562 中 MYC 敲低是经典强响应，此处模型未表现出靶点特异性。
3. **GATA1 三条件数值完全相同**（+0.0227/+0.0227/+0.0227）：输出对该提示完全不敏感，属异常，
   可能是生成未纳入扰动句或解码器重建把差异抹平；此异常未查明前，PASS 不应视为稳健。

**故本审计给出的裁决是：G1 PASS（初步，n=6，含 2/6 靶点失效与 1 例输出不敏感异常），
不是 G1 CONFIRMED。** 翻案条件（预设）：把靶点扩到 n≥20 后 Δ 的 CI 上界回到 0 以上，
或查明 GATA1 异常源于流程缺陷并使特异性普遍下降 → 立即改判 KILL(null)。

## 四、过程诚实记录
GPU 任务本身跑完全部 18 次生成并打印了逐靶点数值，但 kernel 最后一行聚合代码有笔误
（`float(数组)` 触发 TypeError），故 Kaggle 侧终态为 ERROR。判定由本审计用**同一批实测数值**
在本地补算（`g1_verdict.py`），未重跑 GPU，未改动任何观测值。

## 五、复现
- kernel：`yimenglaoshi/ria-cellgemma-g1-kill-test`（version 2 日志 stdout 为原始数值来源）
- 本地补算：`g1_verdict.py` → `VCIA_G1_killtest_results.json`
- 随机种子：SEED=20261208（靶点匹配与生成采样）、bootstrap 20261208、置换 20261209


---

## Update 2026-12-11 — G1 n=20 COMPLETE (Kaggle T4) → KILL(null)

Kernel `yimenglaoshi/ria-cellgemma-g1-kill-test` (id 150395254) = COMPLETE; real `google/cellgemma-e4b` (665 shards, 109.3 s); 58.7 min; not truncated.
- delta(C1-C2) = **-0.030**, 95% CI **[-0.084, +0.008]** (upper crosses 0), one-sided **p=0.249**, n_valid=20, n_identical=0.
- Prereg (CI upper>=0 AND p>0.05) => **G1 KILL(null)**.
- This is the largest sample after n=6 (“PASS but fragile”) and G1b n=14 (KILL(null), p=0.058); all three trend to null => VCIA G1 stays `machine_checked`, **not** `numerically_reproduced`.
- Artifacts: `data/g1_n20_rows.jsonl`, `data/g1_n20_verdict.json`. Registered as `NR-2026-vcia-g1-null` (garden-null-registry PR #2).
