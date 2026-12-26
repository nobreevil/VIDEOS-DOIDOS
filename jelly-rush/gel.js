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
    transparent: !!rosto,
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
 float band(float x,float w){return 1.-smoothstep(0.,max(w,fwidth(x)*1.2),abs(x));}
 void main(){
 vec3 N=normalize(n), V=normalize(v);
 vec3 r=reflect(-V,N);
 float d=clamp(dot(N,V),0.,1.);
 float topo=clamp(N.y*.5+.5,0.,1.);
 float rim=pow(1.-d,2.);
 vec3 profundo=tinta*tinta*vec3(.72,.59,.76);
 vec3 c=mix(profundo,tinta, .28+.62*d+.13*sin(r.y*6.+r.x*.8));
 c*=.86+.11*cos(p.y*4.)+.17*max(-N.x,0.);
 // Luz transmitida pela base e pela borda interna do doce.
 float base=smoothstep(.0,.86,-N.y);
 c+=tinta*(.43*base+.27*band(d-.38,.17)+.33*max(0.,N.y));
 c+=mix(sqrt(tinta)*vec3(.75,.95,1.),vec3(1.,.78,.32),.44)*base*(.33+.61*d);
 c+=vec3(.12,.14,.21)*smoothstep(.1,.88,N.y);
 c+=vec3(.34,.29,.49)*band(r.y-.16+.13*r.x,.29)*rim;
 c=mix(c,vec3(.99,.96,1.),.94*rim);
 c+=vec3(.51,.55,.59)*band(d-.235,.105)*(.4+.6*abs(N.x));
 // Painéis difusores, contra-luz e dois pontos de luz menores.
 c+=vec3(.92,.96,1.)*(shine(r,vec3(-.58,.82,.03),27.)*.63+
 shine(r,vec3(-.56,.82,.11),155.)*1.55+shine(r,vec3(.49,.74,-.5),14.)*.94+
 shine(r,vec3(.84,.32,.38),98.)*.95+shine(r,vec3(-.46,.64,.59),460.)*1.62);
 c+=vec3(.85,.91,1.)*smoothstep(.89,.98,abs(r.x))*smoothstep(-.4,.4,r.y+.38)*.66;
 c+=.54*vec3(1.,.96,.9)*band(r.y-.78+.19*r.x,.045)*smoothstep(.03,.5,-r.x);
 float alphaGel=1.;
 #ifdef FACE
 // Microbolhas sob a camada de verniz.
 vec2 cell=(p.xy-N.xy*.14)*7.;
 vec2 id=floor(cell);
 float seed=fract(dot(id,vec2(.241,.439))+abs(id.x*id.y)*.197);
 vec2 b=fract(cell)-.5+.215*sin(id.yx*2.31+id.xy);
 float raio=.03+.086*seed;
 if(seed>.81&&length(p.xy)>.54){
 c+=band(length(b)-raio,.028)*.39+band(length(b-vec2(-.045,.06)),.048)*.85;
 }
 vec2 uv=clamp(p.xy*.5+.5,0.,1.);
 vec4 face=texture2D(mapa,uv);
 // A matriz de gel deixa passar mais luz onde a espessura é menor.
 float espessura=1.-exp(-3.1*d);
 float brilho=smoothstep(.93,1.34,max(c.r,max(c.g,c.b)));
 alphaGel=mix(.52+.443*espessura,.99,max(rim,brilho*.69));
 alphaGel=mix(alphaGel,.995,1.-smoothstep(.45,.87,length(p.xy)));
 c+=tinta*.105*band(d-.5,.28);
 if(p.z>0.){
 c=mix(c,face.rgb,face.a);
 alphaGel=mix(alphaGel,1.,face.a);
 }
 #endif
 gl_FragColor=vec4(pow(max(c,vec3(.0)),vec3(2.2)),alphaGel);
 }`,
  })
}
function expressao(ctx, medo, blink, ganhou, travesso, i, piscando) {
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
    if (blink || ganhou || (piscando && lado === 1)) {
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
      g.addColorStop(0.59, tinta)
      g.addColorStop(1, '#753357')
      oval(0, 0, 38, 58, g)
      oval(-10, -25, 15, 20, 'white')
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
  if (i === 1) {
    ctx.strokeStyle = '#151e48'
    ctx.lineWidth = 12
    for (const x of [159, 353]) {
      ctx.beginPath()
      ctx.roundRect(x - 68, 203, 136, 128, 44)
      ctx.stroke()
    }
    ctx.fillStyle = '#151e48'
    ctx.fillRect(225, 254, 62, 12)
  }
  if (!medo && !ganhou && i === 0) {
    ctx.fillStyle = tinta
    ctx.beginPath()
    ctx.roundRect(188, 339, 136, 55, 20)
    ctx.fill()
    ctx.fillStyle = 'white'
    ctx.beginPath()
    ctx.roundRect(198, 345, 116, 38, 14)
    ctx.fill()
  } else if (!medo && !ganhou && i === 4) {
    ctx.strokeStyle = tinta
    ctx.lineWidth = 14
    ctx.lineCap = 'round'
    ctx.beginPath()
    ctx.moveTo(213, 352)
    ctx.quadraticCurveTo(278, 383, 324, 319)
    ctx.stroke()
  } else if (medo) {
    oval(256, 358, 39, 38, tinta)
    oval(256, 379, 23, 10, '#f06c94')
  } else {
    ctx.fillStyle = tinta
    ctx.beginPath()
    ctx.moveTo(199, 323)
    ctx.quadraticCurveTo(256, 350, 313, 323)
    ctx.bezierCurveTo(306, 423, 206, 423, 199, 323)
    ctx.fill()
    oval(256, 376, 29, i === 2 ? 32 : 11, '#ff5c80')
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
      const e = i === 0 ? 3.95 : 2.55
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
  corpo.renderOrder = 3
  corpo.scale.set(w, h, 0.48)
  const pes = [],
    maos = [],
    orelhas = []
  for (const s of [-1, 1]) {
    pes.push(parte(raiz, s * 0.23, 0.13, 0.09, 0.177, 0.142, 0.23))
    maos.push(parte(tronco, s * (w + 0.012), -0.15, 0.23, 0.164, 0.17, 0.173))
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
  const repouso = pos.array.slice()
  let anterior = ''
  return (t, a, angulo, elevacao) => {
    raiz.visible = a.visivel
    if (!raiz.visible) return
    // A malha se curva por camadas. O topo reage depois da base.
    const onda = a.onda ?? 0
    for (let k = 0; k < pos.count; k++) {
      const x = repouso[k * 3],
        y = repouso[k * 3 + 1],
        z = repouso[k * 3 + 2]
      const radial = 1 + 0.105 * onda * Math.sin(3.3 * y)
      pos.setXYZ(
        k,
        x * radial + 0.05 * onda * y * y * Math.sin(i + 1),
        y + 0.045 * onda * (1 - y * y),
        z * radial,
      )
    }
    pos.needsUpdate = true
    geo.computeVertexNormals()
    // Rotação de corpo inteiro em torno do centro de massa.
    const giro = a.giro ?? 0
    raiz.rotation.z = giro
    raiz.position.set(
      a.x + (h + 0.17) * Math.sin(giro),
      a.y + (h + 0.17) * (1 - Math.cos(giro)),
      a.z,
    )
    raiz.rotation.y =
      (a.olhar || 0) + angulo * 0.52 + 0.11 * Math.sin(a.fase * 0.5 + i)
    const s = a.escala,
      pass = Math.sin(a.fase * 0.5 + i)
    const largura = 1 - 0.23 * (a.amassar ?? 0)
    tronco.scale.set(
      largura / Math.sqrt(s),
      s / Math.sqrt(largura),
      1 / Math.sqrt(s * largura),
    )
    tronco.position.y = h * s + 0.164 + 0.012 * a.y
    tronco.rotation.set(
      -Math.min(0.5, elevacao * 0.59) - 0.06 * Math.cos(a.fase),
      0,
      (a.inclinar ?? 0) +
        0.108 * pass +
        0.038 * Math.sin(a.fase - 0.78) +
        0.075 * onda,
    )
    for (let k = 0; k < 2; k++) {
      const m = k * 2 - 1
      pes[k].position.set(
        0.22 * m,
        0.14 + 0.16 * Math.max(0, m * pass) * Math.min(1, Math.max(0, a.y) * 4),
        0.12 + m * 0.19 * pass + (a.recuo ?? 0),
      )
      maos[k].position.set(
        m * (w - 0.075 - 0.04 * (a.bracos ?? 0)),
        -0.125 + 0.315 * (a.bracos ?? 0) - 0.115 * m * pass + 0.094 * onda,
        0.2 - m * 0.156 * pass + 0.27 * a.punho,
      )
      maos[k].scale.setScalar(0.16 + 0.105 * a.punho)
      if (orelhas[k])
        orelhas[k].rotation.z =
          -m *
          ((i === 2 ? 0.99 : 0.34) +
            0.15 * Math.cos(a.fase - 1.28) +
            0.19 * (1 - s) +
            0.29 * onda)
    }
    const blink =
      (a.batida >= 0 && a.batida < 0.107) ||
      ((t + i * 0.48) % 2.72 > 2.61 && a.queda < -0.52)
    const sorrir = a.vitoria && Math.sin(t * 6) > -0.22
    const id = [a.medo, blink, sorrir, a.piscar].join()
    if (id !== anterior) {
      expressao(
        cvs.getContext('2d'),
        a.medo,
        blink,
        sorrir,
        i === 4 || i === 0,
        i,
        a.piscar,
      )
      tex.needsUpdate = true
      anterior = id
    }
  }
}
