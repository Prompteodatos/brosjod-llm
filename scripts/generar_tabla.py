import random, csv, collections
rng=random.Random(20261220)
FR=[[40,60,70],[30,50,60],[30,40,50]]; FC=[[130,150,170],[130,150,170],[110,120,140]]
def band(v,c): return 0 if v<c[0] else 1 if v<c[1] else 2 if v<=c[2] else 3
def sat_score(s,o2,f): return (0 if s>=95 else 1 if s>=91 else 2) if not o2 else (1 if (s>94 and f<40) else 2)
def raw_band(score,cuts,lo,hi,avoid_border):
    vals=[v for v in range(lo,hi+1) if band(v,cuts)==score]
    if avoid_border:
        nb=[v for v in vals if v not in cuts and v not in [c-1 for c in cuts]]
        if nb: vals=nb
    return rng.choice(vals)
# quotas: class,border,count ; border split total-cut vs other
plan=[]
# leve 170: border42 (25 total=5,17 other), non128
# moderada170: border43 (25 total 6/10,18 other), non127
# grave160: border40 (20 total=11,20 other), non120
specs=[('leve',True,'total',25),('leve',True,'otro',17),('leve',False,'',128),
('moderada',True,'total',25),('moderada',True,'otro',18),('moderada',False,'',127),
('grave',True,'total',20),('grave',True,'otro',20),('grave',False,'',120)]
age_quota=[150,225,125]
total_weights={'leve':{0:12,1:22,2:30,3:30,4:24,5:25},
'moderada':{6:13,7:38,8:42,9:38,10:12+27}, # placeholder adjusted below
'grave':{11:20,12:34,13:38,14:32,15:22,16:14}}
# moderada totals: border total 25 split 6:13,10:12 ; nonborder+otro 145 over 7,8,9
total_weights['moderada']={6:13,7:48,8:52,9:45,10:12}
maxs={'sib':2,'tir':3,'ent':3,'sat':2,'fr':3,'fc':3}
prop={'sib':0.8,'tir':1.2,'ent':1.0,'sat':0.9,'fr':1.2,'fc':1.0}
rows=[]
for cls,border,btype,count in specs:
    made=0; guard=0
    while made<count:
        guard+=1
        if guard>200000: raise SystemExit(f'stuck {cls} {border} {btype} {made}/{count}')
        # target total
        if btype=='total':
            total={'leve':5,'grave':11}.get(cls) or rng.choice([6,10])
            # enforce moderada split approx via remaining: simple alternate by made
            if cls=='moderada': total=6 if made<13 else 10
        elif cls=='leve': total=rng.choices([0,1,2,3,4],weights=[12,22,30,30,24])[0]
        elif cls=='moderada': total=rng.choices([7,8,9],weights=[48,52,45])[0]
        else: total=rng.choices([12,13,14,15,16],weights=[34,38,32,22,14])[0]
        # allocate subscores: FR/FC pair coupled (shared physiology), rest fills remainder
        mu={'leve':0.5,'moderada':1.5,'grave':2.4}[cls]
        pairs=[(a,b) for a in range(4) for b in range(4) if 0<=total-a-b<=10]
        pw=[pow(2.71828,-((a-mu)**2+(b-mu)**2)/1.2)*pow(2.71828,-((a-b)**2)/0.50) for a,b in pairs]
        pfr,pfc=rng.choices(pairs,weights=pw)[0]
        sub={k:0 for k in maxs}; sub['fr']=pfr; sub['fc']=pfc; left=total-pfr-pfc
        while left:
            ks=[k for k in ('sib','tir','ent','sat') if sub[k]<maxs[k]]
            k=rng.choices(ks,weights=[prop[k]*(1.6-sub[k]*0.35) for k in ks])[0]
            sub[k]+=1; left-=1
        if sub['sat']==2 and sub['tir']==0 and sub['ent']==0: continue
        if sub['ent']==3 and sub['tir']<2: continue
        if cls=='grave' and sub['tir']==0: continue
        if cls=='leve' and (sub['ent']>=3 or sub['tir']>=3): continue
        if total>=13 and sub['tir']<2: continue
        # age
        ab=rng.choices([0,1,2],weights=age_quota)[0]
        age_m=rng.randint(0,2) if ab==0 else rng.randint(3,11) if ab==1 else rng.randint(12,24)
        avoid = not border
        # shared within-band percentile -> strong FR-FC correlation
        u=rng.random()
        def coupled(score,cuts,lo,hi):
            vals=[v for v in range(lo,hi+1) if band(v,cuts)==score]
            if avoid:
                nb=[v for v in vals if v not in cuts and v not in [c-1 for c in cuts]]
                if nb: vals=nb
            uu=min(0.999,max(0.0,u+rng.gauss(0,0.10)))
            return vals[int(uu*len(vals))]
        fr=coupled(sub['fr'],FR[ab],26,92)
        fc=coupled(sub['fc'],FC[ab],92,202)
        p_o2=0.04 if cls=='leve' else 0.32 if cls=='moderada' else 0.72
        o2=1 if rng.random()<p_o2 else 0; fio2=''
        if o2 and sub['sat']==0: o2=0
        if not o2:
            pool={0:list(range(96,101)),1:[92,93],2:list(range(85,90))}[sub['sat']] if avoid else {0:list(range(95,101)),1:list(range(91,95)),2:list(range(85,91))}[sub['sat']]
            sat=rng.choice(pool)
        else:
            if sub['sat']==1: sat=rng.randint(95,99); fio2=rng.choice([24,28,32,35,36])
            elif rng.random()<0.6: sat=rng.randint(86,94); fio2=rng.choice([24,28,32,40,50,60])
            else: sat=rng.randint(95,99); fio2=rng.choice([40,50,60,80])
        feats=[]
        if total in (5,6,10,11): feats.append('total_en_corte')
        if sat in (90,91,94,95): feats.append('spo2_en_corte')
        if fr in FR[ab] or fr in [c-1 for c in FR[ab]]: feats.append('fr_en_corte')
        if fc in FC[ab] or fc in [c-1 for c in FC[ab]]: feats.append('fc_en_corte')
        if border and btype=='otro' and not feats:
            opts=[]
            for c in FR[ab]:
                for v in (c-1,c):
                    if band(v,FR[ab])==sub['fr']: opts.append(('fr',v,'fr_en_corte'))
            for c in FC[ab]:
                for v in (c-1,c):
                    if band(v,FC[ab])==sub['fc']: opts.append(('fc',v,'fc_en_corte'))
            if not o2:
                for v in (90,91,94,95):
                    if sat_score(v,0,0)==sub['sat']: opts.append(('sat',v,'spo2_en_corte'))
            if not opts: continue
            k,v,f=rng.choice(opts)
            if k=='fr': fr=v
            elif k=='fc': fc=v
            else: sat=v
            feats=[f]
        if bool(feats)!=border: continue
        assert band(fr,FR[ab])==sub['fr'] and band(fc,FC[ab])==sub['fc'] and sat_score(sat,o2,fio2 or 0)==sub['sat']
        assert sum(sub.values())==total
        rows.append(dict(edad_meses=age_m,banda_edad=['<3 meses','3-11 meses','12-24 meses'][ab],sexo=rng.choice(['niño','niña']),
          sibilancias=sub['sib'],tiraje=sub['tir'],entrada_aire=sub['ent'],spo2=sat,con_o2=o2,fio2=fio2,fr=fr,fc=fc,
          p_sibilancias=sub['sib'],p_tiraje=sub['tir'],p_entrada=sub['ent'],p_spo2=sub['sat'],p_fr=sub['fr'],p_fc=sub['fc'],
          total=total,gravedad=cls,es_borde=int(border),tipo_borde=';'.join(feats),
          fiebre_c=round(rng.gauss(38.2,0.7),1) if rng.random()<0.7 else '',dias_evolucion=rng.randint(1,6)))
        age_quota[ab]-=1; made+=1
rng.shuffle(rows)
for i,r in enumerate(rows,1):
    nr={'id_caso':f'BRS-{i:03d}'}; nr.update(r); rows[i-1]=nr
with open('./tabla_500_casos.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows),collections.Counter(r['gravedad'] for r in rows),collections.Counter(r['banda_edad'] for r in rows))
print('borde',sum(r['es_borde'] for r in rows))
print('tipos',collections.Counter(t for r in rows for t in r['tipo_borde'].split(';') if t))
print('totales',sorted(collections.Counter(r['total'] for r in rows).items()))
print('con_o2 por gravedad',{g:sum(r['con_o2'] for r in rows if r['gravedad']==g) for g in ['leve','moderada','grave']})
for r in rows[:6]: print(r)
