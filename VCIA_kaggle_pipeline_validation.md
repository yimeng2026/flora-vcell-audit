# VCIA 计算路径验证：CellGemma 在 Kaggle GPU 上端到端跑通（2026-12-08）

## 结论
**PIPELINE_OK**。此前 VCIA per-cell matched-null 被判为「外部阻塞（Kaggle GPU 排队）」，本轮定位出三个各自独立的真因并逐一解决，计算路径现已可用。

## 实测（来自 kernel `yimenglaoshi/ria-cellgemma-pipeline-check` version 5 日志，非推测）
| 项 | 值 |
|---|---|
| 加速器 | Tesla T4 15,360 MiB ×2（cuda_available True, devices 2） |
| dtype | bfloat16（自动选择；无 GPU 会话下改为明确 `ABORT_NO_GPU` 退出） |
| 模型加载 | google/cellgemma-e4b，665 个权重分片，**111.0 s** |
| 峰值显存 | [11.44, 8.44] GB（合计 19.9 GB / 上限 30.7 GB，余量充足） |
| 单次生成 | **297.2 s**，输出 7,342 字符 |
| 解析 | up 511 / down 512 基因符号 |
| 重建 | lfc 向量 shape (18,238,)，mean 0.0032 / std 0.0597 |
| top +LFC | ALAS2 0.771, GYPB 0.763, BTG1 0.728, HBZ 0.725 |
| top −LFC | PAICS −0.934, NOLC1 −0.895, HSPD1 −0.858 |
| 总耗时 | **411.1 s / 次会话** |

## 三个真因（逐个定位）
1. **并发批次上限**：`Maximum batch GPU session count of 2 reached`。一个自 12-07 起悬在 QUEUED 的旧冒烟测试 session 占名额；取消（CANCEL_ACKNOWLEDGED）后新会话才被调度。与账号手机验证无关。
2. **`accelerator` 字段对 API 推送的 script 不生效**：设为 P100 的会话实际是 CPU，日志报 `FileNotFoundError: 'nvidia-smi'`；且脚本裸调 nvidia-smi 无 try 包裹，直接杀死内核。
3. **数据集键名假设错误**：`controls_sample.json` 的真实键只有 `['k562','tahoe']`（各 100 细胞），不存在 `'norman'`；`kg_sentences.json` 以基因名为键（19,881 项）。改为运行时探测键名并自选 `DS`。

## 对匹配零检验（G1）的设计含义（重要）
单次生成约 300 s，而 Kaggle 批次会话有时限。若按原计划做 C1/C2/C0 三条件 × 多细胞，例如 20 细胞 × 3 条件 = 60 次生成 ≈ 5 小时，**超出单次会话可行范围**。因此必须改为：
- 缩小 `max_new_tokens`（当前输出 7,342 字符远超所需），只取前 N 个基因；
- 同一会话内复用已加载模型跑完整个小批（如 4–6 细胞 × 3 条件），多次会话累积；
- 模型加载 111 s 为固定成本，小批内只付一次。
预设判废标准不变：**C1 不显著低于 C2 → G1 KILL(null)**；不因跑通而改判据。

## 尚未取得
per-cell 的 C1/C2/C0 数值与匹配零裁决**尚无结果**，本文只记录计算路径可行性与成本标定。

## 完整 stdout
```
name, memory.total [MiB]
Tesla T4, 15360 MiB
Tesla T4, 15360 MiB

cuda_available: True | devices: 2
chosen dtype: torch.bfloat16
model loaded in 111.0s
controls_sample keys (2): ['k562', 'tahoe']
kg_sentences keys (19881): ['A1BG', 'A1CF', 'A2M', 'A2ML1', 'A3GALT2', 'A4GALT', 'A4GNT', 'AAAS', 'AACS', 'AADAC', 'AADACL2', 'AADACL3', 'AADACL4', 'AADAT', 'AAGAB', 'AAK1', 'AAMDC', 'AAMP', 'AANAT', 'AAR2', 'AARD', 'AARS1', 'AARS2', 'AARSD1', 'AASDH']
chosen DS: k562 | per-dataset n_controls: {'k562': 100, 'tahoe': 100}
prompt chars: 14384 | genes: 18238 | nonzero ctrl: 6219
=== VALIDATION RESULT ===
gen seconds: 297.2 | out tokens(chars): 7342
raw head: +GYPB -PSMG1 +TF -PAICS +BLVRB -NOP16 +HBZ -GRSF1 +NENF -NOLC1 +ALAS2 -RPL12 +ASRGL1 -TCP1 +TRAPPC6A -RPL4 +SLC25A37 -RSL1D1 +CMAS -EIF3M +S100A10 -C1QBP +HEMGN -HSPD1 +WSB1 -ENO1 
up/down parsed: 511 / 512
pred expr shape: (18238,) | lfc mean/std: 0.0032 / 0.0597
top +LFC genes: [('ALAS2', 0.771), ('GYPB', 0.763), ('BTG1', 0.728), ('HBZ', 0.725), ('BLVRB', 0.699), ('TRAPPC6A', 0.691), ('TF', 0.683), ('SLC25A37', 0.661), ('ASRGL1', 0.648), ('NENF', 0.631), ('GRN', 0.611), ('PSAP', 0.609)]
top -LFC genes: [('PAICS', -0.934), ('NOLC1', -0.895), ('HSPD1', -0.858), ('C1QBP', -0.858), ('TCP1', -0.844), ('NOP16', -0.809), ('NCL', -0.802), ('RPL12', -0.767)]
peak mem GB: [11.44, 8.44]
total 411.1s
PIPELINE_OK

```
