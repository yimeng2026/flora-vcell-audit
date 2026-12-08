import numpy as np, io, json, re

txt = io.open(r"C:\Users\一梦\AppData\Local\Temp\qwenwork\g1_stdout.txt", encoding="utf-8").read()
rows = []
pat = re.compile(r"\[\d+/6\] X=(\S+) Y=(\S+) (C\d) lfc_target=([+-]?\d+\.\d+) down=(\d+) up=(\d+) in_down=(\d) in_up=(\d) (\d+)s")
for m in pat.finditer(txt):
    X, Y, cond, lf, nd, nu, idw, iu, sec = m.groups()
    key = (X, Y)
    r = next((z for z in rows if (z["X"], z["Y"]) == key), None)
    if r is None:
        r = {"X": X, "Y": Y}; rows.append(r)
    r[cond] = float(lf); r["in_down_" + cond] = int(idw); r["n_down_" + cond] = int(nd); r["sec_" + cond] = int(sec)
print("解析靶点:", len(rows), [r["X"] for r in rows])

c1 = np.array([r["C1"] for r in rows]); c2 = np.array([r["C2"] for r in rows])
c0 = np.array([r["C0"] for r in rows])
d = c1 - c2
obs = float(d.mean())
bs = np.random.default_rng(20261208)
boot = np.array([bs.choice(d, len(d), replace=True).mean() for _ in range(20000)])
ci = [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))]
pr = np.random.default_rng(20261209)
signs = np.array([float(((pr.integers(0, 2, len(d)) * 2 - 1) * d).mean()) for _ in range(20000)])
p = float((np.sum(signs <= obs) + 1) / (len(signs) + 1))
idw1 = sum(r["in_down_C1"] for r in rows); idw2 = sum(r["in_down_C2"] for r in rows)
idw0 = sum(r["in_down_C0"] for r in rows)
exact_min_p = 1.0 / 2 ** len(d)

print("\n=== G1 配对判定（n=%d 靶点，Kaggle version 2 实测数据）===" % len(rows))
print("mean C1=%+.4f | mean C2=%+.4f | mean C0=%+.4f" % (c1.mean(), c2.mean(), c0.mean()))
print("delta(C1-C2) mean=%+.4f  95%%CI=[%+.4f,%+.4f]" % (obs, ci[0], ci[1]))
print("sign-flip permutation p (one-sided, C1<C2) = %.4f  [n=6 时最小可达 p=%.4f]" % (p, exact_min_p))
print("靶点被列为 DOWN 的比例: C1 %d/%d | C2 %d/%d | C0 %d/%d" % (idw1, len(rows), idw2, len(rows), idw0, len(rows)))
for r in rows:
    print("   %-6s vs %-8s C1=%+.4f C2=%+.4f C0=%+.4f  d=%+.4f  in_down C1=%d C2=%d" % (
        r["X"], r["Y"], r["C1"], r["C2"], r["C0"], r["C1"] - r["C2"], r["in_down_C1"], r["in_down_C2"]))

anom = [r["X"] for r in rows if r["C1"] == r["C2"] == r["C0"]]
print("\n三条件数值完全相同的异常靶点（输出对提示词不敏感）:", anom)

verdict = ("G1 PASS" if (ci[1] < 0 and p < 0.05) else
           ("G1 KILL(null)" if (ci[0] > 0 or p > 0.05) else "INSUFFICIENT"))
print("\nVERDICT:", verdict)

res = {"n_targets": len(rows), "rows": rows, "mean": {"C1": float(c1.mean()), "C2": float(c2.mean()), "C0": float(c0.mean())},
       "delta_mean": obs, "ci95": ci, "perm_p": p, "min_attainable_p": exact_min_p,
       "in_down": {"C1": idw1, "C2": idw2, "C0": idw0}, "anomaly_flat_targets": anom,
       "verdict": verdict, "source": "kaggle yimenglaoshi/ria-cellgemma-g1-kill-test version 2 stdout",
       "note": "GPU 任务已完成全部 18 次生成；原 kernel 仅在聚合行因 float(数组) 抛错，判定由本审计用同一批实测数值本地补算"}
json.dump(res, io.open(r"D:\Synthesis\vcell\VCIA_G1_killtest_results.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("[written] VCIA_G1_killtest_results.json")
