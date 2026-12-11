# VCIA - Virtual-Cell Integrity Audit (FLORA upgrade arm)

Falsifiable, third-party audit of virtual-cell / perturbation-response models
(CellGemma, Arc State, scGPT, Geneformer, TxPert, GEARS, Tahoe-x1, C2S-Scale)
using the ecosystem's existing machinery: matched-random-null + base-rate-aware PPV
+ pre-registered KILL + metric-weight sensitivity + five-level evidence ceiling.

**This is NOT a clone of any frontier model.** It builds ON Apache-2.0 / MIT open models
(attribution in NOTICE) and occupies the seat none of them hold: independent, reproducible
adjudication of how much real signal each model injects beyond the mean-shift / linear baseline.

## Layout
- `LANDSCAPE.md` - verified model+license landscape (2026-12-05) and the field's own baseline-skepticism evidence
- `FLORA_upgrade_plan.md` - architecture, 3-tier evidence ladder, compliance red lines, roadmap
- `vcell_killtest.py` - zero-dep audit harness (run: `python vcell_killtest.py`; `... selftest`)
- `vcell_audit_results.json` - current verdicts (CellGemma=SURVIVES/machine_checked; rivals self-report-only=NOT-AUDITABLE)

## Status
Under Suspicion. Verdicts are from PUBLISHED held-out metrics (ceiling = machine_checked).
numerically_reproduced requires re-running public checkpoints on GPU/Colab (see plan step 4).

## 🔗 关联项目（千界花园）

| 项目 | 关系 |
|---|---|
| [garden-null-registry](https://github.com/yimeng2026/garden-null-registry) | NR-2026-vcia-g1-null 登记 |
| [evidence-schema](https://github.com/yimeng2026/evidence-schema) | 预注册判据 docs/32-vcia-g1-killtest |
| [garden-audit-live](https://github.com/yimeng2026/garden-audit-live) | 文献主张审计姊妹线 |

**完整目录**：[garden-index](https://github.com/yimeng2026/garden-index)

---

**跨线连接层**：[映射表](https://github.com/yimeng2026/garden-crosswalk) · [领域模板](https://github.com/yimeng2026/garden-templates) · [端到端演示](https://github.com/yimeng2026/garden-demo) · [总索引](https://github.com/yimeng2026/garden-index)
