import pdfplumber, json, re

def clean_tok(t):
    t=t.strip().replace("−","-")
    t=re.sub(r"[*]+$","",t); t=re.sub(r"(ns|n s)$","",t).strip()
    if t.startswith("±"): return None
    try: return float(t)
    except: return None
def row_floats(cells):
    out=[]
    for c in cells:
        if isinstance(c,str):
            for tok in c.split():
                v=clean_tok(tok)
                if v is not None: out.append(v)
    return out

# (name, page, direction)  higher=CG>MS 赢; lower=CG<MS 赢(距离)
METRICS=[
 ("Pearson_Delta",66,"higher"),
 ("DEG_R2_k10",67,"higher"),("DEG_R2_k20",68,"higher"),("DEG_R2_k50",69,"higher"),("DEG_R2_k100",70,"higher"),
 ("DEoverlap_n50",71,"higher"),("DEoverlap_n100",72,"higher"),("DEoverlap_n200",73,"higher"),("DEoverlap_n500",74,"higher"),("DEoverlap_nN",75,"higher"),
 ("PR_AUC",76,"higher"),("ROC_AUC",77,"higher"),
 ("DE_direction_match",78,"higher"),("DE_sig_recall",79,"higher"),("DE_Spearman_LFC",80,"higher"),
 ("DEG_MMD_k20",81,"lower"),("DEG_MMD_k100",82,"lower"),
 ("W1_DEG_k20",83,"lower"),("W1_DEG_k100",84,"lower"),
]

res={}
with pdfplumber.open("vcdata/cellgemma-report.pdf") as pdf:
    for name,pg,direc in METRICS:
        try:
            t=pdf.pages[pg-1].extract_tables({"vertical_strategy":"text","horizontal_strategy":"text"})[0]
        except Exception as e:
            res[name]={"error":str(e)[:50]}; print(f"{name:16s} ERR {str(e)[:50]}"); continue
        advs=[]; beats=0; n=0; sample=None
        for r in t:
            if len(r)<4: continue
            fl=row_floats(r[2:])
            if len(fl)<4: continue
            cg=fl[0]; ms=fl[-3]
            if sample is None: sample=(round(cg,3),round(ms,3))
            adv=(cg-ms) if direc=="higher" else (ms-cg)
            n+=1; advs.append(adv)
            if adv>0: beats+=1
        mean_adv=round(sum(advs)/n,4) if n else None
        res[name]={"page":pg,"direction":direc,"n":n,"CG_beats_MS":beats,
                   "mean_advantage":mean_adv,"first_row_CG_MS":sample}
        print(f"{name:16s} {direc:6s} n={n:2d} beats_MS={beats:2d}/{n} mean_adv={mean_adv} row1(CG,MS)={sample}")

json.dump(res, open("vcdata/all19_metrics.json","w",encoding="utf-8"), ensure_ascii=False, indent=2)
# 汇总：CG 平均超基线的指标数
lead=sum(1 for v in res.values() if v.get("mean_advantage") is not None and v["mean_advantage"]>0)
print(f"\n[written] vcdata/all19_metrics.json   CG 平均超 mean-shift 的指标数: {lead}/19")
