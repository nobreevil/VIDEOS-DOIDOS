import json
K,K2,E='kleber','kleber2','elon'
SC=[['p1',2.2],['p2',2.0],['p3',1.15],['p4',1.95],['c1',4.75],['c3',3.35],['c4',3.3],['c6',2.8],['c7',3.0],['m1',2.4],['m2',2.4],['m3',2.5],['m4',3.75],['m5',1.35],['m6',2.6],['m7',2.3],['m8',2.2],['m9',2.9],['m10',3.4],['m11',1.7],['f1',2.75],['f2',2.1],['f3',3.1],['f4',4.3],['f5',1.6],['f6',2.7],['f7',3.7],['f8',6.9]]
# arquivo, inicio, fim, cena, quando, quem (n = narracao, boca parada), volume, legendas
F=[[E,.03,1.47,'p2',.45,'e',1,[['EU COMPREI ESTE LUGAR!',.05,1.6]]],
[K,.03,.56,'p3',.42,'k',1,[['Por quê?',.05,.75]]],
[E,2.15,3.57,'p4',.32,'e',1,[['...Sentei no CELULAR.',2.18,3.7]]],
[K,1.47,4.05,'c1',.2,'n',1,[['O ELON MUSK comprou',1.5,2.62],['meu apartamento SEM QUERER.',2.64,4.2]]],
[K,4.73,6.05,'c1',3.2,'n',1,[['E NÃO DAVA pra devolver.',4.75,6.2]]],
[E,4.10,5.53,'c3',.12,'e',1,[['Agora EU SOU O DONO!',4.13,5.65]]],
[E,5.69,7.23,'c3',1.68,'e',1,[['Quem manda aqui SOU EU!',5.72,7.35]]],
[E,7.79,8.94,'c7',.35,'e',1,[['Isso é de QUANDO?',7.82,9.05]]],
[K,6.75,7.54,'c7',1.95,'k',1,[['De SEMPRE.',6.78,7.7]]],
[K,8.17,9.49,'m4',.25,'k',1,[['O robô pediu DEMISSÃO.',8.2,9.65]]],
[K,9.96,11.6,'m4',1.95,'k',1,[['Ele tinha UM DIA de vida.',9.98,11.75]]],
[E,9.41,11.88,'m9',.25,'e',1,[['PRONTO!',9.44,10.2],['NUNCA MAIS vou ver essa louça!',10.22,12.0]]],
[K,12.26,13.07,'m10',2.25,'k',1,[['Faltou ESSA.',12.28,13.3]]],
[E,12.13,14.42,'f1',.2,'e',1.05,[['CHEGA!',12.15,12.88],['EU VOU MORAR EM MARTE!',12.9,14.55]]],
[E,16.40,16.90,'f3',.35,'n',.35,[]],
[E,14.85,16.12,'f3',1.45,'e',1,[['Finalmente...',14.88,16.3]]],
[E,17.05,19.14,'f4',.45,'e',1,[['Um planeta INTEIRO',17.08,18.25],['SÓ MEU!',18.27,19.3]]],
[E,19.49,19.84,'f4',3.65,'e',.8,[]],
[E,20.0,21.27,'f5',.22,'e',1,[['NÃÃÃO!',20.03,21.3]]],
[K2,.03,3.42,'f8',.3,'k',1,[['Quem CURTE e SE INSCREVE',.05,1.82],['NUNCA MAIS lava louça.',1.84,3.45]]],
[K2,3.95,6.07,'f8',4.0,'k',1,[['Quem SÓ OLHA...',3.98,5.12],['lava a MINHA.',5.2,6.6]]]]
json.dump({'SC':SC,'F':F},open('falas.json','w'),ensure_ascii=False)
I={};at=0
for n,d in SC: I[n]=at; at+=d
for a,b in zip(F,F[1:]):
    e=I[a[3]]+a[4]+a[2]-a[1]; s=I[b[3]]+b[4]
    if s<e+.04: print('ENCOSTA',a[3],b[3],round(s-e,2))
print('dur',round(at,2))
