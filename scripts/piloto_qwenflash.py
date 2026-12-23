import json,sys,urllib.request,csv,random
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
sys.path.insert(0,".")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from piloto_deepseek import prompt
def call(path,payload=None):
    req=urllib.request.Request("https://openrouter.ai/api/v1"+path,
        data=json.dumps(payload).encode() if payload else None,
        headers={"Content-Type":"application/json"},method="POST" if payload else "GET")
    add_surrogate_to_request(req,"custom.openrouter",allowed_hosts=["openrouter.ai"])
    with urllib.request.urlopen(req,timeout=120) as r: return read_json_response(r)
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='models':
        print([m['id'] for m in call('/models').get('data',[]) if 'qwen' in m['id']])
        sys.exit()
    MODEL=sys.argv[1]
    rows={r['id_caso']:r for r in csv.DictReader(open('./vinetas_500_v8.csv'))}
    ids=[]
    for x in json.load(open('./piloto_deepseek_respuestas.json')):
        if x['id'] not in ids: ids.append(x['id'])
    casos=[{'id':i,'vineta':rows[i]['vineta']} for i in ids]
    tasks=[]
    for brazo in ['A','B']:
        orden=casos[:]; random.Random(42 if brazo=='A' else 43).shuffle(orden)
        tasks+=[(brazo,c) for c in orden]
    def work(t):
        brazo,c=t
        for i in range(4):
            try:
                r=call('/chat/completions',{"model":MODEL,"temperature":0,"max_tokens":4000,"reasoning":{"effort":"low"},
                    "messages":[{"role":"user","content":prompt(brazo,c['vineta'])}]})
                return {'brazo':brazo,'id':c['id'],'modelo':r.get('model',MODEL),
                        'respuesta':r['choices'][0]['message']['content'] or '','usage':r.get('usage')}
            except Exception as e: print('retry',brazo,c['id'],e,flush=True)
    out=[]
    with ThreadPoolExecutor(max_workers=2) as ex:
        for res in ex.map(work,tasks):
            if res: out.append(res); print(res['brazo'],res['id'],res['respuesta'][:90],flush=True)
    json.dump(out,open('./piloto_qwenflash_respuestas.json','w'),ensure_ascii=False,indent=1)
    print('total',len(out))
