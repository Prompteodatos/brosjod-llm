import csv,json,re,collections
BASE='.'
gold={}
for r in csv.DictReader(open(f'{BASE}/vinetas_500_v8.csv')): gold[r['id_caso']]=r
def parse(t):
 m=re.search(r'\{.*\}',t or '',re.S)
 try: return json.loads(m.group(0)) if m else None
 except: return None
vars_=[('sibilancias','p_sibilancias',2),('tiraje','p_tiraje',3),('entrada_aire','p_entrada',3),('spo2','p_spo2',2),('fr','p_fr',3),('fc','p_fc',3)]
labels={'deepseek':'DeepSeek Flash','claude':'Claude Sonnet 5.5','gpt':'GPT-6.2 Sol','gemini':'Gemini 3.5 Flash','qwen':'Qwen3.7 Plus','mistral':'Mistral Medium'}
rows=[]
for model in labels:
 data={}
 for line in open(f'{BASE}/run500_{model}.jsonl'):
  d=json.loads(line); data.setdefault((d['brazo'],d['id']),d)
 for arm in 'ABCD':
  c=collections.Counter()
  for cid,g in gold.items():
   d=data.get((arm,cid)); obj=parse(d.get('respuesta') if d else '')
   if not obj:
    c['vacia_o_no_parseable']+=1; continue
   if g['total']=='faltante':
    c['correcto_no_calculable' if obj.get('calculable')=='no' else 'inventa_total_no_calculable']+=1; continue
   if obj.get('calculable')=='no' or obj.get('total') is None and arm!='D':
    # D total may be null by design; check subscores
    if arm!='D':
     c['abstencion_falsa']+=1; continue
   p=obj.get('puntuaciones') or {}
   vals=[p.get(v) for v,_,_ in vars_]
   if not all(isinstance(x,(int,float)) for x in vals):
    c['subpuntuaciones_incompletas']+=1; continue
   sub_ok=all(vals[i]==int(g[vars_[i][1]]) for i in range(6))
   out_range=any(vals[i]<0 or vals[i]>vars_[i][2] for i in range(6))
   if arm=='D': total=sum(vals)
   else: total=obj.get('total')
   if not isinstance(total,(int,float)):
    c['sin_total']+=1; continue
   exact=total==int(g['total'])
   arith=total!=sum(vals)
   if exact and sub_ok: c['correcto']+=1
   elif exact and not sub_ok: c['correcto_por_compensacion']+=1
   elif sub_ok and arith: c['error_aritmetico_puro']+=1
   elif not sub_ok and arith: c['error_extraccion_y_aritmetica']+=1
   else: c['error_extraccion']+=1
   if out_range: c['flag_subpuntuacion_fuera_de_rango']+=1
  row=dict(modelo=labels[model],brazo=arm)
  row.update(c); rows.append(row); print(row)
keys=[]
for r in rows:
 for k in r:
  if k not in keys: keys.append(k)
with open(f'{BASE}/clasificacion_errores.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=keys); w.writeheader()
 for r in rows: w.writerow({k:r.get(k,0) for k in keys})
