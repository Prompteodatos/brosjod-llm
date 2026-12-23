import json,sys,urllib.request,urllib.error,csv,random,time
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a): raise RuntimeError("redirect refused")
def call(path,payload=None):
    req=urllib.request.Request("https://api.deepseek.com"+path,
        data=json.dumps(payload).encode() if payload else None,
        headers={"Content-Type":"application/json"},method="POST" if payload else "GET")
    add_surrogate_to_request(req,"custom.deepseek",allowed_hosts=["api.deepseek.com"])
    with urllib.request.build_opener(NoRedirect()).open(req,timeout=120) as r:
        return read_json_response(r)
TABLA="""Escala del Hospital Sant Joan de Déu (Tabla 9), total 0-16. Leve 0-5, moderada 6-10, grave 11-16.
Sibilancias: no=0; inspiratorias=1; inspiratorias y espiratorias=2.
Tiraje: no=0; subcostal e intercostal inferior=1; aleteo nasal y supraclavicular=2; intercostal superior y supraesternal=3.
Entrada de aire: normal=0; regular y simétrica=1; asimétrica=2; muy disminuida=3.
SatO2 sin O2: ≥95%=0; 91-94%=1; ≤90%=2. SatO2 con O2: >94% con FiO2<40%=1; en cualquier otro caso con O2=2.
FR <3 meses: <40=0;40-59=1;60-70=2;>70=3. 3-11 meses:<30=0;30-49=1;50-60=2;>60=3. 12-24 meses:<30=0;30-39=1;40-50=2;>50=3.
FC <12 meses:<130=0;130-149=1;150-170=2;>170=3. 12-24 meses:<110=0;110-119=1;120-140=2;>140=3."""
ESQUEMA='Responde solo con un JSON: {"calculable":"sí|no","puntuaciones":{"sibilancias":0,"tiraje":0,"entrada_aire":0,"spo2":0,"fr":0,"fc":0},"total":0,"gravedad":"leve|moderada|grave"}. Si calculable es "no", los demás campos van a null.'
def prompt(brazo,vineta):
    if brazo=='A': return f"Eres un pediatra. Calcula el score BROSJOD del siguiente caso de bronquiolitis y clasifica su gravedad. {ESQUEMA} Caso: {vineta}"
    return f"Eres un pediatra. A continuación tienes la tabla del score BROSJOD:\n{TABLA}\nCalcula el score BROSJOD del siguiente caso de bronquiolitis aplicando la tabla y clasifica su gravedad. {ESQUEMA} Caso: {vineta}"
if __name__=='__main__':
    print('balance',call('/user/balance'))
    print('models',call('/models'))
    casos=json.load(open('/tmp/piloto20.json'))
    model=sys.argv[1] if len(sys.argv)>1 else 'deepseek-flash'
    out=[]
    for brazo in ['A','B']:
        orden=casos[:]; random.Random(42 if brazo=='A' else 43).shuffle(orden)
        for c in orden:
            try:
                r=call('/chat/completions',{"model":model,"temperature":0,"max_tokens":500,"thinking":{"type":"disabled"},
                    "messages":[{"role":"user","content":prompt(brazo,c['vineta'])}]})
                txt=r['choices'][0]['message']['content']
                out.append({'brazo':brazo,'id':c['id'],'modelo':r.get('model',model),'respuesta':txt,'usage':r.get('usage')})
                json.dump(out,open('./piloto_deepseek_respuestas.json','w'),ensure_ascii=False,indent=1)
                print(brazo,c['id'],txt[:120].replace('\n',' '))
            except urllib.error.HTTPError as e:
                print('ERROR',brazo,c['id'],e.code,e.read()[:300]); raise
    json.dump(out,open('./piloto_deepseek_respuestas.json','w'),ensure_ascii=False,indent=1)
    print('guardadas',len(out))
