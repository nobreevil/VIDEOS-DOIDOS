import json
K,B,C='kleber','barbeiro','cotinha'
SC=[['p1',1.35],['p2',2.6],['r1',2.85],['r2',2.5],['r3',3.5],['s1',3.3],['s2',2.0],['s3',2.6],['g1',2.75],['g2',2.5],['g3',2.75],['c1',5.1],['c2',4.7],['c3',1.9],['c4',2.4],['f1',3.2],['f2',1.6],['f3',3.9],['f4',4.1],['f5',2.0],['f6',1.5],['k1',4.2],['k2',2.9],['k3',3.0],['k4',5.7]]
# arquivo, inicio, fim, cena, quando, quem (n = narracao, boca parada), volume, legendas
F=[[B,.33,1.55,'p1',.1,'b',1,[['CONTA LOGO, KLEBER!',.36,1.6]]],
[K,.05,2.45,'p2',.12,'k',1,[['Se eu contar...',.08,1.1],['a CIDADE ACABA.',1.15,2.55]]],
[K,2.68,5.36,'r1',.1,'n',1,[['Nessa cidade,',2.7,3.8],['todo SEGREDO vira um BALÃO.',3.85,5.5]]],
[K,5.52,7.86,'r2',.08,'n',1,[['Contou pra alguém?',5.58,6.5],['O balão VAI JUNTO.',6.6,7.95]]],
[K,7.93,11.2,'r3',.08,'n',1,[['E quando TODO MUNDO descobre...',7.98,10.25],['ele ESTOURA.',10.3,11.3]]],
[K,11.46,14.62,'s1',.1,'n',1,[['Aí eu comecei a GUARDAR segredo.',11.5,13.4],['CINCO REAIS cada.',13.55,14.7]]],
[K,14.77,16.55,'s2',.12,'n',1,[['Fiquei RICO em uma manhã.',14.8,16.7]]],
[K,16.76,17.82,'s3',1.3,'k',1,[['De novo ESSE?',16.78,17.95]]],
[K,17.88,20.5,'g1',.08,'n',1,[['Com DEZ balões,',17.9,19.08],['eu andava na PONTA DO PÉ.',19.1,20.6]]],
[K,20.68,22.97,'g2',.08,'n',1,[['Com TRINTA,',20.7,21.58],['botei TIJOLO no bolso.',21.62,23.1]]],
[K,23.07,25.55,'g3',.08,'n',1,[['Com CINQUENTA,',23.1,24.1],['eu me AMARREI NO POSTE.',24.12,25.7]]],
[K,25.7,30.75,'c1',.03,'n',1,[['Aí veio a DONA COTINHA.',25.75,27.45],['Ela faz a SOPA DE JILÓ da cidade',27.5,29.18],['faz CINQUENTA ANOS.',29.2,30.8]]],
[C,.26,3.74,'c2',.12,'c',1,[['Kleber, meu filho...',.28,2.0],['guarda um SEGREDINHO meu?',2.05,3.8]]],
[K,30.86,31.52,'c3',.28,'k',1,[['Ih.',30.88,31.7]]],
[B,1.66,2.64,'c4',.12,'b',1,[['SEGURA ELE!',1.68,2.8]]],
[B,3.0,4.5,'f1',.7,'b',1,[['CONTA, que eles ESTOURAM!',3.03,4.7]]],
[K,31.6,32.36,'f2',.5,'k',1,[['Tá bom.',31.64,32.5]]],
[K,32.44,36.1,'f3',.12,'k',1.08,[['É tudo o MESMO SEGREDO!',32.47,34.1],['Ninguém gosta da SOPA DE JILÓ!',34.12,36.2]]],
[C,3.88,7.68,'f4',.12,'c',1.05,[['Nem EU gosto!',3.92,5.36],['Eu só faço porque achei',5.38,6.5],['que VOCÊS gostavam!',6.52,7.9]]],
[K,36.38,38.88,'k1',1.55,'k',1,[['Primeira vez que essa sopa',36.42,37.6],['SERVIU pra alguma coisa.',37.62,39.0]]],
[K,39.0,41.6,'k2',.12,'n',1,[['E a festa da SOPA',39.02,40.12],['virou a festa do PASTEL.',40.14,41.75]]],
[B,4.6,7.12,'k3',.2,'b',1,[['Kleber...',4.62,5.46],['e ESSE AÍ, é de quem?',5.48,7.3]]],
[K,41.72,44.95,'k4',.1,'k',1,[['Esse é de quem assiste TODO DIA',41.76,43.7],['e NÃO É INSCRITO.',43.72,45.0]]],
[K,45.0,46.8,'k4',3.5,'k',1,[['SE INSCREVE,',45.04,45.88],['que ele ESTOURA.',45.9,47.3]]]]
json.dump({'SC':SC,'F':F},open('falas.json','w'),ensure_ascii=False)
I={};at=0
for n,d in SC: I[n]=at; at+=d
for a,b in zip(F,F[1:]):
    e=I[a[3]]+a[4]+a[2]-a[1]; s=I[b[3]]+b[4]
    if s<e+.04: print('ENCOSTA',a[7][0][0],round(s-e,2))
print('dur',round(at,2))
