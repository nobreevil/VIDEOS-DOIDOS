import * as T from 'three'

// Desfoque de lente em espaço de tela. O disco de confusão cresce com a
// distância do plano de foco. Preserva o desenho dos olhos e do placar.
export function lente(renderer) {
  const { width: w, height: h } = renderer.domElement
  const buffer = new T.WebGLRenderTarget(w, h, {
    depthTexture: new T.DepthTexture(w, h),
    samples: Math.min(4, renderer.capabilities.maxSamples),
  })
  const scene = new T.Scene(),
    camera = new T.OrthographicCamera(-1, 1, 1, -1, 0, 2)
  const foco = { value: 0 },
    campo = { value: 0 }
  const material = new T.ShaderMaterial({
    uniforms: {
      rgb: { value: buffer.texture },
      depth: { value: buffer.depthTexture },
      foco,
      campo,
    },
    vertexShader: `varying vec2 u;
 void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}`,
    fragmentShader: `
 uniform sampler2D rgb,depth;
 uniform float foco,campo;
 varying vec2 u;
 void main(){
 float z=20./(200.-texture2D(depth,u).x*199.9);
 vec2 ratio=vec2(1.,.5625);
 float blur=smoothstep(campo,campo+foco*.85,abs(z-foco))*.012;
 vec3 c=texture2D(rgb,u).rgb;
 // Reconstrução suave das bordas finas dentro da área em foco.
 if(blur<=.0002){
 vec2 px=0.57/vec2(textureSize(rgb,0));
 vec3 a=texture2D(rgb,u+px).rgb, b=texture2D(rgb,u-px).rgb;
 vec3 e=texture2D(rgb,u+vec2(px.x,-px.y)).rgb,f=texture2D(rgb,u-vec2(px.x,-px.y)).rgb;
 float edge=max(length(a-b),length(e-f));
 c=mix(c,(a+b+e+f)*.25,.39*smoothstep(.12,.64,edge));
 }else{
 vec2 r=vec2(.333,0.);
 for(int i=0;i<12;i++){
 c+=texture2D(rgb,u+r*blur*ratio).rgb;
 r=mat2(-.73737,.67549,-.67549,-.73737)*r*1.115;
 }
 c/=13.;
 }
 vec3 luz=vec3(0.);
 for(int i=0;i<6;i++){
 float a=float(i)*2.39996;
 vec3 l=texture2D(rgb,u+vec2(cos(a),sin(a))*ratio*(.003+.003*float(i))).rgb;
 luz+=smoothstep(.62,1.,dot(l,vec3(.25,.57,.18)))*l;
 }
 c+=luz*.012;
 c*=1.01-.34*dot(u-.5,u-.5);
 c=pow(max(c,vec3(0.)),vec3(.45455));
 gl_FragColor=vec4(c,1.);
 }`,
  })
  scene.add(new T.Mesh(new T.PlaneGeometry(2, 2), material))
  return (mundo, cam, dist, faixa) => {
    foco.value = dist
    campo.value = faixa
    renderer.setRenderTarget(buffer)
    renderer.render(mundo, cam)
    renderer.setRenderTarget(null)
    renderer.render(scene, camera)
  }
}
