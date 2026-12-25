import json,re,sys
sc=json.loads(re.search(r'\{.*\}',open('tempo.js').read(),re.S).group())['sc']
q=[float(x) for x in sys.argv[2].split(',')]; n=sys.argv[1].split(',') if sys.argv[1]!='-' else [s[0] for s in sc]
print(','.join(str(int((a+(b-a)*k)*60)) for c,a,b in sc if c in n for k in q))
