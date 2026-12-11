# VCIA G1 — 证据汇总（三次运行，收敛到 null）

> 结论先行：**G1 维持 KILL(null)。** CellGemma 的敲降预测方向在预注册判据下**不**显著优于匹配零模型；VCIA G1 维持 `machine_checked`，**不**升级 `numerically_reproduced`。三次样本量递增、判定一致收敛，证据链闭合。**不再追加 split**：预注册 n 已到，事后加样本即 p-hacking。

| 运行 | n（有效） | delta (C1−C2) | 95% CI | 单侧 p | 预注册判定 | 备注 |
|---|---|---|---|---|---|---|
| G1（首轮） | 6 | −0.230 | [−0.364, −0.095] | 0.032 | **PASS（但脆弱）** | MYC≈0、GATA1 方向不一致 → 拒写 CONFIRMED；样本不足预注册下限（<15 须判 INSUFFICIENT） |
| G1b | 14 | −0.049 | [−0.099, −0.006] | 0.058 | **KILL(null)** | 修正"informative 闸门"bug（kernel 自报 informative=1.0，修正后=0.429）；p 恰好越线 |
| G1（n=20 完整） | 20 | **−0.030** | **[−0.084, +0.008]** | **0.249** | **KILL(null)** | Kaggle T4 批量 COMPLETE，真模型（665 分片，109.3 s），58.7 min，未截断 |

## 为什么是 null 而不是"效应被低估"
1. **CI 随 n 增大而收窄、点估计向 0 收缩**（−0.230 → −0.049 → −0.030）：小样本的"显著"是方差假象，不是被低估的真效应。
2. **方向不一致**：n=6 时 MYC 的 C1≈0、GATA1 与整体方向相反——若模型真"知道"敲的是哪个基因，不应出现这种模式。
3. **判据是预注册的**（evidence-schema `docs/32-vcia-g1-killtest.md`）：CI 上界 ≥0 且 p>0.05 ⇒ KILL。n=20 的 CI 上界 +0.008 明确越线。

## 数据/可复现锚点
- n=6：`VCIA_G1_killtest_results.json`（flora-vcell-audit main）
- n=14：`data/VCIA_G1b_results.json` + `data/g1b_rows.jsonl`（含闸门 bug 修正记录）
- n=20：`data/g1_n20_rows.jsonl` + `data/g1_n20_verdict.json`（PR #6）；kernel `yimenglaoshi/ria-cellgemma-g1-kill-test`（id 150395254）
- 登记：`garden-null-registry/records/NR-2026-vcia-g1-null.json`（PR #2，sha256 锚定）

## 对外表述纪律
任何"CellGemma 能预测单基因敲降效应"的主张，须引用本表并写明：**预注册 kill-test 未通过（KILL null），n=20，p=0.249**；不得只引 n=6 的 p=0.032。
