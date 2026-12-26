import * as T from 'three'
import { mesh, gel } from './gel.js'

const padrao = `
float rede(vec2 p,float t){
 p+=.28*sin(p.yx*1.31+t)+.14*cos(p.yx*2.7-t);
 vec3 q=vec3(p.x,p.y,p.x*.87+p.y*.71);
 float a=length(.45*sin(q+sin(q.yzx+t))+.42*cos(q.zxy-.4*t));
 float b=length(.45*sin(q*.92+cos(q.yzx-t))+.42*cos(q.zxy+.6*t));
 return .024/(.024+abs(a-.67))+.021/(.021+abs(b-.55));
}
`
export function piscina(cena) {
  const tempo = { value: 0 }
  const agua = new T.ShaderMaterial({
    uniforms: { tempo },
    vertexShader: `varying vec2 q;varying float dist;
 void main(){q=position.xy;vec4 p=modelViewMatrix*vec4(position,1.);dist=-p.z;gl_Position=projectionMatrix*p;}`,
    fragmentShader: `
 varying vec2 q; varying float dist;
 uniform float tempo;
 ${padrao}
 void main(){
 float t=tempo*.51;
 vec2 p=q*1.7;
 float c=rede(p,t);
 vec3 col=mix(vec3(.026,.45,.72),vec3(.035,.83,.83),.52+.23*sin(q.y*.84+q.x*.6+t)+.17*cos(q.x*.7+t));
 col+=vec3(.35,.26,.16)*c;
 col+=vec3(.055,.042,.033)*sin(q.y*6.+3.*sin(q.x*1.5+t)+t)*smoothstep(11.,32.,dist);
 col=mix(col,vec3(.91,.89,1.),smoothstep(12.,55.,dist));
 gl_FragColor=vec4(pow(col,vec3(2.2)),1.);
 }`,
  })
  mesh(cena, new T.PlaneGeometry(300, 300), agua, 0, -2.35).rotation.x =
    -Math.PI / 2
  return tempo
}

export function cristal(cor, tempo) {
  const pos = { value: new T.Vector3() }
  const mat = new T.ShaderMaterial({
    uniforms: {
      tempo,
      pos,
      tinta: { value: new T.Color(cor).convertLinearToSRGB() },
    },
    vertexShader: `
 varying vec3 local,world,N;
 void main(){
 local=position;
 vec4 w=modelMatrix*vec4(position,1.);
 world=w.xyz;
 N=mat3(modelMatrix)*normal;
 gl_Position=projectionMatrix*viewMatrix*w;
 }`,
    fragmentShader: `
 varying vec3 local,world,N;
 uniform vec3 pos,tinta;
 uniform float tempo;
 ${padrao}
 void main(){
 vec3 n=normalize(N);
 vec3 v=normalize(cameraPosition-world);
 float luz=rede(vec2(local.x,world.z)*3.6,tempo*.83);
 vec2 q=abs(local.xz);
 float orla=max(q.x/.645,q.y/1.48);
 float d=distance(pos.xz,world.xz);
 float faixa=.5+.5*cos(12.*q.x);
 vec3 cor=mix(tinta*tinta*.76,tinta, .29+.24*faixa+.13*sin(world.z*3.)+.23*luz);
 cor+=vec3(.18,.24,.32)*(.5+.5*faixa)+sqrt(tinta)*luz*.27;
 cor+=.25*smoothstep(.7,1.,orla)*sqrt(tinta);
 cor+=vec3(.48,.54,.68)*(1.-smoothstep(.004,.031+fwidth(orla),abs(orla-.815)));
 cor+=.18*sqrt(tinta)*exp(-2.*d)*cos(9.*d-tempo*12.);
 // Reflexo elíptico do corpo deslocado pela direção de visão.
 vec2 delta=world.xz-pos.xz;
 vec2 dir=normalize(v.xz+vec2(.0001));
 float proj=dot(delta,dir);
 float mancha=length(vec2(length(delta-proj*dir), (proj-.46-.3*pos.y)*.47));
 cor=mix(cor,tinta*tinta,.54*(1.-smoothstep(.04,.63,mancha))*max(n.y,0.));
 cor+=vec3(.5,.61,.8)*pow(1.-max(dot(n,v),0.),5.)*.49;
 cor*=.53+.41*max(n.y,0.);
 cor+=vec3(.85,.96,1.)*pow(max(0.,dot(reflect(-v,n),normalize(vec3(-.35,.8,-.6)))),26.);
 gl_FragColor=vec4(pow(cor,vec3(2.2)),1.);
 }`,
  })
  return mat
}
export function palacio(cena, fim, branco, ouro) {
  const ceu = new T.ShaderMaterial({
    side: T.BackSide,
    depthWrite: false,
    vertexShader: `varying vec3 d;
 void main(){ d=position;
 gl_Position=projectionMatrix*viewMatrix*vec4(cameraPosition+position,1.);}`,
    fragmentShader: `varying vec3 d;
 void main(){
 vec3 v=normalize(d);
 vec3 c=mix(vec3(1.,.84,.83),vec3(.14,.57,.94),smoothstep(-.03,.27,v.y));
 c+=vec3(.44,.32,.16)*pow(max(dot(v,normalize(vec3(-.25,.19,-1.))),0.),38.);
 gl_FragColor=vec4(pow(c,vec3(2.2)),1.);
 }`,
  })
  mesh(cena, new T.SphereGeometry(135, 32, 16), ceu)
  // Fileiras de pérolas e arcos concêntricos no fundo da arena.
  const perola = new T.SphereGeometry(0.23, 16, 12)
  for (let i = 0; i < 31; i++) {
    const a = (Math.PI * i) / 30
    mesh(
      cena,
      perola,
      i % 3 === 0 ? ouro : branco,
      5.23 * Math.cos(a),
      3.07 + 5.23 * Math.sin(a),
      -11,
    )
  }
  for (let k = 0; k < 3; k++)
    mesh(
      cena,
      new T.TorusGeometry(6.3 + k * 0.74, 0.12, 10, 84),
      k === 1 ? ouro : branco,
      0,
      3,
      -13 - k,
    )
  const arco = new T.TorusGeometry(3, 0.41, 18, 64, Math.PI)
  const friso = new T.TorusGeometry(2.59, 0.052, 8, 56, Math.PI)
  const joia = new T.SphereGeometry(0.33, 20, 12)
  const pilar = new T.CylinderGeometry(0.42, 0.55, 5, 24)
  const confins = gel('#39dff6')
  for (const s of [-1, 1]) {
    for (let z = -10; z < fim + 12; z += 6) {
      const x = s * 8
      mesh(cena, arco, branco, x, 1, z).rotation.y = Math.PI / 2
      mesh(cena, friso, ouro, x, 1, z).rotation.y = Math.PI / 2
      mesh(cena, pilar, branco, x, -1.5, z + 3)
      mesh(cena, joia, confins, x - s * 0.35, 1, z + 3)
    }
    for (let y of [1, 4.2]) {
      mesh(
        cena,
        new T.BoxGeometry(0.88, 0.4, fim + 26),
        branco,
        s * 8,
        y,
        fim / 2,
      )
      mesh(
        cena,
        new T.BoxGeometry(0.92, 0.064, fim + 26),
        ouro,
        s * 8,
        y + 0.08,
        fim / 2,
      )
    }
  }
  for (let x = -18; x <= 18; x += 6) {
    mesh(cena, arco, branco, x, 1, -10)
    mesh(cena, friso, ouro, x, 1, -10)
    mesh(cena, pilar, branco, x + 3, -1.5, -10)
  }
  for (const [raio, tubo, mat] of [
    [4.6, 0.43, branco],
    [4.13, 0.08, ouro],
    [3.9, 0.045, confins],
  ]) {
    mesh(cena, new T.TorusGeometry(raio, tubo, 16, 100), mat, 0, 3.07, -11)
  }
  // Bolas de vidro suspensas acima da água.
  const rosa = gel('#ff99d6')
  for (let k = 0; k < 80; k++) {
    const lado = k % 2 ? -1 : 1
    const b = mesh(
      cena,
      joia,
      [rosa, confins, ouro, branco][k % 4],
      lado * (6.92 + 0.71 * Math.cos(k * 46)),
      1.7 + 2.7 * Math.sin(k * 9),
      -8 + k * 0.72,
    )
    b.scale.setScalar(0.25 + 0.56 * (0.5 + 0.5 * Math.cos(k * 1.9)))
  }
}
