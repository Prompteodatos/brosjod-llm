import csv,json,re,collections
from scipy.stats import chi2_contingency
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
 for arm in 'ABCD':
  groups=collections.defaultdict(lambda:[0,0])
  for cid,g in gold.items():
   e=exact(data.get((arm,cid)),g,arm)
   for key in [g['idioma'],g['estilo'],f"{g['idioma']}|{g['estilo']}"]:
    groups[key][1]+=1; groups[key][0]+=e
  row=dict(modelo=labels[model],brazo=arm)
  for k,(e,n) in sorted(groups.items()): row[k]=f'{e}/{n} ({100*e/n:.1f}%)'
  # chi2 idioma, estilo
  for name,cats in [('idioma',['castellano','catalán','mixta']),('estilo',['narrativa','siglas'])]:
   table=[[groups[c][0],groups[c][1]-groups[c][0]] for c in cats]
   try: row[f'p_chi2_{name}']=chi2_contingency(table).pvalue
   except: row[f'p_chi2_{name}']=''
  rows.append(row); print(row)
keys=[]
for r in rows:
 for k in r:
  if k not in keys: keys.append(k)
with open(f'{BASE}/analisis_idioma_estilo.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=keys); w.writeheader(); w.writerows(rows)
