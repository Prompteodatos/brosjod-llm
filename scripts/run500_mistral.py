import json,sys,csv,random,time,threading,urllib.error
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'.')
from run500 import prompt
from piloto_mistral import call

BASE='./'
MODEL='mistral-medium-latest'
# Condiciones como en el piloto Mistral: temperature 0, max_tokens 2000, 8 workers.
# Precio verificado 2026-12-22: $1.50/M input, $7.50/M output, $0.15/M cached input.
PRICE_IN, PRICE_OUT, PRICE_CACHED = 1.50, 7.50, 0.15
COST_CAP_USD = 5.0

rows=list(csv.DictReader(open(BASE+'vinetas_500_v8.csv')))
casos=[{'id':r['id_caso'],'vineta':r['vineta']} for r in rows]
assert len(casos)==500, len(casos)

path=BASE+'run500_mistral.jsonl'
done=set(); spent=0.0
try:
    for line in open(path):
        d=json.loads(line); done.add((d['brazo'],d['id']))
        u=d.get('usage') or {}
        cached=(u.get('prompt_tokens_details') or {}).get('cached_tokens',0)
        spent+=((u.get('prompt_tokens',0)-cached)*PRICE_IN+cached*PRICE_CACHED
                +u.get('completion_tokens',0)*PRICE_OUT)/1e6
except FileNotFoundError:
    pass

tasks=[]
for brazo in 'ABCD':
    orden=casos[:]; random.Random(40+ord(brazo)).shuffle(orden)
    tasks+=[(brazo,c) for c in orden if (brazo,c['id']) not in done]
print('mistral pendientes',len(tasks),'ya hechos',len(done),'coste previo USD',round(spent,4),flush=True)

lock=threading.Lock(); state={'n':0,'spent':spent,'stop':False}
def work(t):
    brazo,c=t
    if state['stop']: return 0
    for i in range(6):
        try:
            r=call('/v1/chat/completions',{"model":MODEL,"temperature":0,"max_tokens":2000,
                "messages":[{"role":"user","content":prompt(brazo,c['vineta'])}]})
            txt=r['choices'][0]['message']['content'] or ''
            usage=r.get('usage')
            rec={'brazo':brazo,'id':c['id'],'modelo':r.get('model',MODEL),
                 'respuesta':txt,'usage':usage,'fecha':'2026-12-22'}
            u=usage or {}
            cached=(u.get('prompt_tokens_details') or {}).get('cached_tokens',0)
            cost=((u.get('prompt_tokens',0)-cached)*PRICE_IN+cached*PRICE_CACHED
                  +u.get('completion_tokens',0)*PRICE_OUT)/1e6
            with lock:
                with open(path,'a') as fh:
                    fh.write(json.dumps(rec,ensure_ascii=False)+'\n'); fh.flush()
                state['n']+=1; state['spent']+=cost
                if state['n']%100==0:
                    print('progreso',state['n'],'/',len(tasks),'coste USD',round(state['spent'],4),flush=True)
                if state['spent']>COST_CAP_USD:
                    state['stop']=True
                    print('PARADA por coste >',COST_CAP_USD,'USD',flush=True)
            return 1
        except urllib.error.HTTPError as e:
            body=e.read()[:300]
            print('retry mistral',brazo,c['id'],'HTTP',e.code,body,flush=True)
            if e.code in (400,401,402,403,404):
                state['stop']=True
                print('PARADA error fatal HTTP',e.code,flush=True)
                return 0
            time.sleep(10*(i+1))
        except Exception as e:
            print('retry mistral',brazo,c['id'],e,flush=True); time.sleep(10*(i+1))
    print('FALLO mistral',brazo,c['id'],flush=True); return 0

with ThreadPoolExecutor(max_workers=8) as ex:
    n=sum(ex.map(work,tasks))
print('mistral completadas',n,'de',len(tasks),'coste total estimado USD',round(state['spent'],4),flush=True)
print('FIN')
