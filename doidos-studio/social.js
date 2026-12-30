
const tt='https://open.tiktokapis.com/v2/',ig='https://graph.instagram.com/',yt='https://www.googleapis.com/'
const providers={
 youtube:['https://accounts.google.com/o/oauth2/v2/auth','https://oauth2.googleapis.com/token','https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly'],
 instagram:['https://www.instagram.com/oauth/authorize','https://api.instagram.com/oauth/access_token','instagram_business_basic,instagram_business_content_publish'],
 tiktok:['https://www.tiktok.com/v2/auth/authorize/',tt+'oauth/token/','user.info.basic,video.publish']
}
async function accounts(b){let a={};await Promise.all(Object.keys(providers).map(async p=>{let t=await read(b,'token/'+p);a[p]={configured:!!await b.head('cfg/'+p),connected:!!t&&(t.until>Date.now()||!!t.refresh),name:t?.name}}));return a}
async function call(url,options){let resp=await fetch(url,options),j=await resp.json().catch(()=>({}));if(!resp.ok||j.error&&j.error.code!=='ok')throw Error('A rede recusou a solicitação. Confira permissões, conta e formato.');return j}
async function social(r,e,ctx,u,id){
let b=e.BUCKET,path=u.pathname,callback=path.startsWith('/oauth/'),p=callback?path.slice(7):u.searchParams.get('p')
if(!Object.hasOwn(providers,p)||(!callback&&r.method!=='POST'))return ok({},404)
let cfg='cfg/'+p,tok='token/'+p,redirect_uri=u.origin+'/oauth/'+p,[auth,endpoint,scope]=providers[p],isTT=p==='tiktok',isIG=p==='instagram'
if(path==='/configure'){let {client,secret}=await r.json();if(!client||!secret)return ok({},400);await put(b,cfg,{client,secret});await b.delete(tok);return ok({})}
if(path==='/disconnect'){await b.delete(tok);return ok({})}
let c=await read(b,cfg);if(!c)return ok({error:'Configure o aplicativo da rede em Contas.'},400)
let client={[isTT?'client_key':'client_id']:c.client}
if(path==='/connect'){let state=crypto.randomUUID();await put(b,'oauth/'+state,{p,time:Date.now()});return ok({url:auth+'?'+new URLSearchParams({...client,redirect_uri,scope,response_type:'code',state,...(p==='youtube'?{access_type:'offline',prompt:'consent'}:{})})})}
let t=await read(b,tok)
try{
if(callback||t&&t.until<Date.now()+60000){
 let params={...client,client_secret:c.secret}
 if(callback){let state=u.searchParams.get('state');if(!/^[0-9a-f-]{36}$/.test(state))return ok({},403);let key='oauth/'+state,s=await read(b,key);if(s?.p!==p||Date.now()-s.time>900000)return ok({},403);await b.delete(key);Object.assign(params,{grant_type:'authorization_code',code:u.searchParams.get('code'),redirect_uri})}
 else if(t.refresh)Object.assign(params,{grant_type:'refresh_token',refresh_token:t.refresh})
 else return ok({error:'Reconecte a conta.'},400)
 let z=await call(endpoint,{method:'POST',body:isIG?Object.entries(params).reduce((a,[k,v])=>{a.append(k,v);return a},new FormData()):new URLSearchParams(params)})
 if(!z.access_token)throw Error()
 t={access:z.access_token,refresh:z.refresh_token||(!callback?t?.refresh:null),until:Date.now()+(z.expires_in||3600)*1000,name:callback?p:t.name}
 if(callback){
 let headers={Authorization:'Bearer '+t.access}
 if(isIG){let me=await call(ig+'me?fields=user_id,username',{headers});t.uid=me.user_id||z.user_id;t.name=me.username}
 else if(isTT)t.name=(await call(tt+'user/info/?fields=display_name',{headers})).data.user.display_name
 else t.name=(await call(yt+'youtube/v3/channels?part=snippet&mine=true',{headers})).items[0].snippet.title
 }
 await put(b,tok,t)
 if(callback)return Response.redirect(u.origin+'/?contas=1',303)
}
if(!t)return ok({error:'Conecte a conta.'},400)
let headers={Authorization:'Bearer '+t.access},post=(url,data)=>call(url,{method:'POST',headers:{...headers,'Content-Type':'application/json; charset=UTF-8'},body:JSON.stringify(data)})
if(path==='/creator'&&isTT)return ok((await post(tt+'post/publish/creator_info/query/',{})).data)
if(path!='/publish')return ok({},404)
let v=await read(b,'meta/'+id),file='video/'+id,obj=await b.head(file),size=obj.size,o=await r.json(),result
if(isTT){
 let chunk=size>64000000?16000000:size,count=Math.floor(size/chunk)
 let init=(await post(tt+'post/publish/video/init/',{post_info:{title:v.tiktok,privacy_level:o.privacy,disable_comment:o.disable_comment,disable_duet:o.disable_duet,disable_stitch:o.disable_stitch,video_cover_timestamp_ms:0},source_info:{source:'FILE_UPLOAD',video_size:size,chunk_size:chunk,total_chunk_count:count}})).data
 for(let i=0;i<count;i++){let offset=i*chunk,length=i===count-1?size-offset:chunk;let part=await b.get(file,{range:{offset,length}});let x=await fetch(init.upload_url,{method:'PUT',headers:{'Content-Type':'video/mp4','Content-Length':length,'Content-Range':'bytes '+offset+'-'+(offset+length-1)+'/'+size},body:part.body});if(!x.ok)throw Error()}
 result='Enviado para processamento · '+init.publish_id
}else if(isIG){
 let k='reel/'+id,pending=await read(b,k)
 if(!pending||pending.until<Date.now()||pending.access!==t.uid||pending.caption!==v.instagram){
 let token=crypto.randomUUID(),url=u.origin+'/ig-file?t='+token,until=Date.now()+3600000
 await put(b,'link/'+token,{id,until})
 let a=await call(ig+t.uid+'/media',{method:'POST',headers,body:new URLSearchParams({media_type:'REELS',video_url:url,cover_url:url+'&art=1',caption:v.instagram})})
 pending={id:a.id,until,access:t.uid,caption:v.instagram};await put(b,k,pending)
 }
 let state=await call(ig+pending.id+'?fields=status_code',{headers})
 if(state.status_code==='IN_PROGRESS')return ok({error:'Instagram está processando. Confirme de novo em um minuto para concluir.'},409)
 if(state.status_code!=='FINISHED'){await b.delete(k);throw Error()}
 let published=await call(ig+t.uid+'/media_publish',{method:'POST',headers,body:new URLSearchParams({creation_id:pending.id})})
 await b.delete(k);result='Reel enviado · '+published.id
}else{
 let start=await fetch(yt+'upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',{method:'POST',headers:{...headers,'Content-Type':'application/json','X-Upload-Content-Length':size,'X-Upload-Content-Type':'video/mp4'},body:JSON.stringify({snippet:{title:v.title,description:v.description+'\n\n'+v.hash,tags:v.tags.split(',').map(x=>x.trim()).filter(Boolean),categoryId:'1'},status:{privacyStatus:o.privacy,selfDeclaredMadeForKids:!!o.kids}})})
 if(!start.ok||!start.headers.get('location'))throw Error()
 let video=await call(start.headers.get('location'),{method:'PUT',headers:{'Content-Type':'video/mp4','Content-Length':size},body:(await b.get(file)).body})
 result='Vídeo enviado · '+video.id
 if(v.w>v.h||v.duration>180)try{await call(yt+'upload/youtube/v3/thumbnails/set?uploadType=media&videoId='+video.id,{method:'POST',headers:{...headers,'Content-Type':'image/jpeg'},body:(await b.get('art/'+id)).body})}catch{result+=' · Aplique a capa no YouTube Studio'}
}
let latest=await read(b,'meta/'+id);latest.posts={...latest.posts,[p]:result};await put(b,'meta/'+id,latest);return ok({message:result})
}catch{return ok({error:'Não foi possível confirmar. Verifique a conta na rede antes de repetir o envio.'},502)}
}
