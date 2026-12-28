import json
K,Gr='kleber','grito'
SC=[['a1',3.9],['a2',2.3],['a3',1.4],['a4',4.6],['a5',2.5],['b1',6.3]]
# arquivo, inicio, fim, cena, quando, quem mexe a boca (g = voz do telefone), volume, legendas
F=[[K,.08,2.6,'a1',1.05,'k',1,[['Esse telefone nem tá LIGADO na tomada.',.08,2.8]]],
[K,4.05,5.05,'a2',1.02,'k',1,[['E EU NÃO LIGO.',4.06,5.3]]],
[Gr,.08,3.98,'a4',.38,'g',1.1,[['KLEBER! SOU EU!',.08,1.7],['VOCÊ!',1.76,2.5],['DAQUI A DEZ MINUTOS!',2.56,4.1]]],
[K,6.2,8.16,'a5',.42,'k',1,[['Impossível.',6.24,7.3],['EU NÃO GRITO.',7.36,8.3]]]]
json.dump({'SC':SC,'F':F},open('falas.json','w'),ensure_ascii=False)
I={};at=0
for n,d in SC: I[n]=at; at+=d
for a,b in zip(F,F[1:]):
    e=I[a[3]]+a[4]+a[2]-a[1]; s=I[b[3]]+b[4]
    if s<e+.04: print('ENCOSTA',a[3],b[3],round(s-e,2))
print('dur',round(at,2))
