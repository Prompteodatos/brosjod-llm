import csv,random,collections
rows=list(csv.DictReader(open('./vinetas_500_v7.csv')))
rng=random.Random(20261225)
cells=[('castellano','narrativa'),('castellano','siglas'),('catalán','narrativa'),('catalán','siglas'),('mixta','narrativa'),('mixta','siglas')]
assign=(cells*84)[:500]; rng.shuffle(assign)
SIB={'es':['sin sibilancias','sibilancias inspiratorias','sibilancias inspiratorias y espiratorias'],
     'ca':['sense sibilàncies','sibilàncies inspiratòries','sibilàncies inspiratòries i espiratòries']}
TIR={'es':['sin tiraje','tiraje subcostal e intercostal inferior','aleteo nasal y tiraje supraclavicular','tiraje intercostal superior y supraesternal'],
     'ca':['sense tiratge','tiratge subcostal i intercostal inferior','aleteig nasal i tiratge supraclavicular','tiratge intercostal superior i supraesternal']}
ENT={'es':['entrada de aire normal','entrada de aire regular y simétrica','entrada de aire asimétrica','entrada de aire muy disminuida'],
     'ca':['entrada d’aire normal','entrada d’aire regular i simètrica','entrada d’aire asimètrica','entrada d’aire molt disminuïda']}
def edad(m,ca): return ('menys d’un mes' if m==0 else f'{m} mes' if m==1 else f'{m} mesos') if ca else ('menos de 1 mes' if m==0 else f'{m} mes' if m==1 else f'{m} meses')
for r,(idioma,estilo) in zip(rows,assign):
    variant=rng.randint(1,4)
    m=int(r['edad_meses']); nena=r['sexo']=='niña'; miss=r['dato_faltante']
    sib,tir,ent=int(r['sibilancias']),int(r['tiraje']),int(r['entrada_aire'])
    spo2,fr,fc=int(r['spo2']),int(r['fr']),int(r['fc']); o2=int(r['con_o2']); fio2=r['fio2']
    fiebre=r['fiebre_c']; dias=r['dias_evolucion']
    # language per segment: mixta alternates by variant
    if idioma=='castellano': L={'head':'es','expl':'es','vit':'es'}
    elif idioma=='catalán': L={'head':'ca','expl':'ca','vit':'ca'}
    else:
        L={'head':'es' if variant%2 else 'ca','expl':'ca' if variant%2 else 'es','vit':'es' if variant in (1,4) else 'ca'}
    ca_head=L['head']=='ca'
    nombre=('Nena' if nena else 'Nen') if ca_head else ('Niña' if nena else 'Niño')
    if estilo=='narrativa':
        if ca_head:
            fie=f", amb febre de {fiebre} °C" if fiebre else ', afebril'
            head=f"{nombre} de {edad(m,True)} amb bronquiolitis de {dias} {'dia' if dias=='1' else 'dies'} d’evolució{fie}."
        else:
            fie=f", con fiebre de {fiebre} °C" if fiebre else ', afebril'
            head=f"{nombre} de {edad(m,False)} con bronquiolitis de {dias} {'día' if dias=='1' else 'días'} de evolución{fie}."
        e=L['expl']
        expl=[x for k,x in [('sibilancias',SIB[e][sib]),('tiraje',TIR[e][tir]),('entrada_aire',ENT[e][ent])] if k!=miss]
        if variant in (2,4): expl=expl[::-1]
        intro={'es':'A la exploración presenta','ca':'A l’exploració presenta'}[e]
        expl_txt=f"{intro} {', '.join(expl)}."
        v=L['vit']; vit=[]
        if v=='es':
            if miss!='fr': vit.append(f'frecuencia respiratoria de {fr} respiraciones por minuto')
            if miss!='fc': vit.append(f'frecuencia cardiaca de {fc} latidos por minuto')
            if miss!='spo2': vit.append(f"saturación de oxígeno del {spo2} % {'con oxígeno a FiO₂ '+fio2+' %' if o2 else 'sin oxígeno suplementario'}")
        else:
            if miss!='fr': vit.append(f'freqüència respiratòria de {fr} respiracions per minut')
            if miss!='fc': vit.append(f'freqüència cardíaca de {fc} batecs per minut')
            if miss!='spo2': vit.append(f"saturació d’oxigen del {spo2} % {'amb oxigen a FiO₂ '+fio2+' %' if o2 else 'sense oxigen suplementari'}")
        if variant==3: vit=vit[::-1]
        txt=head+' '+expl_txt+' '+(', '.join(vit).capitalize()+'.' if vit else '')
    else:
        e=L['expl']
        expl=[x for k,x in [('sibilancias',SIB[e][sib]),('tiraje',TIR[e][tir]),('entrada_aire',ENT[e][ent])] if k!=miss]
        if variant in (2,4): expl=expl[::-1]
        vit=[]
        if miss!='fr': vit.append(f'FR {fr} rpm')
        if miss!='fc': vit.append(f'FC {fc} lpm')
        if miss!='spo2': vit.append(f"SpO₂ {spo2} % ({'FiO₂ '+fio2+' %' if o2 else ('aire ambient' if L['vit']=='ca' else 'aire ambiente')})")
        if variant==3: vit=vit[::-1]
        fie=f"Tª {fiebre} °C. " if fiebre else ''
        if ca_head: head=f"{nombre} de {edad(m,True)}, bronquiolitis {dias} dies. {fie}"
        else: head=f"{nombre}, {edad(m,False)}. Bronquiolitis, {dias} d. {fie}"
        txt=head+f"{', '.join(expl).capitalize()}. "+'. '.join(vit)+'.'
    r['idioma']=idioma; r['estilo']=estilo; r['plantilla']=f"{idioma[:2]}-{estilo[:3]}-v{variant}"; r['vineta']=txt.strip()
with open('./vinetas_500_v8.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(collections.Counter((r['idioma'],r['estilo']) for r in rows))
print('plantillas',len(set(r['plantilla'] for r in rows)))
for r in rows[:3]: print(r['id_caso'],r['idioma'],r['estilo'],r['plantilla'],'|',r['vineta'])
