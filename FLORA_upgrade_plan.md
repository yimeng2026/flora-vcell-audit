# FLORA 升级设计：从"外挂引擎的生化 bet"→"虚拟细胞可证伪审计台 (VCIA)"

## 0. 一句话
不跟 Google/Arc/Tahoe 拼更大的细胞模型（数据/算力追不上，且那是我们判过的越界）。
**FLORA 的原始命题——"语言先验引导 + 匹配随机零模型证明真注入信息"——在 CellGemma 这类模型上第一次有了真实、开源、可审计的用武之地。把 FLORA 从"设想"升级为"审计这些前沿引擎的台子"。**

## 1. 复用的现成资产（几乎零新框架）
| 现成件 | 在 VCIA 里的角色 |
|---|---|
| `vcell_killtest.py`（本轮） | 统一裁决引擎：超基线 / 符号一致 / 预注册 KILL / 指标权重敏感性 / 证据封顶 |
| SFRA `matched random null + 置换 + BH + 基率 PPV` | 升级到"逐细胞置换"（拉公开 checkpoint 后） |
| CTIA `base-rate-aware PPV / NRR` | 把"能不能用"量化到复核预算（虚拟细胞进药审/器械的刚需） |
| evidence-schema 五级 + registry 脊柱 | 每个引擎一条 `cleared/breakpoint` 记录，单一事实源 |
| SID R4–R8 | 条件图 / 双通道 / 自我否证 / 六件套 / 证据溯源 |
| FLORA lineage 脊柱 | 引擎调用 provenance（模型 ID+commit+prompt 模板哈希） |

## 2. 架构（引擎外挂 + 审计内核）
```
L0 契约层（FLORA 已有）：engine adapter interface + provenance + kill-test schema
L1 引擎适配层（新）：
    - cellgemma_adapter   ← HF google/cellgemma-e4b (Apache-2.0)   署名+NOTICE，不复制权重
    - scgpt_adapter       ← MIT
    - geneformer_adapter  ← 开放
    - state / tahoex1 / txpert / gears  ← 只引用其公开数字（Arc State 代码"仅限非商业"→ 不集成，规避许可证污染）
L2 审计内核：vcell_killtest（published-aggregates）→ 逐细胞 matched-null（需 GPU）
L3 输出：breakpoints.json + 每引擎"超额信号/失效轴/权重敏感性/PPV@π"报告 + registry 登记
```

## 3. 三级证据阶梯（诚实，不跳级）
1. **machine_checked（现在就能交付）**：用各家**官方公布的留出指标**跑 kill-test（本轮已实现，CellGemma=SURVIVES 封顶于此）。
2. **numerically_reproduced（需 GPU/Colab，外部动作）**：拉 `google/cellgemma-e4b` 等公开权重，在 Tahoe/Norman/Replogle 公开数据上**逐细胞重跑**，做真正的 matched-random-null + 置换 + 跨指标权重敏感性——复现或推翻各家自报榜。
3. **externally_validated（需同行/前瞻）**：与独立实验室 wet-bench（如 CAR-T/GPNMB 类）盲对照；本生态**永不自动跳到此级**。

## 4. 超车逻辑（为什么这把椅子是我们的）
- 领域自己的证据（Nature Methods 2025"打不过线性基线"、Arc Challenge"指标权重改变结论"、CellGemma 自认"最难档只适合排优先级"）说明：**大家缺的不是模型，是可信的第三方判别力/失效边界审计**。
- 我们这几天恰好把这台审计机建好了（CTIA/SFRA/SID），迁移到细胞域是**最低成本、最高差异化**的一步。
- 护城河 = 标准位 + 敢否证头部模型 + 监管刚需，**不是 GPU**。

## 5. 合规红线（必须守）
- Apache 2.0：可商用二次开发，但**保留 LICENSE/NOTICE/署名**；调用公开权重 ≠ 把权重扒进我们仓。
- Arc State 代码"仅限非商业"→ **只当评测对象引用公开数字，不集成其受限代码**。
- 绝不"抄袭冒充原创"——那正是 VCIA 要审计的造假形态，自打脸。

## 6. 落地顺序（全面推进，但每步可核）
1. ✅ 全景 + 许可证表（`LANDSCAPE.md`）
1b. ✅ 一手数据审计（官方模型卡 32 splits）：CellGemma **SURVIVES_WITH_FRAGILE**（点估计 32/32 超基线，统计稳健 24/32，8/32 噪声内），封顶 machine_checked；对手仅 composite → NOT-AUDITABLE
2. ✅ published-aggregates kill-test（`vcell_killtest.py`，已跑，CellGemma SURVIVES/machine_checked）
3. ⏭ 建独立仓 `flora-vcell-audit`（或 FLORA 新分支）：把上述三件 + engine adapter 接口 + registry 条目 + Apache NOTICE 模板 + 六件套 README 落进去（新建仓已获授权，走 PR 不擅改 FLORA main）
4. ⏭ numerically_reproduced：在 Colab/有 GPU 机器拉 cellgemma/scgpt 逐细胞重跑（**需你给 GPU 环境或授权云**，本机无 CUDA）
5. ⏭ 把"指标权重敏感性"接进 evidence-schema CI，防任何引擎靠换榜规则刷分

## 7. 待你拍板
- **建 `flora-vcell-audit` 仓并推上面 3 件**？（新建仓你已授权；我不擅自动 FLORA main）
- **numerically_reproduced 那步**要不要我写 Colab-ready 重跑脚本（真跑需你提供 GPU/云额度）？
- 是否接受"FLORA 定位为审计台而非又一个细胞模型"这个方向？（若你坚持要 FLORA 本身成为预测模型，那是与 Google/Arc 正面拼数据，我必须提醒：以现有算力/数据大概率打不过，且会重蹈"堆规模冒充进展"。）
