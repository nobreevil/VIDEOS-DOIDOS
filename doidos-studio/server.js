const ok=(x,status=200)=>Response.json(x,{status,headers:{'cache-control':'no-store'}})
const keyOK=s=>/^[a-z0-9_-]{1,64}$/.test(s)
async function read(b,k,f=null){return (await b.get(k))?.json()??f}
function put(b,k,v){return b.put(k,JSON.stringify(v))}
async function handle(r,e,ctx){
 const u=new URL(r.url),p=u.pathname,b=e.BUCKET,q=u.searchParams,post=r.method==='POST',secret=e.STUDIO_KEY
 const enc=new TextEncoder(),hex=x=>Array.from(new Uint8Array(x),v=>v.toString(16).padStart(2,'0')).join(''),digest=async x=>hex(await crypto.subtle.digest('SHA-256',enc.encode(x)))
 const sid=r.headers.get('Cookie')?.split(/; */).find(x=>x.startsWith('dsid='))?.slice(5)
 let auth=secret&&(r.headers.get('Authorization')==='Bearer '+secret||r.headers.get('Cookie')?.split(/; */).includes('studio='+secret))
 if(post&&r.headers.get('Origin')&&r.headers.get('Origin')!==u.origin)return ok({},403)
 if(p==='/password'&&post&&secret){
  let {invite,password}=await r.json()
  if(typeof password!=='string'||password.length<12||password.length>256)return ok({error:'Use de 12 a 256 caracteres.'},400)
  let user=await read(b,'access/owner')
  if(!user&&(!invite||!e.INVITE_SHA256||!(Date.now()<Number(e.INVITE_UNTIL))||await digest(invite)!==e.INVITE_SHA256))return ok({error:'Use o link privado de ativação para criar sua senha.'},403)
  const salt=user?.salt||crypto.randomUUID(),key=await crypto.subtle.importKey('raw',enc.encode(password),'PBKDF2',false,['deriveBits'])
  const verifier=hex(await crypto.subtle.deriveBits({name:'PBKDF2',salt:enc.encode(salt+secret),iterations:100000,hash:'SHA-256'},key,256))
  if(!user){let created=await b.put('access/owner',JSON.stringify({salt,verifier}),{onlyIf:{etagDoesNotMatch:'*'}});if(!created)return ok({error:'Entre com a senha cadastrada.'},409)}
  else if(verifier!==user.verifier)return ok({error:'Senha incorreta. Se já ativou, use a senha que criou.'},403)
  let session=crypto.randomUUID()
  await put(b,'sessions/'+session,{until:Date.now()+15552000000})
  return okSession(session,15552000)
 }
 function okSession(id,age){let headers=new Headers({'Cache-Control':'no-store'});headers.append('Set-Cookie','dsid='+id+'; Path=/; Secure; HttpOnly; SameSite=Lax; Max-Age='+age);headers.append('Set-Cookie','studio=; Path=/; Secure; HttpOnly; Max-Age=0');return Response.json({ok:true},{headers})}
 if(p==='/logout'&&post){if(/^[a-f0-9-]{36}$/.test(sid))await b.delete('sessions/'+sid);return okSession('',0)}
 if(!auth&&/^[a-f0-9-]{36}$/.test(sid))auth=(await read(b,'sessions/'+sid))?.until>Date.now()
 if(p==='/login'&&post&&auth)return new Response('ok',{headers:{'Set-Cookie':'studio='+secret+'; Path=/; Secure; HttpOnly; SameSite=Lax; Max-Age=15552000'}})
 const path=p==='/'?'/index.html':p
 if(Object.hasOwn(assets,path)&&(!path.endsWith('.jpg')||auth)){
  let [type,data]=assets[path];return new Response(Uint8Array.from(atob(data),c=>c.charCodeAt(0)),{headers:{'Content-Type':type,'Cache-Control':'private,no-store','Referrer-Policy':'no-referrer','X-Frame-Options':'DENY'}})
 }
 if(p==="/ig-file"){let t=q.get("t");if(!/^[a-f0-9-]{36}$/.test(t))return ok({},403);let x=await read(b,"link/"+t);if(!x||x.until<Date.now())return ok({},403);q.set("id",x.id);return handle(new Request(u.origin+(q.has("art")?"/cover":"/media")+"?id="+x.id,{headers:{Authorization:"Bearer "+secret,...(r.headers.has("Range")?{Range:r.headers.get("Range")}:{})}}),e,ctx)}
 if(!auth)return ok({error:'Use a chave de acesso.'},401)
 const id=q.get('id')||'x'
 if(!keyOK(id))return ok({},400)
 let name='video/'+id
 if(p==='/list'){
  let list=await b.list({prefix:'meta/'}),rows=await Promise.all(list.objects.map(async x=>read(b,x.key)))
  return ok({rows:rows.filter(Boolean).sort((a,b)=>b.time-a.time),accounts:await accounts(b,e)})
 }
 if(p==='/meta'&&post){let v=await r.json();if(v.id!==id||!v.title)return ok({},400)
 const old=await read(b,'meta/'+id,{})
 await put(b,'meta/'+id,{...v,posts:old.posts||{}});return ok({saved:true})}
 if(p==='/start'&&post)return ok({upload:(await b.createMultipartUpload(name)).uploadId})
 if(p==='/part'&&post)return ok(await b.resumeMultipartUpload(name,q.get('upload')).uploadPart(+q.get('n'),r.body))
 if(p==='/finish'&&post){let obj=await b.resumeMultipartUpload(name,q.get('upload')).complete(await r.json());return ok({size:obj.size})}
 if(p==='/cover'&&post){await b.put('art/'+id,r.body);return ok({saved:true})}
 if(p==='/media'||p==='/cover'){
  let cover=p==='/cover',range=r.headers.get('range'),obj=await b.get(cover?'art/'+id:name,range?{range:r.headers}:undefined)
  if(!obj)return ok({error:'Arquivo indisponível'},404)
  let h={'Content-Type':cover?'image/jpeg':'video/mp4','Accept-Ranges':'bytes','Cache-Control':'private,no-store','Content-Length':obj.size,'X-Content-Type-Options':'nosniff'}
  if(q.has('download'))h['Content-Disposition']='attachment; filename="'+id+(cover?'.jpg':'.mp4')+'"'
  if(range&&obj.range){let {offset,length}=obj.range;h['Content-Range']='bytes '+offset+'-'+(offset+length-1)+'/'+obj.size;h['Content-Length']=length}
  return new Response(obj.body,{headers:h,status:h['Content-Range']?206:200})
 }
 return social(r,e,ctx,u,id)
}
export default {async fetch(r,e,c){try{return await handle(r,e,c)}catch(err){return ok({error:'Falha na operação. Verifique a conexão e tente novamente.'},500)}}}
