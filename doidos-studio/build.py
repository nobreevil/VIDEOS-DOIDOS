import json,base64,mimetypes,pathlib,re
P=pathlib.Path
icons={}
for i in P('icons').glob('*.svg'):
 s=i.read_text()
 s=re.sub(r'<!--.*?-->','',s,flags=re.S).strip()
 icons[i.stem]=s.replace('<svg','<svg aria-hidden="true" ',1)
assets={}
icons['banner']=P('app/banner.jpg').is_file()
P("dist/server").mkdir(parents=True,exist_ok=True)
for p in P('app').iterdir():
 if not p.is_file() or p.suffix not in {'.js','.css','.html','.ttf','.webmanifest','.svg','.png','.txt'} and p.name!='banner.jpg':continue
 b=p.read_bytes()
 if p.name=='app.js':b=('const icons='+json.dumps(icons)+';\n').encode()+b
 assets['/'+p.name]=[mimetypes.guess_type(str(p))[0] or 'application/octet-stream',base64.b64encode(b).decode()]
P('dist/server/index.js').write_text('const assets='+json.dumps(assets)+';\n'+P('social.js').read_text()+P('server.js').read_text())
