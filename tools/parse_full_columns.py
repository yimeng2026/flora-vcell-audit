import pdfplumber, json, re, statistics as st

LEARNED=["CG","TxPert","GEARS","scGPT","Tx1-3B","SE600M","Rhaister","MLP","C2S"]  # idx 0..8
def is_num(t):
    t=t.strip().replace("−","-"); t=re.sub(r"[*]+$","",t); t=re.sub(r"(ns)$","",t).strip()
    if t.startswith("±") or t in ("","·","–","-"): return None
    try: return float(t)
    except: return None
def cluster_centers(xs, gap=14):
    xs=sorted(xs)
    if not xs: return []
    cl=[[xs[0]]]
    for x in xs[1:]:
        if x-cl[-1][-1]<=gap: cl[-1].append(x)
        else: cl.append([x])
    return [st.mean(c) for c in cl]

def parse_page(pdf, pg, centers):
    page=pdf.pages[pg-1]; rows={}
    for w in page.extract_words():
        v=is_num(w["text"])
        if v is None: continue
        rows.setdefault(round(w["top"]/3),[]).append(((w["x0"]+w["x1"])/2, v))
    out=[]
    for key in sorted(rows):
        cells=rows[key]
        if len(cells)<4: continue
        vals=[None]*len(centers)
        for xc,v in cells:
            ci=min(range(len(centers)), key=lambda i:abs(centers[i]-xc))
            if vals[ci] is None: vals[ci]=v
        out.append(vals)
    return out

METRICS=[("Pearson_Delta",66,"higher"),("DEG_R2_k10",67,"higher"),("DEG_R2_k20",68,"higher"),
 ("DEG_R2_k50",69,"higher"),("DEG_R2_k100",70,"higher"),("DEoverlap_n50",71,"higher"),
 ("DEoverlap_n100",72,"higher"),("DEoverlap_n200",73,"higher"),("DEoverlap_n500",74,"higher"),
 ("DEoverlap_nN",75,"higher"),("PR_AUC",76,"higher"),("ROC_AUC",77,"higher"),
 ("DE_direction_match",78,"higher"),("DE_sig_recall",79,"higher"),("DE_Spearman_LFC",80,"higher"),
 ("DEG_MMD_k20",81,"lower"),("DEG_MMD_k100",82,"lower"),("W1_DEG_k20",83,"lower"),("W1_DEG_k100",84,"lower")]

res={}
with pdfplumber.open("vcdata/cellgemma-report.pdf") as pdf:
    xs=[(w["x0"]+w["x1"])/2 for w in pdf.pages[65].extract_words() if is_num(w["text"]) is not None]
    centers=cluster_centers(xs)
    assert len(centers)==12, f"centers={len(centers)}"
    for name,pg,direc in METRICS:
        rows=parse_page(pdf,pg,centers)
        rows=[r for r in rows if r[0] is not None]           # must have CG
        n=len(rows); cg_best=0
        for r in rows:
            mv=[r[i] for i in range(9) if r[i] is not None]
            if len(mv)<2: continue
            best=min(mv) if direc=="lower" else max(mv)
            if abs(r[0]-best)<1e-9: cg_best+=1
        res[name]={"page":pg,"direction":direc,"n_settings":n,"CG_best_among_methods":cg_best,
                   "CG_best_frac":round(cg_best/n,3) if n else None}
        print(f"{name:18s} {direc:6s} n={n:2d}  CG为方法中最优={cg_best:2d}/{n}  ({res[name]['CG_best_frac']})")

lead_majority=sum(1 for v in res.values() if v["CG_best_frac"] and v["CG_best_frac"]>=0.5)
print(f"\nCG 在 ≥50% 设置上为『所有学习模型中最优』的指标数: {lead_majority}/19")
print("报告自陈: CG 在 13/19 指标 Benchmark Score 排所有方法第一")
json.dump(res, open("vcdata/vs_methods_19.json","w",encoding="utf-8"), ensure_ascii=False, indent=2)
print("[written] vcdata/vs_methods_19.json")
