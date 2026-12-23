import csv,json,re,math
from scipy.stats import binomtest
BASE='.'
gold={}
for r in csv.DictReader(open(f'{BASE}/vinetas_500_v8.csv')): gold[r['id_caso']]=r
def parse(t):
 m=re.search(r'\{.*\}',t or '',re.S)
 try: return json.loads(m.group(0)) if m else None
 except: return None
def exact(obj,g,arm):
 if not obj: return False
 if g['total']=='faltante': return obj.get('calculable')=='no'
 if arm=='D':
  p=obj.get('puntuaciones') or {}; vals=[p.get(x) for x in ['sibilancias','tiraje','entrada_aire','spo2','fr','fc']]
  return all(isinstance(v,(int,float)) for v in vals) and sum(vals)==int(g['total'])
 return obj.get('total')==int(g['total'])
labels={'deepseek':'DeepSeek Flash','claude':'Claude Sonnet 5.5','gpt':'GPT-6.2 Sol','gemini':'Gemini 3.5 Flash','qwen':'Qwen3.7 Plus','mistral':'Mistral Medium'}
rows=[]
for model in labels:
 data={}
 for line in open(f'{BASE}/run500_{model}.jsonl'):
  d=json.loads(line); data.setdefault((d['brazo'],d['id']),parse(d.get('respuesta')))
 res={a:{cid:exact(data.get((a,cid)),g,a) for cid,g in gold.items()} for a in 'ABCD'}
 for a,b in [('A','B'),('A','C'),('A','D'),('B','C'),('B','D'),('C','D')]:
  n01=sum(1 for cid in gold if not res[a][cid] and res[b][cid])
  n10=sum(1 for cid in gold if res[a][cid] and not res[b][cid])
  diff=(sum(res[b].values())-sum(res[a].values()))/500*100
  se=math.sqrt(max(0,(n01+n10)-(n01-n10)**2/500))/500*100
  p=binomtest(min(n01,n10),n01+n10,0.5).pvalue if n01+n10 else 1.0
  rows.append(dict(modelo=labels[model],comparacion=f'{a} vs {b}',exactos_a=sum(res[a].values()),exactos_b=sum(res[b].values()),
   diferencia_pp=round(diff,1),ic95=f"{diff-1.96*se:.1f} a {diff+1.96*se:.1f}",
   discordantes_gana_b=n01,discordantes_gana_a=n10,p_mcnemar_exacto=p))
with open(f'{BASE}/mcnemar_brazos.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(len(rows))
