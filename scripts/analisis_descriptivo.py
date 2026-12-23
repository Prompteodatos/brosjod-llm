import csv,json,glob,re,math,statistics,os
from scipy.stats import wilcoxon

BASE='.'
gold={}
with open(f'{BASE}/vinetas_500_v8.csv') as f:
    for r in csv.DictReader(f): gold[r['id_caso']]=r

vars_=[('sibilancias','p_sibilancias'),('tiraje','p_tiraje'),('entrada_aire','p_entrada'),('spo2','p_spo2'),('fr','p_fr'),('fc','p_fc')]
models=['deepseek','claude','gpt','gemini','qwen','mistral']
labels={'deepseek':'DeepSeek Flash','claude':'Claude Sonnet 5.5','gpt':'GPT-6.2 Sol','gemini':'Gemini 3.5 Flash','qwen':'Qwen3.7 Plus','mistral':'Mistral Medium'}

def parse(txt):
    if not txt: return None
    m=re.search(r'\{.*\}',txt,re.S)
    if not m: return None
    try: return json.loads(m.group(0))
    except: return None

def wilson(k,n):
    if n==0: return (None,None)
    z=1.959964; p=k/n; d=1+z*z/n
    c=(p+z*z/(2*n))/d; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return (max(0,c-h),min(1,c+h))

rows=[]
for model in models:
    data={}
    for line in open(f'{BASE}/run500_{model}.jsonl'):
        d=json.loads(line); data.setdefault((d['brazo'],d['id']),d)
    for arm in 'ABCD':
        # collect per outcome diffs
        outcomes={v:[] for v,_ in vars_}; outcomes['total']=[]
        exact_missing=0; n_missing=0
        for cid,g in gold.items():
            d=data.get((arm,cid)); obj=parse(d.get('respuesta') if d else '')
            if g['total']=='faltante':
                n_missing+=1
                if obj and obj.get('calculable')=='no': exact_missing+=1
                continue
            if not obj: continue
            p=obj.get('puntuaciones') or {}
            for v,gv in vars_:
                val=p.get(v)
                if isinstance(val,(int,float)):
                    outcomes[v].append(val-int(g[gv]))
            # total: D external sum, others reported total; if total missing but subscores complete in C? use reported only to match primary
            if arm=='D':
                vals=[p.get(v) for v,_ in vars_]
                if all(isinstance(x,(int,float)) for x in vals):
                    outcomes['total'].append(sum(vals)-int(g['total']))
            else:
                t=obj.get('total')
                if isinstance(t,(int,float)):
                    outcomes['total'].append(t-int(g['total']))
        for outcome,diffs in outcomes.items():
            n=len(diffs); exact=sum(1 for x in diffs if x==0)
            lo,hi=wilson(exact,n)
            mean=statistics.mean(diffs) if n else None
            sd=statistics.stdev(diffs) if n>1 else 0
            # CI mean paired t approx normal
            mlo=mean-1.96*sd/math.sqrt(n) if n else None
            mhi=mean+1.96*sd/math.sqrt(n) if n else None
            nz=[x for x in diffs if x!=0]
            if len(nz)>=1 and any(x!=0 for x in nz):
                try:
                    w=wilcoxon(diffs, zero_method='wilcox', alternative='two-sided')
                    stat=float(w.statistic); pval=float(w.pvalue)
                except Exception:
                    stat=None; pval=None
            else:
                stat=0.0; pval=1.0
            rows.append(dict(modelo=labels[model],brazo=arm,variable=outcome,n=n,
                exactos=exact,pct_exacto=round(100*exact/n,1) if n else None,
                ic95_exacto=f"{100*lo:.1f}–{100*hi:.1f}" if n else '',
                sesgo_medio=round(mean,3) if mean is not None else None,
                ic95_sesgo=f"{mlo:.3f} a {mhi:.3f}" if n else '',
                mediana_dif=statistics.median(diffs) if n else None,
                pct_menor=round(100*sum(1 for x in diffs if x<0)/n,1) if n else None,
                pct_mayor=round(100*sum(1 for x in diffs if x>0)/n,1) if n else None,
                wilcoxon_W=stat,p_valor=pval))
        # missing row
        lo,hi=wilson(exact_missing,n_missing)
        rows.append(dict(modelo=labels[model],brazo=arm,variable='no_calculable',n=n_missing,exactos=exact_missing,
            pct_exacto=round(100*exact_missing/n_missing,1),ic95_exacto=f"{100*lo:.1f}–{100*hi:.1f}",
            sesgo_medio='',ic95_sesgo='',mediana_dif='',pct_menor='',pct_mayor='',wilcoxon_W='',p_valor=''))

out=f'{BASE}/analisis_descriptivo.csv'
with open(out,'w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(out,len(rows))
# print total rows
for r in rows:
    if r['variable'] in ('total','no_calculable'):
        print(r)
