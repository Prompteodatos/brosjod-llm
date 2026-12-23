import sys,json,csv
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'.')
from piloto_deepseek import call,prompt
rows={r['id_caso']:r for r in csv.DictReader(open('./vinetas_500_v8.csv'))}
path='./piloto_deepseek_respuestas.json'
out=json.load(open(path)); done={(x['brazo'],x['id']) for x in out}
ids=[]
for x in out:
    if x['id'] not in ids: ids.append(x['id'])
tasks=[i for i in ids if ('B',i) not in done]
print('pendientes B',len(tasks),flush=True)
def work(i):
    for intento in range(5):
        try:
            r=call('/chat/completions',{"model":"deepseek-flash","temperature":0,"max_tokens":500,"thinking":{"type":"disabled"},
                "messages":[{"role":"user","content":prompt('B',rows[i]['vineta'])}]})
            return {'brazo':'B','id':i,'modelo':r.get('model'),'respuesta':r['choices'][0]['message']['content'],'usage':r.get('usage')}
        except Exception as e: print('retry',i,e,flush=True)
    return None
with ThreadPoolExecutor(max_workers=6) as ex:
    for res in ex.map(work,tasks):
        if res: out.append(res); print('B',res['id'],res['respuesta'][:80],flush=True)
        json.dump(out,open(path,'w'),ensure_ascii=False,indent=1)
print('total',len(out))
