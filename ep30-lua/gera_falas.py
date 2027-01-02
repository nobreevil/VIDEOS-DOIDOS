import json
N,Lu,Fo='narrador','lua','fone'
SC=[['g1',3.25],['g2',1.15],['g3',2.25],['g4',2.05],['b1',2.8],['b2',1.2],['b3',2.72],['b4',1.2],['c1',3.15],['c2',1.95],['c2b',1.25],['c3',1.9],['d1',2.05],['d2',1.75],['d3',1.35],['d4',2.0],['d5',1.5],['d5b',2.05],['d6',3.35],['d7',2.7],['e1',1.1],['e1b',2.45],['e2',1.75],['e2b',1.15],['e3',3.6],['e3b',1.15],['e4',1.55],['e4b',1.95],['f1',1.95],['f1b',1.4],['f2',1.72],['f3',.95]]
SC=[[a,b,1] for a,b in SC]
# arquivo, inicio, fim, cena, quando, quem, volume, legendas
F=[[N,0,.86,'g1',0,'n',1,[['Nesse mundo,',0,.9]]],
[N,1.01,3.25,'g1',.95,'n',1,[['todo mundo dorme',1.03,1.95],['às DEZ em ponto!',1.95,3.35]]],
[N,3.55,4.54,'g2',.08,'n',1,[['A Lua canta...',3.57,4.6]]],
[N,4.75,6.80,'g3',.06,'n',1,[['e a cidade inteira',4.77,5.66],['APAGA!',5.66,6.9]]],
[N,7.32,9.23,'g4',.06,'n',1,[['Ninguém NUNCA viu a noite.',7.34,9.3]]],
[N,9.79,11.25,'b1',.05,'n',1,[['Todo mundo acorda cansado.',9.81,11.3]]],
[N,11.35,12.51,'b1',1.58,'n',1,[['E com a mão MACHUCADA!',11.37,12.57]]],
[N,12.63,13.70,'b2',.05,'n',1,[['A gente acha normal.',12.65,13.78]]],
[N,14.03,16.64,'b3',.05,'n',1,[['E todo dia a Lua tá',14.05,15.35],['um pouquinho MAIOR.',15.35,16.7]]],
[N,16.90,18.0,'b4',.06,'n',1,[['A gente acha BONITO.',16.92,18.04]]],
[N,18.36,20.01,'c1',.1,'n',1,[['Só que ontem eu tava de FONE',18.38,20.05]]],
[N,20.25,21.52,'c1',1.84,'n',1,[['e não ouvi a música.',20.27,21.56]]],
[N,22.02,22.70,'c2',.1,'n',1,[['Dez e um...',22.04,22.85]]],
[N,23.06,23.93,'c2',1.0,'n',1,[['meu pai levantou.',23.08,24.0]]],
[N,24.19,25.17,'c2b',.12,'n',1,[['De olho FECHADO.',24.21,25.3]]],
[N,25.54,27.12,'c3',.15,'n',1,[['A rua INTEIRA levantou!',25.56,27.25]]],
[N,27.38,30.99,'d1',.05,'n',1,[['Meu pai não levanta nem',27.4,28.35],['pra pegar o CONTROLE...',28.35,29.38],['e tava puxando uma CORDA!',29.38,31.08]]],
[N,31.29,32.40,'d3',.1,'n',1,[['Aí eu olhei pra cima.',31.31,32.5]]],
[N,32.65,34.36,'d4',.1,'n',1,[['A corda tava amarrada',32.67,33.68],['na LUA.',33.68,34.5]]],
[N,34.70,38.02,'d5',.1,'n',1,[['Ela não tava crescendo...',34.72,36.1],['a GENTE que tava',36.1,36.95],['puxando ela pra CÁ!',36.95,38.08]]],
[N,38.25,40.20,'d6',.08,'n',1,[['Sozinha,',38.27,38.98],['ela não sai do lugar.',38.98,40.25]]],
[N,40.41,41.51,'d6',2.15,'n',1,[['Por isso ela CANTA.',40.43,41.58]]],
[N,41.87,43.12,'d7',.10,'n',1.1,[['E ela tava com FOME.',41.89,43.2]]],
[N,43.57,44.54,'e1',.08,'n',1.1,[['Eu fechei o olho,',43.59,44.58]]],
[N,44.77,45.67,'e1b',.04,'n',1.1,[['peguei a corda...',44.79,45.78]]],
[N,45.90,47.20,'e1b',1.10,'n',1.1,[['e fingi que tava dormindo.',45.92,47.24]]],
[Fo,0,1.25,'e2',.45,'f',1.15,[['BATERIA FRACA.',.02,1.3]]],
[Lu,0,.85,'e3',.55,'l',1.1,[['Téo...',.0,1.1]]],
[Lu,1.48,3.25,'e3',1.70,'l',1.1,[['por que você tá ACORDADO?',1.5,3.36]]],
[Fo,1.97,2.84,'e4',.12,'f',1.15,[['DESLIGANDO.',1.99,3.2]]],
[N,47.60,49.38,'f1',.1,'n',1,[['Nossa, dormi TÃO bem!',47.62,49.42]]],
[N,49.47,50.72,'f1b',.07,'n',1,[['Só acordei cansado...',49.49,50.78]]],
[N,50.83,52.50,'f2',.03,'n',1,[['Comenta aí se VOCÊ',50.85,51.66],['também acordou!',51.66,52.5]]],
[N,52.64,53.57,'f3',0,'n',1,[['Até porque...',52.66,53.58]]]]
json.dump({'SC':SC,'F':F},open('falas.json','w'),ensure_ascii=False)
I={};at=0
for n,d,_ in SC: I[n]=round(at,3); at+=d
for a,b in zip(F,F[1:]):
    e=I[a[3]]+a[4]+a[2]-a[1]; s=I[b[3]]+b[4]
    if s<e+.0: print('ENCOSTA',a[7][0][0],round(s-e,2))
print('dur',round(at,2),round(at*60),I)
