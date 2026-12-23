import csv,json,re,collections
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
  d=json.loads(line); data.setdefault((d['brazo'],d['id']),d)
 for arm in 'ABCD':
  cost=0; correct=0; tokens=0
  for cid,g in gold.items():
   d=data[(arm,cid)]; u=d.get('usage') or {}
   if model in ('gemini','qwen'): c=u.get('cost',0); t=u.get('total_tokens',0)
   elif model=='claude':
    c=(u.get('input_tokens',0)*2+u.get('output_tokens',0)*10)/1e6; t=u.get('input_tokens',0)+u.get('output_tokens',0)
   elif model=='gpt':
    c=(u.get('prompt_tokens',0)*2+u.get('completion_tokens',0)*10)/1e6; t=u.get('total_tokens',0)
   elif model=='mistral':
    cached=(u.get('prompt_tokens_details') or {}).get('cached_tokens',0)
    c=((u.get('prompt_tokens',0)-cached)*1.50+cached*0.15+u.get('completion_tokens',0)*7.50)/1e6; t=u.get('total_tokens',0)
   else:
    c=(u.get('prompt_tokens',0)*0.15+u.get('completion_tokens',0)*0.60)/1e6; t=u.get('total_tokens',0)
   cost+=c; tokens+=t; correct+=exact(parse(d.get('respuesta')),g,arm)
  rows.append(dict(modelo=labels[model],brazo=arm,correctos=correct,coste_total_usd=round(cost,4),
   coste_por_respuesta_usd=round(cost/500,5),coste_por_correcta_usd=round(cost/correct,5) if correct else '',
   tokens=tokens,tokens_por_respuesta=round(tokens/500)))
  print(rows[-1])
with open(f'{BASE}/coste_por_acierto.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
