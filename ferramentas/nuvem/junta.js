// junta os pedacos novos com as cenas ja prontas (guardadas), poe o som e grava o video na pasta do episodio
const fs=require('fs'),path=require('path'),{execFileSync:x}=require('child_process'),R=path.join(__dirname,'../..');process.chdir(R);
const P=JSON.parse(fs.readFileSync(__dirname+'/pedido.json')),nov=fs.existsSync('novas')?fs.readdirSync('novas'):[];
if(P.modo==='checa'){fs.writeFileSync(`${P.pasta}/checagem.txt`,nov.filter(f=>f.startsWith('chk')).map(f=>fs.readFileSync('novas/'+f,'utf8')).join('').split('\n').filter(l=>!l.startsWith('CAM')).join('\n'));process.exit(0)}
const FF=require('ffmpeg-static'),G='cenas-prontas/'+(P.previa?'previa':'hd');fs.mkdirSync(G,{recursive:true});
const feitas=new Set(nov.map(f=>f.split('.')[0]));for(const f of fs.readdirSync(G))if(feitas.has(f.split('.')[0]))fs.unlinkSync(`${G}/${f}`);for(const f of nov)fs.copyFileSync('novas/'+f,`${G}/${f}`);
const tt=fs.readFileSync(`${P.pasta}/tempo.js`,'utf8'),sc=JSON.parse(tt.match(/"sc":\s*(\[\[.*?\]\])/)[1]).map(c=>c[0]),tem=fs.readdirSync(G),l=[];
for(const c of sc){const q=tem.filter(f=>f.startsWith(c+'.')).sort();if(!q.length){console.log('FALTA a cena',c);process.exit(1)}l.push(...q)}
fs.writeFileSync('lista.txt',l.map(f=>`file '${G}/${f}'`).join('\n'));const fim=`${P.pasta}/${P.video}${P.previa?'-previa':''}.mp4`;
x(FF,['-v','error','-y','-f','concat','-safe','0','-i','lista.txt','-i',`${P.pasta}/som.m4a`,'-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',fim],{stdio:'inherit'});
let mb=fs.statSync(fim).size/1e6;console.log('MB',mb);
if(mb>96){const D=JSON.parse(tt.match(/"sc":\s*(\[\[.*?\]\])/)[1]).at(-1)[2],k=Math.floor(93*8000/D-200);
for(const n of[1,2])x(FF,['-v','error','-y','-i',fim,'-c:v','libx264','-preset',n===1?'fast':'medium','-b:v',k+'k','-maxrate',k*2+'k','-bufsize',k*4+'k','-pass',''+n,'-pix_fmt','yuv420p',...(n===1?['-an','-f','null','/dev/null']:['-c:a','copy','-movflags','+faststart','f.mp4'])],{stdio:'inherit'});fs.renameSync('f.mp4',fim);console.log('reduzido para',k,'kbps',fs.statSync(fim).size/1e6)}
fs.unlinkSync('lista.txt');
