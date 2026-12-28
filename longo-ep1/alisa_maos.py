# Tira os trancos das maos: le o giro de cada mao em cada quadro e alisa so onde ela vira rapido demais.
# uso: MAOS=/tmp/maos.txt node render.js /tmp/lixo todos 4 && python3 alisa_maos.py /tmp/maos.txt   -> grava maos.json
import json, sys
import numpy as np
SC = json.load(open('falas.json'))['SC']; LIM, FMAX = 11., .16   # graus e abertura dos dedos por quadro
CORTES = [int(np.ceil(x[1]*60-1e-6)) for x in SC]
D = {}
for arq in sys.argv[1:]:
    for l in open(arq):
        f, n, e, d, *_ = json.loads(l); D.setdefault(n+'0', {})[f] = e; D.setdefault(n+'1', {})[f] = d
def ang(a, b): return np.degrees(2*np.arccos(np.clip(np.abs((a*b).sum(-1)), 0, 1)))
def normal(q): return q/np.linalg.norm(q, axis=-1, keepdims=True)
def trechos(fs):
    a = fs[0]; p = a
    for f in fs[1:]+[None]:
        if f != p+1 or f in S: yield a, p; a = f
        p = f
S = set(CORTES); SAI = {}; antes = depois = 0; piores = []
for k, T in D.items():
    for a, b in trechos(sorted(T)):
        if b-a < 3: continue
        semd = any(x is None for f in range(a, b+1) for x in T[f][4:])   # dedos sem medida: alisa so o giro
        M = np.array([T[f][:4]+[0, 0] if semd else T[f] for f in range(a, b+1)], float); Q = normal(M[:, :4]); F = M[:, 4:]; n = len(Q)
        for i in range(1, n):
            if (Q[i]*Q[i-1]).sum() < 0: Q[i] = -Q[i]
        va = ang(Q[1:], Q[:-1]); vf = np.abs(F[1:]-F[:-1]).max(1); antes += int((va > 25).sum())
        if va.max() <= LIM and vf.max() <= FMAX: continue
        q, f = Q, F
        for sg in (3, 4.5, 6, 8, 11):   # janela cresce ate o giro ficar natural
            r = int(sg*2.6); w = np.exp(-.5*(np.arange(-r, r+1)/sg)**2); w /= w.sum()
            def al(X): return np.stack([np.convolve(np.pad(X[:, j], r, 'edge'), w, 'valid') for j in range(X.shape[1])], 1)
            q0 = al(Q); f0 = al(F); q0 = normal(q0)
            # peso: cheio perto do tranco atual, zero longe dele
            ruim = np.zeros(n); vq = ang(q[1:], q[:-1]); vv = np.abs(f[1:]-f[:-1]).max(1)
            for i in np.where((vq > LIM) | (vv > FMAX))[0]: ruim[max(0, i-r):i+r+2] = 1
            if not ruim.any(): break
            m = 6; g = np.convolve(np.pad(ruim, 2*m, 'edge'), np.ones(4*m+1)/(4*m+1), 'valid'); g = np.clip(g*1.0, 0, 1); g = np.maximum(g, ruim*0+g)[:, None]; g = g*g*(3-2*g)
            q = normal(q*(1-g)+q0*np.sign((q*q0).sum(1, keepdims=True))*g); f = f*(1-g)+f0*g
        vq = ang(q[1:], q[:-1]); depois += int((vq > 25).sum()); piores.append((round(float(vq.max()), 1), k, a+int(vq.argmax())+1))
        dif = (ang(q, Q) > .8) | (np.abs(f-F).max(1) > .01)
        for i in np.where(dif)[0]: SAI.setdefault(k, {})[a+int(i)] = [round(float(x), 4) for x in q[i]]+([None, None] if semd else [round(float(x), 4) for x in f[i]])
json.dump(SAI, open('maos.json', 'w'), separators=(',', ':'))
fs = sorted({f for t in SAI.values() for f in t})
json.dump(fs, open('/tmp/muda.json', 'w'))
print('viradas de mais de 25 graus num quadro: antes', antes, 'depois', depois, '| quadros mexidos', len(fs)); print('piores', sorted(piores, reverse=True)[:12])
