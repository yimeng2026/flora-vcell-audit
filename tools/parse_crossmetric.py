import pdfplumber, json, re

def clean_tok(t):
    t=t.strip().replace("−","-")
    t=re.sub(r"[*]+$","",t)
    t=re.sub(r"(ns|n s)$","",t).strip()
    if t.startswith("±"): return None
    try: return float(t)
    except: return None

def row_floats(cells):
    out=[]
    for c in cells:
        if not isinstance(c,str): continue
        for tok in c.split():
            v=clean_tok(tok)
            if v is not None: out.append(v)
    return out

def parse_page(pdf, pg):
    page=pdf.pages[pg-1]
    t=page.extract_tables({"vertical_strategy":"text","horizontal_strategy":"text"})[0]
    rows=[]
    for r in t:
        if len(r)<4: continue
        # value cells = everything after Dataset/Split (first 2 cols)
        fl=row_floats(r[2:])
        if len(fl)<4: continue
        cg=fl[0]
        ms=fl[-3]           # MS, UB, CC are last three columns
        ub,cc=fl[-2],fl[-1]
        # sanity: UB should be high, CC mid; guard against malformed rows
        ds=(r[0] or "").strip(); sp=(r[1] or "").strip()
        rows.append((ds,sp,cg,ms,ub,cc))
    return rows

res={}
with pdfplumber.open("vcdata/cellgemma-report.pdf") as pdf:
    for pg,label in [(67,"DEG_R2_k10"),(77,"ROC_AUC")]:
        rows=parse_page(pdf,pg)
        n=len(rows)
        beats=sum(1 for _,_,cg,ms,_,_ in rows if cg>ms)
        below=[(ds,sp,round(cg,3),round(ms,3)) for ds,sp,cg,ms,_,_ in rows if cg<ms]
        mean_ex=round(sum(cg-ms for _,_,cg,ms,_,_ in rows)/n,4) if n else None
        res[label]={"n":n,"CG_beats_MS":beats,"CG_mean_excess_over_MS":mean_ex,
                    "CG_below_MS_splits":below}
        print(f"\n=== {label} (page {pg}) ===  rows={n}  CG beats MS={beats}/{n}  mean_excess={mean_ex}")
        print(f"  CG < MS on {len(below)} splits (the inversion cases):")
        for ds,sp,cg,ms in below[:20]:
            print(f"    {ds:14s} {sp:20s} CG={cg} MS={ms}")
json.dump(res, open("vcdata/crossmetric_audit.json","w",encoding="utf-8"), ensure_ascii=False, indent=2)
print("\n[written] vcdata/crossmetric_audit.json")
