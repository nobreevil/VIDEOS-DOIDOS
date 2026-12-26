import * as T from 'three'
import { elenco } from './corrida.js'

export function mesh(parent, geo, mat, x = 0, y = 0, z = 0) {
  const obj = new T.Mesh(geo, mat)
  obj.position.set(x, y, z)
  parent.add(obj)
  return obj
}
// Verniz com reflexos de estúdio em espaço de câmera, bordas Fresnel e
// transmissão aproximada por cor interna. O rosto acompanha a superfície.
export function gel(cor, rosto = null) {
  return new T.ShaderMaterial({
    defines: rosto ? { FACE: 1 } : {},
    uniforms: {
      tinta: { value: new T.Color(cor).convertLinearToSRGB() },
      mapa: { value: rosto },
    },
    vertexShader: `
 varying vec3 n,v,p;
 void main(){
 p=position;
 n=normalMatrix*normal;
 vec4 pt=modelViewMatrix*vec4(p,1.);
 v=-pt.xyz;
 gl_Position=projectionMatrix*pt;
 }`,
    fragmentShader: `
 uniform vec3 tinta;
 uniform sampler2D mapa;
 varying vec3 n,v,p;
 float shine(vec3 r, vec3 l,float e){
 return pow(max(dot(r,normalize(l)),0.),e);
 }
 void main(){
 vec3 N=normalize(n), V=normalize(v);
 vec3 r=reflect(-V,N);
 float d=clamp(dot(N,V),0.,1.);
 float base=clamp(0.5-N.y,0.,1.);
 vec3 c=mix(tinta*tinta*.77,tinta*1.18,.22+.75*d);
 c+=vec3(.22,.32,.44)*max(N.y,0.)*d;
 c+=tinta*.58*pow(base,4.)+vec3(.85,.82,.36)*pow(base,6.)*d*.65;
 c+=.23*exp(-pow(abs(d-.28)*12.,2.))*tinta;
 c=mix(c,vec3(1.,.97,1.),.88*pow(1.-d,3.));
 c+=vec3(1.,.98,.94)*(shine(r,vec3(-.6,.71,.2),50.)*1.7+
 shine(r,vec3(.5,.8,-.45),16.)*.94+shine(r,vec3(.85,.38,.22),95.)+
 shine(r,vec3(-.5,.55,.5),300.));
 c+=vec3(.7,.88,1.)*smoothstep(.92,.99,abs(r.x))*smoothstep(-.45,.45,r.y+.35)*.57;
 #ifdef FACE
 vec2 uv=clamp(p.xy*.5+.5,0.,1.);
 vec4 face=texture2D(mapa,uv);
 if(p.z>0.) c=mix(c,face.rgb,face.a);
 #endif
 gl_FragColor=vec4(c,1.);
 }`,
  })
}
function expressao(ctx, medo, blink, ganhou, travesso) {
  ctx.clearRect(0, 0, 512, 512)
  const oval = (x, y, a, b, c) => {
    ctx.fillStyle = c
    ctx.beginPath()
    ctx.ellipse(x, y, a, b, 0, 0, Math.PI * 2)
    ctx.fill()
  }
  const tinta = '#230f32'
  for (const lado of [-1, 1]) {
    ctx.save()
    ctx.translate(256 + lado * 97, 269)
    oval(lado * 48, 49, 30, 14, '#ff798e99')
    if (blink || ganhou) {
      ctx.strokeStyle = tinta
      ctx.lineWidth = 15
      ctx.lineCap = 'round'
      ctx.beginPath()
      ctx.moveTo(-34, 8)
      ctx.quadraticCurveTo(0, ganhou ? -50 : 25, 34, 8)
      ctx.stroke()
    } else {
      const g = ctx.createLinearGradient(0, -50, 0, 61)
      g.addColorStop(0, '#120f26')
      g.addColorStop(0.72, tinta)
      g.addColorStop(1, '#753357')
      oval(0, 0, 35, 55, g)
      oval(-10, -25, 13, 18, 'white')
      oval(13, 21, 6, 7, '#ffc5fb')
    }
    ctx.rotate(lado * (medo ? 0.54 : ganhou ? 0 : travesso ? -0.49 : -0.26))
    ctx.lineWidth = 13
    ctx.lineCap = 'round'
    ctx.strokeStyle = tinta
    ctx.beginPath()
    ctx.moveTo(-38, -57)
    ctx.quadraticCurveTo(0, -64, 38, -58)
    ctx.stroke()
    ctx.restore()
  }
  if (medo) oval(256, 356, 32, 37, tinta)
  else {
    ctx.fillStyle = tinta
    ctx.beginPath()
    ctx.moveTo(199, 323)
    ctx.quadraticCurveTo(256, 350, 313, 323)
    ctx.bezierCurveTo(306, 423, 206, 423, 199, 323)
    ctx.fill()
    oval(256, 376, 29, 11, '#ff5c80')
  }
}
const bola = new T.SphereGeometry(1, 24, 16)
export function personagem(cena, i) {
  const [nome, cor, w, h] = elenco[i]
  const raiz = new T.Group(),
    tronco = new T.Group()
  cena.add(raiz)
  raiz.add(tronco)
  raiz.name = nome
  const cvs = document.createElement('canvas')
  cvs.width = cvs.height = 512
  const tex = new T.CanvasTexture(cvs)
  const mat = gel(cor)
  const parte = (pai, x, y, z, a, b, c) => {
    const obj = mesh(pai, bola, mat, x, y, z)
    obj.scale.set(a, b, c)
    return obj
  }
  const geo = new T.SphereGeometry(1, 64, 48)
  const pos = geo.attributes.position
  for (let k = 0; k < pos.count; k++) {
    let x = pos.getX(k),
      y = pos.getY(k),
      z = pos.getZ(k)
    if (i === 0 || i === 1) {
      const e = i === 0 ? 5 : 2.9
      const s =
        (Math.abs(x) ** e + Math.abs(z) ** e + Math.abs(y) ** e) ** (-1 / e)
      x *= s
      y *= s
      z *= s
    }
    if (i === 2 || i === 3) {
      const f = 1 - (i === 2 ? 0.28 : 0.43) * y
      x *= f
      z *= f
      y += Math.max(0, y) ** 5 * (i === 2 ? 0.06 : 0.24)
    }
    if (i === 4) {
      const a = Math.abs(x)
      y += Math.max(0, y) ** 2 * (-0.46 + 1.76 * a * a) + 0.55 * a ** 4
    }
    pos.setXYZ(k, x, y, z)
  }
  geo.computeVertexNormals()
  // A projeção do rosto usa coordenadas locais antes da escala.
  const corpo = mesh(tronco, geo, gel(cor, tex))
  corpo.scale.set(w, h, 0.48)
  const pes = [],
    maos = [],
    orelhas = []
  for (const s of [-1, 1]) {
    pes.push(parte(raiz, s * 0.23, 0.13, 0.09, 0.177, 0.142, 0.23))
    maos.push(parte(tronco, s * (w + 0.012), -0.15, 0.23, 0.145, 0.15, 0.159))
    if (i === 2 || i === 5) {
      const folha = i === 2
      orelhas.push(
        parte(
          tronco,
          s * 0.185,
          h + (folha ? 0.168 : 0.21),
          0,
          folha ? 0.105 : 0.138,
          folha ? 0.227 : 0.32,
          0.112,
        ),
      )
    }
  }
  let anterior = ''
  return (t, a, angulo, elevacao) => {
    raiz.visible = a.visivel
    if (!raiz.visible) return
    raiz.position.set(a.x, a.y, a.z)
    raiz.rotation.y = angulo
    const s = a.escala,
      pass = Math.sin(a.fase * 0.5 + i)
    tronco.scale.set(1 / Math.sqrt(s), s, 1 / Math.sqrt(s))
    tronco.position.y = h * s + 0.201 + 0.04 * a.y
    tronco.rotation.set(
      -Math.min(0.5, elevacao * 0.59) - 0.06 * Math.cos(a.fase),
      0,
      0.12 * pass + Math.max(a.queda, 0) * 5,
    )
    for (let k = 0; k < 2; k++) {
      const m = k * 2 - 1
      pes[k].position.set(
        0.22 * m,
        0.14 + 0.14 * Math.max(0, m * pass) * Math.min(1, Math.max(0, a.y) * 4),
        0.11 + m * 0.21 * pass,
      )
      maos[k].position.set(
        m * (w - 0.012),
        a.vitoria || a.queda > 0 ? 0.19 : -0.14 + 0.105 * Math.sin(a.fase + k),
        0.25 - m * 0.19 * pass,
      )
      if (orelhas[k])
        orelhas[k].rotation.z =
          -m * ((i === 2 ? 0.99 : 0.34) + 0.15 * Math.cos(a.fase - 1))
    }
    const blink = (t + i * 0.48) % 2.72 > 2.59
    const id = [a.medo, blink, a.vitoria].join()
    if (id !== anterior) {
      expressao(
        cvs.getContext('2d'),
        a.medo,
        blink,
        a.vitoria,
        i === 4 || i === 0,
      )
      tex.needsUpdate = true
      anterior = id
    }
  }
}
