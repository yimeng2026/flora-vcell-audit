import pdfplumber, json, re, statistics as st

COLS=["CG","TxPert","GEARS","scGPT","Tx1-3B","SE600M","Rhaister","MLP","C2S","MS","UB","CC"]
def parse_val(c):
    if c is None: return None
    if not isinstance(c,str): return None
    lines=c.splitlines()
    c=lines[0].strip() if lines else ""
    if c in ("","·","–","-"): return None
    if c.startswith("±"): return None
    c=re.sub(r"[*]+|ns$","",c).strip()
    c=c.replace("−","-")
    try: return float(c)
    except: return None

rows=[]
with pdfplumber.open("vcdata/cellgemma-report.pdf") as pdf:
    page=pdf.pages[65]  # page 66
    tbl=page.extract_tables({"vertical_strategy":"text","horizontal_strategy":"text"})[0]
    for r in tbl:
        if len(r)<15: continue
        vals=[parse_val(x) for x in r[3:15]]
        if vals[0] is None:   # CG must be numeric on a data row
            continue
        ds=(r[1] or "").strip(); sp=(r[2] or "").strip()
        rows.append((ds,sp,vals))

print("parsed data rows (settings):", len(rows))
# per-method matched audit vs MS (index 9)
res={}
for mi,m in enumerate(COLS):
    if m in ("MS","UB","CC"): continue
    cov=beat=0; ex=[]
    for ds,sp,vals in rows:
        v=vals[mi]; ms=vals[9]
        if v is None or ms is None: continue
        cov+=1
        if v>ms: beat+=1
        ex.append(v-ms)
    res[m]={"covered":cov,"beats_MS":beat,"mean_excess":round(st.mean(ex),4) if ex else None,
            "above_MS_on_avg": (st.mean(ex)>0 if ex else None)}
    print(f"{m:9s} covered={cov:2d}/32  beats_MS={beat:2d}  mean_excess={res[m]['mean_excess']}  above_avg={res[m]['above_MS_on_avg']}")

json.dump({"n_settings":len(rows),"per_method":res}, open("vcdata/matched_audit.json","w",encoding="utf-8"), ensure_ascii=False, indent=2)
print("\n[written] vcdata/matched_audit.json")
