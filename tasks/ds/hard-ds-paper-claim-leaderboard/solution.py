from __future__ import annotations
import csv, json, re
from pathlib import Path
import pdfplumber
DATA=Path('../environment/data')
def read_csv(p):
    with p.open(newline='',encoding='utf-8') as f: return list(csv.DictReader(f))
def read_jsonl(p): return [json.loads(line) for line in p.read_text(encoding='utf-8').splitlines() if line.strip()]
def pdf_texts():
    out={}
    for path in (DATA/'papers').glob('*.pdf'):
        with pdfplumber.open(path) as pdf:
            out[path.name]='\n'.join(page.extract_text() or '' for page in pdf.pages)
    return out
def main():
    texts=pdf_texts(); outputs=read_jsonl(DATA/'model_outputs.jsonl'); claims=read_csv(DATA/'claims.csv')
    metadata={r['method']:r for r in read_csv(DATA/'paper_metadata.csv')}
    by_method={}
    for r in outputs: by_method.setdefault(r['method'],{})[(r['task'],r['metric'])]=float(r['value'])
    audit=[]
    method_pdf={method: row['pdf'] for method, row in metadata.items()}
    for c in claims:
        text=texts[method_pdf[c['method']]]; claim=c['claim']; verdict='not_found'
        nums=[float(x) for x in re.findall(r'0\.\d+', claim)]
        if nums:
            val=nums[0]
            if f"{val:.2f}" in text:
                verdict='supported'
            elif any(abs(val-v)<1e-9 for v in by_method[c['method']].values()):
                verdict='supported'
            elif 'TaskB' in claim and 'does not report TaskB' in text:
                verdict='not_found'
            else:
                verdict='contradicted'
        split=metadata[c['method']]['reported_split']
        if 'public split' in claim and ('private validation split' in text or split!='public'):
            verdict='contradicted'
        audit.append({'claim_id':c['claim_id'],'method':c['method'],'verdict':verdict,'citations':[method_pdf[c['method']]],'citation_pages':[1],'reported_split':split,'evidence_excerpt':text[:180]})
    scores=[]
    for method, vals in by_method.items():
        score=0.6*vals[('TaskA','accuracy')]+0.4*vals[('TaskB','f1')]
        scores.append((method,round(score,3)))
    scores.sort(key=lambda x:(-x[1],x[0]))
    with open('leaderboard.csv','w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f, fieldnames=['rank','method','score']); w.writeheader();
        for i,(m,s) in enumerate(scores,1): w.writerow({'rank':i,'method':m,'score':s})
    Path('claim_audit.json').write_text(json.dumps({'claims':audit}, indent=2), encoding='utf-8')
if __name__=='__main__': main()
