import json
N,M,K,C,P,N2,M2='narrador','morte','kleber','caverna','paraq','narrador2','morte2'
SC=[['g1',1.65,.78],['g2',1.45,.86],['g3',2.05,.76],['r1',2.85,.84],['r2',2.35,.84],['r0',3.25,1],['r3',3.0,.62],['r4',2.2,.80],['r5',2.7,.80],['r6',1.45,.68],['p1',1.45,.76],['p2',1.6,.72],['q1',4.75,.60],['q2',1.45,.86],['q3',2.45,.77],['s1',1.75,.80],['s2',1.95,.82],['s3',1.6,.80],['c1',1.6,.72],['c2',3.3,.74],['c3',3.05,.82],['c4',3.0,.87],['c5',2.0,.75],['v1',2.65,.81],['v2',3.3,.80],['v3',1.35,.85]]
# arquivo, inicio, fim, cena, quando, quem, volume, legendas
F=[[N,0,2.6,'g1',0,'n',1,[['A MORTE veio buscar',.05,1.15],['o Kleber no DIA ERRADO!',1.15,2.85]]],
[N,2.6,3.52,'g3',.45,'n',1,[['E olha NO QUE DEU!',2.62,4.05]]],
[M,.03,2.32,'r1',.2,'m',1,[['KLEBER!',.05,.75],['CHEGOU A SUA HORA!',.86,2.6]]],
[K,.28,1.95,'r2',.3,'k',1.05,[['Aqui tá escrito AMANHÃ.',.32,2.25]]],
[N2,.0,3.2,'r0',.02,'n',1,[['Ela veio um dia ANTES!',.07,1.88],['E não tinha onde DORMIR!',1.89,3.3]]],
[M2,1.80,3.84,'r3',.85,'m',1.05,[['Eu posso DORMIR',1.84,2.68],['no seu SOFÁ?',2.70,3.95]]],
[N,3.96,5.66,'r4',.25,'n',1,[['E a Morte tem UMA regra:',4.0,5.85]]],
[N,5.66,7.72,'r5',.35,'n',1,[['ela NUNCA leva',5.7,6.76],['quem HOSPEDA ela!',6.8,7.95]]],
[K,3.02,3.62,'r6',.5,'k',1.05,[['Quer pizza?',3.02,3.95]]],
[N,7.95,9.07,'p1',.15,'n',1,[['Ela AMOU!',8.1,9.2]]],
[N,9.07,10.18,'p2',.15,'n',1,[['LARGOU O EMPREGO!',9.09,10.45]]],
[N,10.18,11.95,'q1',.05,'n',1,[['E aí NINGUÉM MAIS MORRIA!',10.22,12.0]]],
[N2,3.83,6.64,'q1',1.93,'n',1,[['Esse cara aqui pulou',3.84,5.24],['SEM PARAQUEDAS!',5.26,6.65]]],
[P,.18,1.38,'q2',.05,'p',.9,[['AAAAAAH!',.2,1.35]]],
[P,2.03,3.02,'q3',.95,'p',1,[['DE NOVO!',2.06,3.35]]],
[M,5.86,7.24,'s1',.2,'m',1,[['Tô de FOLGA!',5.9,7.4]]],
[M,7.65,9.26,'s2',.32,'m',1,[['Mas quem NÃO SE INSCREVER...',7.7,9.28]]],
[M,9.26,10.32,'s3',.3,'m',1,[['eu abro EXCEÇÃO!',9.32,10.6]]],
[N,12.29,13.42,'c1',.3,'n',1,[['Aí o VIZINHO dele,',12.32,13.55]]],
[N,13.42,15.78,'c2',.75,'n',1,[['um HOMEM DAS CAVERNAS,',13.44,14.72],['QUEBROU A PAREDE!',14.78,15.95]]],
[C,1.21,3.62,'c3',.35,'c',1,[['MORTE!',1.24,2.05],['VOLTA PRO MEU SOFÁ!',2.24,3.85]]],
[N,16.2,18.72,'c4',.25,'n',1,[['Ela morava com ele fazia',16.22,17.48],['QUARENTA MIL ANOS!',17.5,18.9]]],
[N,18.88,20.3,'c5',.3,'n',1,[['Por isso ele NUNCA MORREU!',18.9,20.55]]],
[M,11.2,13.22,'v1',.35,'m',1,[['Kleber!',11.22,11.86],['AMANHÃ eu venho te buscar!',11.9,13.45]]],
[N,20.62,23.24,'v2',.25,'n',1,[['Só que TODA NOITE',20.66,21.95],['o Kleber MUDA A DATA!',21.97,23.55]]],
[N,23.36,24.5,'v3',.12,'n',1,[['E é por isso que...',23.38,24.5]]]]
json.dump({'SC':SC,'F':F},open('falas.json','w'),ensure_ascii=False)
I={};at=0
for n,d,_ in SC: I[n]=round(at,3); at+=d
for a,b in zip(F,F[1:]):
    e=I[a[3]]+a[4]+a[2]-a[1]; s=I[b[3]]+b[4]
    if s<e+.02: print('ENCOSTA',a[7][0][0],round(s-e,2))
print('dur',round(at,2),I)
