import json,sys,urllib.request,random
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
sys.path.insert(0,".")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from piloto_deepseek import prompt
MODEL="claude-sonnet-5-5"
def call(texto):
    payload={"model":MODEL,"max_tokens":2000,"messages":[{"role":"user","content":texto}]}
    req=urllib.request.Request("https://api.anthropic.com/v1/messages",data=json.dumps(payload).encode(),
        headers={"Content-Type":"application/json","anthropic-version":"2023-06-01"},method="POST")
    add_surrogate_to_request(req,"custom.anthropic",allowed_hosts=["api.anthropic.com"])
    with urllib.request.urlopen(req,timeout=120) as r: return read_json_response(r)
casos=json.load(open('/tmp/piloto20.json'))
tasks=[]
for brazo in ['A','B']:
    orden=casos[:]; random.Random(42 if brazo=='A' else 43).shuffle(orden)
    tasks+=[(brazo,c) for c in orden]
def work(t):
    brazo,c=t
    for i in range(3):
        try:
            r=call(prompt(brazo,c['vineta']))
            txt=''.join(b.get('text','') for b in r.get('content',[]))
            return {'brazo':brazo,'id':c['id'],'modelo':r.get('model',MODEL),'respuesta':txt,'usage':r.get('usage')}
        except Exception as e: print('retry',brazo,c['id'],e,flush=True)
out=[]
with ThreadPoolExecutor(max_workers=8) as ex:
    for res in ex.map(work,tasks):
        if res: out.append(res); print(res['brazo'],res['id'],res['respuesta'][:90],flush=True)
json.dump(out,open('./piloto_claude_respuestas.json','w'),ensure_ascii=False,indent=1)
print('total',len(out))
