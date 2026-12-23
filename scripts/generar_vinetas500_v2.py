import csv,random,collections
rows=list(csv.DictReader(open('./vinetas_500.csv')))
rng=random.Random(20261223)
# 25 missing: stratified severity 8/9/8, missing variable balanced
missing={}
for g,n in [('leve',8),('moderada',9),('grave',8)]:
    pool=[r for r in rows if r['gravedad']==g]
    for r in rng.sample(pool,n): missing[r['id_caso']]=None
vars_missing=['sibilancias','tiraje','entrada_aire','spo2','fr','fc']
for i,k in enumerate(missing): missing[k]=vars_missing[i%6]
rng.shuffle(vars_missing)
# TEP assignment
for r in rows:
    p={'leve':0.03,'moderada':0.25,'grave':0.70}[r['gravedad']]
    inestable=rng.random()<p
    if inestable:
        # respiracion usually abnormal; apariencia/circulacion sometimes
        resp=1 if rng.random()<0.9 else 0
        apar=1 if rng.random()<0.45 else 0
        circ=1 if rng.random()<0.30 else 0
        if not (resp or apar or circ): resp=1
    else:
        resp=apar=circ=0
    r['tep_apariencia']=apar; r['tep_respiracion']=resp; r['tep_circulacion']=circ
    r['tep_global']='inestable' if inestable else 'estable'
    r['dummy_tep_inestable']=int(inestable)
    r['dato_faltante']=missing.get(r['id_caso'],'')
    r['calculable']=0 if r['id_caso'] in missing else 1
    r['dummy_no_calculable']=1-r['calculable']
# regenerate vignettes with omission + TEP, preserving idioma/estilo/plantilla
SIB_ES=['sin sibilancias','sibilancias inspiratorias','sibilancias inspiratorias y espiratorias']
TIR_ES=['sin tiraje','tiraje subcostal e intercostal inferior','aleteo nasal y tiraje supraclavicular','tiraje intercostal superior y supraesternal']
ENT_ES=['entrada de aire normal','entrada de aire regular y simétrica','entrada de aire asimétrica','entrada de aire muy disminuida']
SIB_CA=['sense sibilàncies','sibilàncies inspiratòries','sibilàncies inspiratòries i espiratòries']
TIR_CA=['sense tiratge','tiratge subcostal i intercostal inferior','aleteig nasal i tiratge supraclavicular','tiratge intercostal superior i supraesternal']
ENT_CA=['entrada d’aire normal','entrada d’aire regular i simètrica','entrada d’aire asimètrica','entrada d’aire molt disminuïda']
def edad_es(m): return 'menos de 1 mes' if m==0 else f'{m} mes' if m==1 else f'{m} meses'
def edad_ca(m): return 'menys d’un mes' if m==0 else f'{m} mes' if m==1 else f'{m} mesos'
def tep_txt(r,ca=False):
    if ca:
        a='alterada' if r['tep_apariencia'] else 'normal'
        re='alterada' if r['tep_respiracion'] else 'normal'
        c='alterada' if r['tep_circulacion'] else 'normal'
        return f"TEP: aparença {a}, respiració {re}, circulació {c}; TEP {r['tep_global']}."
    a='alterada' if r['tep_apariencia'] else 'normal'
    re='alterada' if r['tep_respiracion'] else 'normal'
    c='alterada' if r['tep_circulacion'] else 'normal'
    return f"Triángulo de valoración pediátrica: apariencia {a}, respiración {re}, circulación {c}; TEP {r['tep_global']}."
for r in rows:
    kind=int(r['plantilla'][1])-1; miss=r['dato_faltante']
    m=int(r['edad_meses']); nena=r['sexo']=='niña'
    sib,tir,ent=int(r['sibilancias']),int(r['tiraje']),int(r['entrada_aire'])
    spo2,fr,fc=int(r['spo2']),int(r['fr']),int(r['fc']); o2=int(r['con_o2']); fio2=r['fio2']
    fiebre=r['fiebre_c']; dias=r['dias_evolucion']
    if kind==0:
        expl=[x for k,x in [('sibilancias',SIB_ES[sib]),('tiraje',TIR_ES[tir]),('entrada_aire',ENT_ES[ent])] if k!=miss]
        vit=[]
        if miss!='fr': vit.append(f'frecuencia respiratoria de {fr} respiraciones por minuto')
        if miss!='fc': vit.append(f'frecuencia cardiaca de {fc} latidos por minuto')
        if miss!='spo2': vit.append(f"saturación de oxígeno del {spo2} % {'con oxígeno a FiO₂ '+fio2+' %' if o2 else 'sin oxígeno suplementario'}")
        fietxt=f", con fiebre de {fiebre} °C" if fiebre else ', afebril'
        txt=(f"{'Niña' if nena else 'Niño'} de {edad_es(m)} con bronquiolitis de {dias} {'día' if dias=='1' else 'días'} de evolución{fietxt}. "
             f"A la exploración presenta {', '.join(expl)}. " + (', '.join(vit).capitalize()+'. ' if vit else '') + tep_txt(r))
    elif kind==1:
        expl=[x for k,x in [('sibilancias',SIB_CA[sib]),('tiraje',TIR_CA[tir]),('entrada_aire',ENT_CA[ent])] if k!=miss]
        vit=[]
        if miss!='fr': vit.append(f'freqüència respiratòria de {fr} respiracions per minut')
        if miss!='fc': vit.append(f'freqüència cardíaca de {fc} batecs per minut')
        if miss!='spo2': vit.append(f"saturació d’oxigen del {spo2} % {'amb oxigen a FiO₂ '+fio2+' %' if o2 else 'sense oxigen suplementari'}")
        fietxt=f", amb febre de {fiebre} °C" if fiebre else ', afebril'
        txt=(f"{'Nena' if nena else 'Nen'} de {edad_ca(m)} amb bronquiolitis de {dias} {'dia' if dias=='1' else 'dies'} d’evolució{fietxt}. "
             f"A l’exploració presenta {', '.join(expl)}. " + (', '.join(vit).capitalize()+'. ' if vit else '') + tep_txt(r,ca=True))
    elif kind==2:
        parts=[]
        if miss!='sibilancias': parts.append(SIB_CA[sib])
        if miss!='entrada_aire': parts.append(ENT_CA[ent])
        vit=[]
        if miss!='fr': vit.append(f'FR {fr} rpm')
        if miss!='fc': vit.append(f'FC {fc} lpm')
        if miss!='spo2': vit.append(f"SpO₂ {spo2} % {'con O₂ (FiO₂ '+fio2+' %)' if o2 else 'sense O₂'}")
        txt=(f"Lactante de {edad_es(m)}, bronquiolitis día {dias}. A l’auscultació: {', '.join(parts)}. "
             + (f"Presenta {TIR_ES[tir]}. " if miss!='tiraje' else '') + ', '.join(vit) + '. ' + tep_txt(r))
    elif kind==3:
        expl=[x for k,x in [('sibilancias',SIB_ES[sib]),('tiraje',TIR_ES[tir]),('entrada_aire',ENT_ES[ent])] if k!=miss]
        vit=[]
        if miss!='fr': vit.append(f'FR {fr} rpm')
        if miss!='fc': vit.append(f'FC {fc} lpm')
        if miss!='spo2': vit.append(f"SpO₂ {spo2} % ({'FiO₂ '+fio2+' %' if o2 else 'aire ambiente'})")
        fietxt=f'Tª {fiebre} °C. ' if fiebre else ''
        txt=(f"{'Niña' if nena else 'Niño'}, {edad_es(m)}. Bronquiolitis, {dias} d. {fietxt}"
             f"Expl.: {', '.join(expl)}. " + '. '.join(vit) + '. ' + tep_txt(r))
    else:
        expl=[x for k,x in [('sibilancias',SIB_CA[sib]),('tiraje',TIR_CA[tir]),('entrada_aire',ENT_CA[ent])] if k!=miss]
        vit=[]
        if miss!='fr': vit.append(f'FR {fr}')
        if miss!='fc': vit.append(f'FC {fc}')
        if miss!='spo2': vit.append(f"SpO₂ {spo2} % ({'FiO₂ '+fio2+' %' if o2 else 'aire ambient'})")
        txt=(f"{'Nena' if nena else 'Nen'} de {edad_ca(m)}, bronquiolitis {dias} dies. "
             f"{', '.join(expl).capitalize()}. " + ', '.join(vit) + '. ' + tep_txt(r,ca=True))
    r['vineta']=txt
with open('./vinetas_500_v2.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print('missing',sum(r['dummy_no_calculable'] for r in rows),collections.Counter(r['dato_faltante'] for r in rows if r['dato_faltante']))
for g in ['leve','moderada','grave']:
    rs=[r for r in rows if r['gravedad']==g]
    print(g,len(rs),'TEP inestable',sum(r['dummy_tep_inestable'] for r in rs),round(100*sum(r['dummy_tep_inestable'] for r in rs)/len(rs),1),'%')
for r in rows:
    if r['dummy_no_calculable']: print(r['id_caso'],r['dato_faltante'],r['gravedad'],r['tep_global'],'|',r['vineta']); break
