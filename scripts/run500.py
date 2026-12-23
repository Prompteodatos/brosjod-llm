import json,sys,csv,random,time,threading
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'.')
from piloto_deepseek import prompt as prompt_ab, TABLA, ESQUEMA, call as ds_call
def prompt(brazo,vineta):
    if brazo in 'AB': return prompt_ab(brazo,vineta)
    if brazo=='C': return f'Eres un pediatra. A continuación tienes la tabla del score BROSJOD:\n{TABLA}\nPara el siguiente caso de bronquiolitis, extrae primero cada una de las seis variables, asigna su puntuación indicando el corte de la tabla que aplicas, y suma al final para obtener el total y la gravedad. {ESQUEMA} Caso: {vineta}'
    return f'Eres un pediatra. A continuación tienes la tabla del score BROSJOD:\n{TABLA}\nDel siguiente caso de bronquiolitis, extrae únicamente las seis variables y su puntuación según la tabla. No calcules el total. Responde solo con un JSON: {{"calculable":"sí|no","puntuaciones":{{"sibilancias":0,"tiraje":0,"entrada_aire":0,"spo2":0,"fr":0,"fc":0}}}}. Si calculable es "no", puntuaciones va a null. Caso: {vineta}'
from piloto_openai import call as oa_call
from piloto_qwen import call as or_call

BASE='./'
rows=list(csv.DictReader(open(BASE+'vinetas_500_v8.csv')))
casos=[{'id':r['id_caso'],'vineta':r['vineta']} for r in rows]
assert len(casos)==500, len(casos)

def f_deepseek(texto):
    r=ds_call('/chat/completions',{"model":"deepseek-flash","temperature":0,"max_tokens":500,"thinking":{"type":"disabled"},"messages":[{"role":"user","content":texto}]})
    return r['choices'][0]['message']['content'] or '', r.get('model'), r.get('usage')
def f_claude(texto):
    import urllib.request
    sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
    from dynamic_credentials import add_surrogate_to_request, read_json_response
    payload={"model":"claude-sonnet-5-5","max_tokens":2000,"messages":[{"role":"user","content":texto}]}
    req=urllib.request.Request("https://api.anthropic.com/v1/messages",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json","anthropic-version":"2023-06-01"},method="POST")
    add_surrogate_to_request(req,"custom.anthropic",allowed_hosts=["api.anthropic.com"])
    with urllib.request.urlopen(req,timeout=120) as resp: r=read_json_response(resp)
    return ''.join(b.get('text','') for b in r.get('content',[])), r.get('model'), r.get('usage')
def f_gpt(texto):
    r=oa_call('/v1/chat/completions',{"model":"gpt-6.2-sol","max_completion_tokens":2000,"messages":[{"role":"user","content":texto}]})
    return r['choices'][0]['message']['content'] or '', r.get('model'), r.get('usage')
def make_or(model,extra=None):
    def f(texto):
        p={"model":model,"temperature":0,"max_tokens":4000,"messages":[{"role":"user","content":texto}]}
        if extra: p.update(extra)
        r=or_call('/chat/completions',p)
        return r['choices'][0]['message']['content'] or '', r.get('model',model), r.get('usage')
    return f
MODELS={
 'deepseek':(f_deepseek,8),
 'claude':(f_claude,8),
 'gpt':(f_gpt,8),
 'gemini':(make_or('google/gemini-3.5-flash',{"reasoning":{"effort":"low"},"max_tokens":8000}),8),
 'qwen':(make_or('qwen/qwen3.7-plus',{"reasoning":{"effort":"low"}}),2),
}
lock=threading.Lock()
def run(name):
    fn,workers=MODELS[name]
    path=BASE+f'run500_{name}.jsonl'
    done=set()
    try:
        for line in open(path):
            d=json.loads(line); done.add((d['brazo'],d['id']))
    except FileNotFoundError: pass
    tasks=[]
    for brazo in BRAZOS:
        orden=casos[:]; random.Random(40+ord(brazo)).shuffle(orden)
        tasks+=[(brazo,c) for c in orden if (brazo,c['id']) not in done]
    print(name,'pendientes',len(tasks),flush=True)
    def work(t):
        brazo,c=t
        for i in range(6):
            try:
                txt,modelo,usage=fn(prompt(brazo,c['vineta']))
                rec={'brazo':brazo,'id':c['id'],'modelo':modelo,'respuesta':txt,'usage':usage,'fecha':'2026-12-20'}
                with lock:
                    with open(path,'a') as fh: fh.write(json.dumps(rec,ensure_ascii=False)+'\n')
                return 1
            except Exception as e:
                print('retry',name,brazo,c['id'],e,flush=True); time.sleep(10*(i+1))
        print('FALLO',name,brazo,c['id'],flush=True); return 0
    with ThreadPoolExecutor(max_workers=workers) as ex:
        n=sum(ex.map(work,tasks))
    print(name,'completadas',n,'de',len(tasks),flush=True)
BRAZOS=list(sys.argv[1]) if len(sys.argv)>1 else ['A','B']
if __name__=='__main__':
    for name in sys.argv[2:]: run(name)
    print('FIN')
