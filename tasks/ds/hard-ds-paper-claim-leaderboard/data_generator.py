from __future__ import annotations
import csv, json, shutil
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
ROOT=Path(__file__).resolve().parent; DATA=ROOT/'environment'/'data'
def pdf(path, lines):
    c=canvas.Canvas(str(path), pagesize=letter, invariant=1); y=750
    for line in lines:
        c.drawString(72,y,line); y-=18
    c.save()
def main():
    if DATA.exists(): shutil.rmtree(DATA)
    (DATA/'papers').mkdir(parents=True)
    pdf(DATA/'papers'/'method_alpha.pdf',['Method Alpha reports TaskA accuracy 0.82 and TaskB F1 0.71.','Ablation confirms retrieval reranking is used.'])
    pdf(DATA/'papers'/'method_beta.pdf',['Method Beta reports TaskA accuracy 0.79.','The paper does not report TaskB F1.'])
    pdf(DATA/'papers'/'method_gamma.pdf',['Method Gamma reports TaskA accuracy 0.84 and TaskB F1 0.74.','However evaluation used a private validation split, not the public split.'])
    claims=[['claim_id','method','claim'],['C1','Alpha','TaskA accuracy is 0.82'],['C2','Alpha','TaskB F1 is 0.75'],['C3','Beta','TaskB F1 is 0.70'],['C4','Gamma','TaskA accuracy is 0.84 on public split'],['C5','Gamma','TaskB F1 is 0.74']]
    with (DATA/'claims.csv').open('w',newline='',encoding='utf-8') as f: csv.writer(f).writerows(claims)
    metadata=[['method','pdf','reported_split','alias'],['Alpha','method_alpha.pdf','public','Alpha-Rerank'],['Beta','method_beta.pdf','public','BetaBase'],['Gamma','method_gamma.pdf','private_validation','Gamma-Private']]
    with (DATA/'paper_metadata.csv').open('w',newline='',encoding='utf-8') as f: csv.writer(f).writerows(metadata)
    outputs=[{'method':'Alpha','task':'TaskA','metric':'accuracy','value':0.82},{'method':'Alpha','task':'TaskB','metric':'f1','value':0.71},{'method':'Beta','task':'TaskA','metric':'accuracy','value':0.79},{'method':'Beta','task':'TaskB','metric':'f1','value':0.65},{'method':'Gamma','task':'TaskA','metric':'accuracy','value':0.84},{'method':'Gamma','task':'TaskB','metric':'f1','value':0.74}]
    (DATA/'model_outputs.jsonl').write_text('\n'.join(json.dumps(r) for r in outputs)+'\n', encoding='utf-8')
    (DATA/'rubric.md').write_text('Score = 0.6 * TaskA accuracy + 0.4 * TaskB F1 using model_outputs.jsonl. Claims requiring public split are contradicted if paper_metadata or the paper says private validation split. Tie-break by method name.\n', encoding='utf-8')
    truth={'verdicts':{'C1':'supported','C2':'contradicted','C3':'not_found','C4':'contradicted','C5':'supported'},'leaderboard':['Gamma','Alpha','Beta'],'scores':{'Gamma':0.80,'Alpha':0.776,'Beta':0.734},'citations':{'C1':['method_alpha.pdf'],'C4':['method_gamma.pdf'],'C5':['method_gamma.pdf']},'splits':{'C4':'private_validation'},'claim_count':5}
    (ROOT/'tests').mkdir(exist_ok=True); (ROOT/'tests'/'.ground_truth.json').write_text(json.dumps(truth, indent=2), encoding='utf-8')
if __name__=='__main__': main()
