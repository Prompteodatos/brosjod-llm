import csv,random,collections
rows=list(csv.DictReader(open('./tabla_500_casos_v4.csv')))
rng=random.Random(20261222)
kinds=[0,1,2,3,4]*100; rng.shuffle(kinds)
SIB_ES=['sin sibilancias','sibilancias inspiratorias','sibilancias inspiratorias y espiratorias']
TIR_ES=['sin tiraje','tiraje subcostal e intercostal inferior','aleteo nasal y tiraje supraclavicular','tiraje intercostal superior y supraesternal']
ENT_ES=['entrada de aire normal','entrada de aire regular y simétrica','entrada de aire asimétrica','entrada de aire muy disminuida']
SIB_CA=['sense sibilàncies','sibilàncies inspiratòries','sibilàncies inspiratòries i espiratòries']
TIR_CA=['sense tiratge','tiratge subcostal i intercostal inferior','aleteig nasal i tiratge supraclavicular','tiratge intercostal superior i supraesternal']
ENT_CA=['entrada d’aire normal','entrada d’aire regular i simètrica','entrada d’aire asimètrica','entrada d’aire molt disminuïda']
def edad_es(m): return 'menos de 1 mes' if m==0 else f'{m} mes' if m==1 else f'{m} meses'
def edad_ca(m): return 'menys d’un mes' if m==0 else f'{m} mes' if m==1 else f'{m} mesos'
out=[]
for r,kind in zip(rows,kinds):
    m=int(r['edad_meses']); nena=r['sexo']=='niña'
    sib,tir,ent=int(r['sibilancias']),int(r['tiraje']),int(r['entrada_aire'])
    spo2,fr,fc=int(r['spo2']),int(r['fr']),int(r['fc']); o2=int(r['con_o2']); fio2=r['fio2']
    fiebre=r['fiebre_c']; dias=r['dias_evolucion']
    if kind==0:
        idioma,estilo='castellano','narrativa'
        o2txt=f'con oxígeno a FiO₂ {fio2} %' if o2 else 'sin oxígeno suplementario'
        fietxt=f", con fiebre de {fiebre} °C" if fiebre else ', afebril'
        txt=(f"{'Niña' if nena else 'Niño'} de {edad_es(m)} con bronquiolitis de {dias} {'día' if dias=='1' else 'días'} de evolución{fietxt}. "
             f"A la exploración presenta {SIB_ES[sib]}, {TIR_ES[tir]} y {ENT_ES[ent]}. "
             f"Frecuencia respiratoria de {fr} respiraciones por minuto, frecuencia cardiaca de {fc} latidos por minuto "
             f"y saturación de oxígeno del {spo2} % {o2txt}.")
    elif kind==1:
        idioma,estilo='catalán','narrativa'
        o2txt=f'amb oxigen a FiO₂ {fio2} %' if o2 else 'sense oxigen suplementari'
        fietxt=f", amb febre de {fiebre} °C" if fiebre else ', afebril'
        txt=(f"{'Nena' if nena else 'Nen'} de {edad_ca(m)} amb bronquiolitis de {dias} {'dia' if dias=='1' else 'dies'} d’evolució{fietxt}. "
             f"A l’exploració presenta {SIB_CA[sib]}, {TIR_CA[tir]} i {ENT_CA[ent]}. "
             f"Freqüència respiratòria de {fr} respiracions per minut, freqüència cardíaca de {fc} batecs per minut "
             f"i saturació d’oxigen del {spo2} % {o2txt}.")
    elif kind==2:
        idioma,estilo='mixta','narrativa mixta'
        o2txt=f'con O₂ (FiO₂ {fio2} %)' if o2 else 'sense O₂'
        txt=(f"Lactante de {edad_es(m)}, bronquiolitis día {dias}. A l’auscultació: {SIB_CA[sib]}, {ENT_CA[ent]}. "
             f"Presenta {TIR_ES[tir]}. FR {fr} rpm, FC {fc} lpm, SpO₂ {spo2} % {o2txt}.")
    elif kind==3:
        idioma,estilo='castellano','siglas'
        o2txt=f'FiO₂ {fio2} %' if o2 else 'aire ambiente'
        fietxt=f'Tª {fiebre} °C. ' if fiebre else ''
        txt=(f"{'Niña' if nena else 'Niño'}, {edad_es(m)}. Bronquiolitis, {dias} d. {fietxt}"
             f"Expl.: {SIB_ES[sib]}, {TIR_ES[tir]}, {ENT_ES[ent]}. "
             f"FR {fr} rpm. FC {fc} lpm. SpO₂ {spo2} % ({o2txt}).")
    else:
        idioma,estilo='mixta','siglas'
        o2txt=f'FiO₂ {fio2} %' if o2 else 'aire ambient'
        txt=(f"{'Nena' if nena else 'Nen'} de {edad_ca(m)}, bronquiolitis {dias} dies. "
             f"{SIB_CA[sib].capitalize()}, {TIR_CA[tir]}, {ENT_CA[ent]}. "
             f"FR {fr}, FC {fc}, SpO₂ {spo2} % ({o2txt}).")
    nr=dict(r); nr.update(idioma=idioma,estilo=estilo,plantilla=f'P{kind+1}',vineta=txt)
    out.append(nr)
with open('./vinetas_500.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
print(len(out),collections.Counter(o['idioma'] for o in out),collections.Counter(o['estilo'] for o in out))
print(collections.Counter(o['gravedad'] for o in out))
