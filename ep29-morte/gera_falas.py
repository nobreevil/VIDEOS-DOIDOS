import json
N,M,K,C,P='narrador','morte','kleber','caverna','paraq'
SC=[['g1',1.3],['g2',1.25],['g3',1.55],['r1',2.4],['r2',2.0],['r3',1.8],['r4',1.8],['r5',2.05],['r6',.9],['p1',1.1],['p2',1.15],['q1',1.75],['q2',1.25],['q3',1.9],['s1',1.4],['s2',1.55],['s3',1.25],['c1',1.15],['c2',2.4],['c3',2.5],['c4',2.6],['c5',1.5],['v1',2.15],['v2',2.65],['v3',1.15]]
# arquivo, inicio, fim, cena, quando, quem, volume, legendas
F=[[N,0,3.52,'g1',0,'n',1,[['A MORTE veio buscar',.05,1.15],['o Kleber no DIA ERRADO!',1.15,2.6],['E olha NO QUE DEU!',2.62,3.9]]],
[M,.03,2.32,'r1',.06,'m',1,[['KLEBER!',.05,.75],['CHEGOU A SUA HORA!',.86,2.4]]],
[K,.28,1.95,'r2',.12,'k',1.05,[['Aqui tá escrito AMANHÃ.',.32,2.15]]],
[M,3.5,4.98,'r3',.28,'m',1.1,[['...Posso dormir no sofá?',3.52,5.05]]],
[N,3.96,7.72,'r4',.03,'n',1,[['E a Morte tem UMA regra:',4.0,5.62],['ela NUNCA leva',5.7,6.76],['quem HOSPEDA ela!',6.8,7.8]]],
[K,3.02,3.62,'r6',.2,'k',1.05,[['Quer pizza?',3.02,3.75]]],
[N,7.95,11.95,'p1',.05,'n',1,[['Ela AMOU!',8.1,9.07],['LARGOU O EMPREGO!',9.09,10.15],['E aí NINGUÉM MAIS MORRIA!',10.22,12.1]]],
[P,.18,1.38,'q2',.0,'p',.9,[['AAAAAAH!',.2,1.35]]],
[P,2.03,3.02,'q3',.68,'p',1,[['DE NOVO!',2.06,3.1]]],
[M,5.86,7.24,'s1',.04,'m',1,[['Tô de FOLGA!',5.9,7.3]]],
[M,7.65,10.32,'s2',.06,'m',1,[['Mas quem NÃO SE INSCREVER...',7.7,9.2],['eu abro EXCEÇÃO!',9.32,10.45]]],
[N,12.29,15.78,'c1',.02,'n',1,[['Aí o VIZINHO dele,',12.32,13.4],['um HOMEM DAS CAVERNAS,',13.44,14.72],['QUEBROU A PAREDE!',14.78,16.0]]],
[C,1.21,3.62,'c3',.04,'c',1,[['MORTE!',1.24,2.05],['VOLTA PRO MEU SOFÁ!',2.24,3.7]]],
[N,16.2,18.72,'c4',.04,'n',1,[['Ela morava com ele fazia',16.22,17.48],['QUARENTA MIL ANOS!',17.5,18.8]]],
[N,18.88,20.3,'c5',.03,'n',1,[['Por isso ele NUNCA MORREU!',18.9,20.4]]],
[M,11.2,13.22,'v1',.08,'m',1,[['Kleber!',11.22,11.86],['AMANHÃ eu venho te buscar!',11.9,13.4]]],
[N,20.62,23.24,'v2',.02,'n',1,[['Só que TODA NOITE',20.66,21.95],['o Kleber MUDA A DATA!',21.97,23.35]]],
[N,23.36,24.5,'v3',.03,'n',1,[['E é por isso que...',23.38,24.5]]]]
json.dump({'SC':SC,'F':F},open('falas.json','w'),ensure_ascii=False)
I={};at=0
for n,d in SC: I[n]=round(at,3); at+=d
for a,b in zip(F,F[1:]):
    e=I[a[3]]+a[4]+a[2]-a[1]; s=I[b[3]]+b[4]
    if s<e+.02: print('ENCOSTA',a[7][0][0],round(s-e,2))
print('dur',round(at,2),I)
