import csv,json,re,collections,math
BASE='.'
gold={}
for r in csv.DictReader(open(f'{BASE}/vinetas_500_v8.csv')): gold[r['id_caso']]=r
def parse(t):
 m=re.search(r'\{.*\}',t or '',re.S)
 try: return json.loads(m.group(0)) if m else None
 except: return None
def total_pred(obj,arm):
 if not obj: return None
 if obj.get('calculable')=='no': return None
 if arm=='D':
  p=obj.get('puntuaciones') or {}; vals=[p.get(x) for x in ['sibilancias','tiraje','entrada_aire','spo2','fr','fc']]
  return sum(vals) if all(isinstance(v,(int,float)) for v in vals) else None
 t=obj.get('total'); return t if isinstance(t,(int,float)) else None
def sev(t):
 return 'leve' if t<=5 else 'moderada' if t<=10 else 'grave'
def kappa(pairs):
 cats=['leve','moderada','grave']; n=len(pairs)
 if not n: return None
 po=sum(1 for a,b in pairs if a==b)/n
 pe=sum((sum(1 for a,b in pairs if a==c)/n)*(sum(1 for a,b in pairs if b==c)/n) for c in cats)
 return (po-pe)/(1-pe) if pe<1 else 1.0
labels={'deepseek':'DeepSeek Flash','claude':'Claude Sonnet 5.5','gpt':'GPT-6.2 Sol','gemini':'Gemini 3.5 Flash','qwen':'Qwen3.7 Plus','mistral':'Mistral Medium'}
rows=[]
for model in labels:
 data={}
 for line in open(f'{BASE}/run500_{model}.jsonl'):
  d=json.loads(line); data.setdefault((d['brazo'],d['id']),parse(d.get('respuesta')))
 for arm in 'ABCD':
  groups=collections.defaultdict(lambda:[0,0])
  pairs=[]
  for cid,g in gold.items():
   obj=data.get((arm,cid)); tp=total_pred(obj,arm)
   if g['total']=='faltante':
    exact=bool(obj and obj.get('calculable')=='no'); grp='no_calculable'
   else:
    exact=tp is not None and tp==int(g['total']); grp=g['gravedad']
    if tp is not None: pairs.append((g['gravedad'],sev(tp)))
   for key in [grp,'borde' if g['es_borde'] in ('1','True','true','sí','si') else 'no_borde','todos']:
    groups[key][1]+=1; groups[key][0]+=exact
  row=dict(modelo=labels[model],brazo=arm,kappa_gravedad=round(kappa(pairs),3) if pairs else '',n_kappa=len(pairs),
           acuerdo_gravedad_pct=round(100*sum(1 for a,b in pairs if a==b)/len(pairs),1) if pairs else '')
  for k,(e,n) in groups.items(): row[f'{k}_exactos']=f'{e}/{n}'; row[f'{k}_pct']=round(100*e/n,1)
  rows.append(row); print(row)
keys=[]
for r in rows:
 for k in r:
  if k not in keys: keys.append(k)
with open(f'{BASE}/analisis_gravedad_borde.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=keys); w.writeheader(); w.writerows(rows)
print('es_borde values',collections.Counter(g['es_borde'] for g in gold.values()))
print('gravedad',collections.Counter(g['gravedad'] for g in gold.values()))
