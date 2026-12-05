import urllib.request, os, sys, subprocess, time
URL="https://storage.googleapis.com/deepmind-media/gemma/cellgemma-report.pdf"
OUT="vcdata/cellgemma-report.pdf"
os.makedirs("vcdata", exist_ok=True)

def download():
    if os.path.exists(OUT) and os.path.getsize(OUT)>1_000_000:
        print("already have", os.path.getsize(OUT)); return True
    for i in range(4):
        try:
            req=urllib.request.Request(URL, headers={"User-Agent":"Mozilla/5.0"})
            t0=time.time()
            with urllib.request.urlopen(req, timeout=120) as r:
                b=r.read()
            open(OUT,"wb").write(b)
            print("downloaded", len(b), "bytes in", round(time.time()-t0,1),"s"); return True
        except Exception as e:
            print("dl try",i+1,"ERR",type(e).__name__,str(e)[:60]); time.sleep(4)
    return False

if not download():
    print("DOWNLOAD_FAILED"); sys.exit(2)

# ensure pypdf
try:
    import pypdf
except Exception:
    print("installing pypdf...")
    subprocess.run([sys.executable,"-m","pip","install","--quiet","pypdf"], check=False)
    import pypdf

from pypdf import PdfReader
rd=PdfReader(OUT)
print("pages=", len(rd.pages))
txt=[]
for i,p in enumerate(rd.pages):
    try: txt.append(p.extract_text() or "")
    except Exception as e: txt.append("")
full="\n".join(f"@@PAGE{i+1}@@\n{t}" for i,t in enumerate(txt))
open("vcdata/cellgemma_report.txt","w",encoding="utf-8").write(full)
print("text bytes=", len(full))

# quick probe: which pages mention the rival models + Pearson
import re
names=["TxPert","GEARS","scGPT","STATE","Tx1","C2S","Rhaister","CellGemma","Pearson","mean shift","Mean Shift","mean-shift","Normalized Recovery","normalized recovery"]
for nm in names:
    pgs=[i+1 for i,t in enumerate(txt) if nm.lower() in t.lower()]
    print(f"{nm:20s} pages={pgs[:15]}{'...' if len(pgs)>15 else ''}")
