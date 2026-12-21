"""Abertura EP13. uso: python cena.py <A|B> <saida> <frames ex: 1-50 ou 1,20> [escala%] [samples]"""
import bpy, sys, os, math, random
from math import sin, cos, pi, radians
from mathutils import Vector, Euler
SHOT, OUT, FR = sys.argv[1:4]
PCT = int(sys.argv[4]) if len(sys.argv) > 4 else 100
SPP = int(sys.argv[5]) if len(sys.argv) > 5 else 16
NA = int(os.environ.get('NA', 48)); NB = int(os.environ.get('NB', 57))   # duracao dos planos
HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; col = sc.collection
font = bpy.data.fonts.load(os.path.join(HERE, 'Poppins-ExtraBold.ttf'))

def lin(h):
    c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return [x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c] + [1]
_m = {}
def mat(h, rough=.6, emit=0, alpha=1):
    k = (h, rough, emit, alpha)
    if k in _m: return _m[k]
    m = bpy.data.materials.new(h); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = lin(h); b.inputs['Roughness'].default_value = rough
    b.inputs['Alpha'].default_value = alpha
    if emit:
        b.inputs['Emission Color'].default_value = lin(h); b.inputs['Emission Strength'].default_value = emit
    _m[k] = m; return m
def empty(par=None, loc=(0,0,0), rot=(0,0,0)):
    o = bpy.data.objects.new('e', None); col.objects.link(o); o.parent = par; o.location = loc; o.rotation_euler = rot; return o
_mesh = {}
def prim(kind):
    if kind in _mesh: return _mesh[kind]
    if kind == 'sph': bpy.ops.mesh.primitive_uv_sphere_add(segments=36, ring_count=20, radius=1)
    elif kind == 'cyl': bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=1, depth=2)
    elif kind == 'cone': bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=1, radius2=.55, depth=2)
    elif kind == 'ico': bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
    o = bpy.context.object; me = o.data; me.shade_smooth() if kind in ('sph',) else None
    bpy.data.objects.remove(o); _mesh[kind] = me; return me
def put(me, m, loc, scale=(1,1,1), rot=(0,0,0), par=None):
    o = bpy.data.objects.new('o', me); col.objects.link(o); o.parent = par
    o.location = loc; o.scale = scale; o.rotation_euler = rot
    if not me.materials: me.materials.append(None)
    o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = m
    return o
def sph(m, loc, s, par=None, rot=(0,0,0)): return put(prim('sph'), m, loc, (s,)*3 if isinstance(s,(int,float)) else s, rot, par)
def cyl(m, loc, r, h, par=None, rot=(0,0,0)): return put(prim('cyl'), m, loc, (r, r, h/2), rot, par)
def box(m, loc, size, par=None, rot=(0,0,0), bev=.06):
    k = ('box', tuple(size), bev)
    if k not in _mesh:
        bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = size
        bpy.ops.object.transform_apply(scale=True)
        b = o.modifiers.new('b', 'BEVEL'); b.width = min(bev, min(size)*.49); b.segments = 4
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        me.shade_smooth(); bpy.data.objects.remove(o); _mesh[k] = me
    return put(_mesh[k], m, loc, rot=rot, par=par)
def tube(m, pts, r, par=None, res=4):
    c = bpy.data.curves.new('c', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res; c.use_fill_caps = True
    s = c.splines.new('NURBS'); s.points.add(len(pts)-1); s.use_endpoint_u = True; s.order_u = 3; s.resolution_u = 8
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new('t', c); col.objects.link(o); o.parent = par; c.materials.append(m); return o
def text(s, m, loc, size, rot, par=None):
    c = bpy.data.curves.new('x', 'FONT'); c.body = s; c.font = font; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = .004
    c.materials.append(m); o = bpy.data.objects.new('x', c); col.objects.link(o); o.parent = par; o.location = loc; o.rotation_euler = rot; return o
def poly(m, pts, z=0, h=0, par=None, bev=0):
    c = bpy.data.curves.new('p', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = h; c.bevel_depth = bev; c.bevel_resolution = 3
    s = c.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u = True
    for p, q in zip(s.points, pts): p.co = (q[0], q[1], 0, 1)
    o = bpy.data.objects.new('p', c); col.objects.link(o); o.parent = par; c.materials.append(m); o.location.z = z; return o

NAVY, DARK, GOLD, WHITE, INK = mat('1E2F5C'), mat('141F40'), mat('FFC21E'), mat('FFFFFF',.35), mat('10142B',.25)

def head(par, skin, cap, z=1.22, hair='2B1A1E', shades=False, boy=False):
    """rosto virado para -Y"""
    h = empty(par, (0,0,z)); s = mat(skin); e = empty(h)
    sph(s, (0,0,.42), (.5,.46,.46), h)
    for x in (-1,1):
        sph(s, (x*.5,.02,.38), (.08,.06,.11), h)
        box(mat(hair), (x*.44,.08,.56), (.14,.42,.3), h, bev=.06)
    sph(s, (0,-.47,.36), (.075,.07,.06), h)
    sph(mat(hair), (0,.09,.5), (.51,.44,.42), h)
    if shades:
        for x in (-1,1): sph(INK, (x*.19,-.43,.46), (.16,.06,.125), h, (0,0,x*.3))
        box(INK, (0,-.485,.49), (.12,.03,.035), h, bev=.01)
        for x in (-1,1): sph(WHITE, (x*.19-.05,-.487,.5), (.03,.012,.02), h, (0,0,x*.3))
    pup = []
    if not shades:
        for x in (-1,1):
            sph(WHITE, (x*.18,-.395,.46), (.115,.075,.145), h, (0,0,x*.25))
            p = empty(h, (x*.18,-.395,.46)); sph(INK, (0,-.062,0), (.06,.03,.08), p); sph(WHITE, (.022,-.09,.035), (.018,.01,.022), p); pup.append(p)
            box(mat(hair), (x*.19,-.43,.645), (.2,.06,.05), h, (0, -x*(-.25 if boy else .22), x*.3), .02)
    if boy:
        sph(mat('6B1F24'), (0,-.45,.2), (.075,.04,.06), h)
        for x in (-1,1):
            for a,b in ((.3,.3),(.36,.25)): sph(mat('B5602F'), (x*a,-.37,b), (.018,.012,.018), h)
    else: box(mat('5A2A22'), (0,-.435,.19), (.17,.03,.03), h, bev=.012)
    c = mat(cap)
    sph(c, (0,.05,.72), (.56,.55,.25), h, (.1,0,0))
    sph(c, (0,-.4,.67), (.42,.33,.055), h, (.22,0,0))
    sph(c, (0,.05,.97), (.05,.05,.03), h)
    if boy:
        sph(WHITE, (0,-.42,.81), (.12,.04,.1), h, (-.5,0,0)); sph(GOLD, (0,-.45,.815), (.065,.03,.055), h, (-.5,0,0))
    else: box(GOLD, (0,-.455,.79), (.14,.05,.1), h, (-.4,0,0), .03)
    return h, pup

def guard(loc, face, skin, pose=0, shades=False):
    g = empty(None, loc, (0,0,face)); s = mat(skin)
    for x in (-1,1):
        box(mat('0C1228'), (x*.17,-.06,.09), (.26,.4,.18), g, bev=.07)
        box(DARK, (x*.17,0,.34), (.25,.27,.42), g, bev=.05)
    box(NAVY, (0,0,.84), (.72,.46,.7), g, bev=.13)
    box(mat('0C1228'), (0,0,.55), (.71,.47,.09), g, bev=.03); box(GOLD, (0,-.235,.55), (.12,.03,.08), g, bev=.015)
    text('SEGURANÇA', WHITE, (0,-.236,.95), .088, (pi/2,0,0), g)
    cyl(s, (0,0,1.22), .13, .2, g)
    for x in (-1,1):
        p = 1 if (pose == 1 and x == 1) else 0
        a = empty(g, (x*.38,0,1.08), (-1.25 if p else 0, -x*.2, 0))
        sph(NAVY, (0,0,-.04), (.14,.15,.16), a); box(NAVY, (0,0,-.17), (.2,.21,.3), a, bev=.08)
        cyl(s, (0,0,-.36), .075, .22, a); sph(s, (0,0,-.52), .115, a)
    h, pup = head(g, skin, '18264D', shades=shades)
    return g, h, pup

def flipflop(par, loc, rot, mir=1):
    f = empty(par, loc, rot)
    R = [(-.02,-.52),(.12,-.49),(.19,-.38),(.18,-.2),(.17,0),(.22,.2),(.24,.36),(.18,.5),(.04,.57),(-.1,.55),(-.2,.44),(-.22,.28),(-.17,.08),(-.16,-.15),(-.18,-.34),(-.13,-.47)]
    pts = []
    n = len(R)
    for i in range(n):                       # catmull-rom
        a,b,c,d = (Vector(R[(i+k-1)%n]) for k in range(4))
        for t in (0,.25,.5,.75): 
            v = .5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3); pts.append((v.x*mir, v.y))
    poly(mat('B8662A'), pts, .035, .02, f, .012); poly(mat('FFC400',.4), pts, .085, .022, f, .014)
    for x in (-1,1):
        tube(mat('FFF06A',.35), [(0,.33,.1),(0.01*x,.31,.2),(x*.1,.2,.235),(x*.19,.02,.2),(x*.185,-.08,.09)], .034, f, 6)
    sph(mat('FFF06A',.35), (0,.33,.13), (.045,.045,.05), f)
    return f

def helicopter():
    H = empty(); RED, ORG, BLU = mat('F04A24',.35), mat('FF6B2C',.35), mat('1C5FA8',.08)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=40, radius=1, rotation=(0,pi/2,0)); o = bpy.context.object
    bpy.ops.object.transform_apply(rotation=True); me = o.data; me.shade_smooth()
    o.scale = (1.75,1.12,1.12); o.parent = H
    me.materials.append(RED); me.materials.append(BLU); me.materials.append(GOLD)
    for p in me.polygons:                    # divisa limpa: por anel da malha
        x = p.center.x; p.material_index = 1 if x < -.45 else (2 if x < -.33 else 0)
    tube(RED, [(1.1,0,.2),(2.4,0,.35),(4.2,0,.5)], .24, H); 
    for x in (3.0,3.35): cyl(WHITE, (x,0,.40+(x-3)*.09), .262, .14, H, (0,pi/2-.08,0))
    box(RED, (4.35,0,.95), (.55,.12,1.1), H, (0,.35,0), .05); box(RED, (3.9,0,.5), (.4,1.3,.08), H, bev=.03)
    tr = empty(H, (4.35,-.2,.65)); 
    for a in (0,pi/2): box(DARK, (0,0,0), (.09,.04,1.0), tr, (0,a,0), .015)
    cyl(DARK, (0,0,1.3), .12, .55, H); sph(GOLD, (0,0,1.6), (.22,.22,.13), H)
    rot = empty(H, (0,0,1.58))
    for k in range(3):
        b = empty(rot, rot=(0,0,k*2*pi/3)); box(DARK, (1.75,0,0), (3.3,.26,.05), b, bev=.02); box(GOLD, (3.6,0,0), (.45,.27,.055), b, bev=.02)
    d = cyl(mat('BFD6F5', .5, 0, .035), (0,0,0), 3.8, .01, rot)
    for y in (-1,1):
        tube(DARK, [(-1.75,y*.95,-1.25),(-1.6,y*.95,-1.5),(-1.1,y*.95,-1.55),(1.5,y*.95,-1.55)], .075, H)
        for x in (-.6,.7): tube(DARK, [(x,y*.6,-.8),(x,y*.95,-1.52)], .06, H)
    box(WHITE, (.95,-1.0,-.12), (1.05,.1,.34), H, (0,0,.22), .05); text('PATRULHA', mat('F04A24'), (.94,-1.06,-.12), .19, (pi/2,0,.22), H)
    # menino na porta
    sph(mat('16204A'), (.02,-.93,.12), (.52,.24,.62), H)
    b = empty(H, (.02,-1.08,-.62)); TEAL = mat('12B5BE')
    box(TEAL, (0,0,.25), (.62,.42,.5), b, bev=.13)
    arms = []
    for x in (-1,1):
        a = empty(b, (x*.33,-.05,.42)); box(TEAL, (0,0,-.1), (.2,.2,.28), a, bev=.08); cyl(mat('E8955A'), (0,0,-.3), .07, .22, a); sph(mat('E8955A'), (0,0,-.45), .11, a); arms.append(a)
    h, pup = head(b, 'E8955A', 'F2402A', z=.5, boy=True)
    return H, rot, tr, h, pup, arms

def palm(x, y, s=1, lean=.3):
    p = empty(None, (x,y,0)); p.scale = (s,)*3
    tube(mat('8A5030'), [(0,0,-.1),(lean*.3,0,1.6),(lean,0,3.2),(lean*2.2,0,4.6)], .17, p)
    for k in range(9):
        a = k*2*pi/9+random.random()*.3; L = 2.1+random.random()*.4; g = mat(('1F9E4A','35B34A','168A48')[k%3])
        fr = empty(p, (lean*2.2,0,4.65), (0,0,a))
        for j in range(8):
            t = (j+.5)/8; sph(g, (L*t, 0, .55*sin(t*2.6)-t*t*1.25), (.24,.36*sin(pi*(.15+t*.8))+.08,.05), fr, (0, .1+t*1.0-.4, 0))
    for a in (0,2.1,4.2): sph(mat('6A3B22'), (lean*2.2+.2*cos(a), .2*sin(a), 4.45), .17, p)
def parasol(x, y, c, s=1):
    p = empty(None, (x,y,0), (.1,.12,0)); p.scale = (s,)*3; cyl(WHITE, (0,0,1.1), .045, 2.3, p)
    n = 40; me = bpy.data.meshes.new('u'); V = [(0,0,2.55)]+[(1.35*cos(2*pi*i/n),1.35*sin(2*pi*i/n),2.0) for i in range(n)]
    me.from_pydata(V, [], [(0,1+i,1+(i+1)%n) for i in range(n)]); me.materials.append(mat(c)); me.materials.append(WHITE)
    for i,f in enumerate(me.polygons): f.material_index = (i//4)%2
    o = bpy.data.objects.new('u', me); col.objects.link(o); o.parent = p
    for dx in (-.5,.5): box(mat(c), (dx,-1.0,.18), (.6,1.5,.1), p, bev=.03)

# ---------- cenario ----------
poly(mat('F6D491',.95), [(-70,-70),(70,-70),(70,40),(-70,40)])
def shore(off): return [(x*.5, -8.6+off+.45*sin(x*.35)+.22*sin(x*.9+1)) for x in range(-120,121)]
poly(mat('E3BC78',.8), shore(.9)+[(60,-70),(-60,-70)], .004)
poly(WHITE, shore(.32)+[(60,-70),(-60,-70)], .012); poly(mat('22C3EE',.25), shore(0)+[(60,-70),(-60,-70)], .02)
poly(mat('119FE0',.25), shore(-2.4)+[(60,-70),(-60,-70)], .026)
for k in range(26): 
    x, y = random.uniform(-9,9), random.uniform(-22,-10); sph(WHITE, (x,y,.03), (random.uniform(.25,.6),.05,.01))
for k in range(230):
    r = random.uniform(.8,15); a = random.uniform(0,2*pi); y = r*sin(a)
    if SHOT == 'B' and y < -1.2 and abs(r*cos(a)) < 2: continue
    if y > -7.4: put(prim('ico'), mat(random.choice(('E0B36E','E8C27F','FFF2D6'))), (r*cos(a),y,.01), (random.uniform(.05,.13),random.uniform(.04,.08),.018), (0,0,random.uniform(0,3)))
for x,y,s,c in ((-14,30,9,'16866A'),(3,34,11,'1C7F86'),(17,31,9,'16866A'),(-26,36,12,'1C7F86'),(30,38,12,'1C7F86')): sph(mat(c,.9), (x,y,-1), (s*1.3,s*.7,s*.85))
for x in range(-20,21,3): sph(mat(('1E9B5B','25A862')[x%2],.9), (x,14.5+random.random(),0), (2.4,1.6,1.0+random.random()*.6))
for x,y,s in ((-7.5,9.5,1.1),(-4.2,12,1.25),(6.5,10.5,1.15),(9.5,8,1),(1.8,12.5,1.2),(-10.5,6,1)): palm(x,y,s,random.choice((-.4,.35)))
for x,y,c in ((-6.8,5.6,'FFB61E'),(6.9,5.2,'F2402A'),(3.6,8.8,'FFB61E'),(-3.0,8.6,'2A7DE0'),(-8.2,-.6,'F2402A'),(8.2,-1.6,'2A7DE0')): parasol(x,y,c)
for k in range(9):
    cx, cz = -24+k*6, 15+random.random()*7
    for j in range(4): sph(mat('FFFFFF',1,.25), (cx+j*1.5, 46, cz+random.random()), (1.7,1,1.0+random.random()*.6))

SK = ['7A4528','A86840','C98552','5E3420','E0A070','8E5533']
G = []
if SHOT == 'A':
    N, R0 = 30, 4.35
    for i in range(N):
        a = 2*pi*i/N; g = guard((R0*cos(a),R0*sin(a),0), a-pi/2, SK[i*5%6], i%3==0, i%4==1); g[1].rotation_euler.x = .28; G.append(g)
else:
    ring = [(1.95,7,.0),(2.95,10,.16),(3.95,13,.05)]
    for R0,n,o in ring:
        for i in range(n):
            a = pi*(-.02+1.04*i/(n-1)); mid = R0 < 2 and i == n//2
            g = guard((R0*cos(a), R0*sin(a)+.15, 0), a-pi/2, SK[(i*5+int(R0))%6], i%3==0 and not mid, (i%3==1) and not mid); g[1].rotation_euler.x = .42; G.append(g+(mid,))
ff = empty(); flipflop(ff, (-.27,0,0), (0,0,.14)); flipflop(ff, (.27,-.04,0), (0,0,-.18), -1)
if SHOT == 'A':
    ff.scale = (1.55,)*3
    n = 72; pts=[(1.75*cos(2*pi*i/n),1.75*sin(2*pi*i/n)) for i in range(n)]; poly(mat('FFF3B0',.9,.35), pts, .016)

# ---------- luz ----------
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
N_ = nt.nodes.new; out = N_('ShaderNodeOutputWorld'); mix = N_('ShaderNodeMixShader'); lp = N_('ShaderNodeLightPath')
b1 = N_('ShaderNodeBackground'); b1.inputs[0].default_value = lin('BFDDFF'); b1.inputs[1].default_value = .75
b2 = N_('ShaderNodeBackground'); tc = N_('ShaderNodeTexCoord'); sp = N_('ShaderNodeSeparateXYZ'); rp = N_('ShaderNodeValToRGB')
rp.color_ramp.elements[0].color = lin('9ADCFF'); rp.color_ramp.elements[1].color = lin('2E9BF0'); rp.color_ramp.elements[1].position = .6
L = nt.links.new; L(tc.outputs['Generated'], sp.inputs[0]); L(sp.outputs[2], rp.inputs[0]); L(rp.outputs[0], b2.inputs[0])
L(lp.outputs['Is Camera Ray'], mix.inputs[0]); L(b1.outputs[0], mix.inputs[1]); L(b2.outputs[0], mix.inputs[2]); L(mix.outputs[0], out.inputs[0])
sl = bpy.data.lights.new('s', 'SUN'); sl.energy = 3.3; sl.angle = .06; sl.color = (1,.94,.82)
so = bpy.data.objects.new('s', sl); col.objects.link(so); so.rotation_euler = (radians(38), radians(-24), 0)
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); col.objects.link(co); sc.camera = co; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 36

if SHOT == 'A': HEL, rotor, trot, bh, bp_, barms = helicopter()
def ease(t): t = max(0,min(1,t)); return t*t*(3-2*t)
def back(t): t = max(0,min(1,t)); return 1+2.7*(t-1)**3+1.7*(t-1)**2
def look(p, q, roll=0):
    co.location = p; co.rotation_euler = ((Vector(q)-Vector(p)).to_track_quat('-Z','Y') @ Euler((0,0,roll)).to_quaternion()).to_euler()

def pose(f):
    s = (f-1)/30
    if SHOT == 'A':
        t = (f-1)/max(1,NA-1); e = ease(t)
        HEL.location = (-.15+.15*sin(s*5), -4.6+.5*e, 9.0+.12*sin(s*9)); HEL.rotation_euler = (.05*sin(s*6), .05+.03*sin(s*7), .22-.1*e); HEL.scale = (.82,)*3
        rotor.rotation_euler.z = s*23; trot.rotation_euler.y = s*31
        bh.rotation_euler = (-.5+.16*ease(s*2.2-1.2), .1*sin(s*11), -.25+.1*sin(s*8))
        for p in bp_: p.rotation_euler = (.35*ease(s*2.2-1.2), 0, 0)
        barms[0].rotation_euler = (-.9, .35, 0); barms[1].rotation_euler = (-.5-1.0*ease(s*2.5-1.2)+.12*sin(s*16), -.3, 0)
        look((.6-.5*e, -14.6+.9*e, 14.4-.5*e), (0,-2.4,3.75-.25*e), .03*sin(s*4)); cam.lens = 33+2*e
        for i,g in enumerate(G): g[0].location.z = .05*abs(sin(s*8+i*.7))
    else:
        t = (f-1)/max(1,NB-1); e = 1-(1-min(1,t*1.9))**3
        look((.0+.10*sin(s*2), -3.6+.95*e, .95-.33*e), (0,.55,.66-.12*e), .05*(1-e)); cam.lens = 27
        for i,g in enumerate(G):
            k = s*7+i*.9; g[0].location.z = .025*abs(sin(k))
            if g[3]:                           # guarda do meio encara a camera
                q = back((s-TURN)/.22); g[1].rotation_euler.x = .42-.44*q
                for p in g[2]: p.rotation_euler.x = .3*(1-q)
            else:
                g[1].rotation_euler.x = .42+.04*sin(k)
                for p in g[2]: p.rotation_euler.x = .3
        h = max(0, sin(pi*min(1,max(0,(s-HOP)/.26)))); ff.location.z = .34*h; ff.scale = (1+.1*h,)*3
TURN = float(os.environ.get('TURN', 1.25)); HOP = float(os.environ.get('HOP', .96))

r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = .04
c.use_denoising = True; c.denoising_quality = 'BALANCED'; c.denoising_prefilter = 'FAST'; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transparent_max_bounces = 6; c.caustics_reflective = c.caustics_refractive = False
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, PCT; r.use_persistent_data = True
sc.view_settings.view_transform = 'Standard'
fr = range(int(FR.split('-')[0]), int(FR.split('-')[1])+1) if '-' in FR else map(int, FR.split(','))
os.makedirs(OUT, exist_ok=True)
for f in fr:
    p = f'{OUT}/{SHOT}{f:03d}.png'
    if os.path.exists(p) and PCT == 100: continue
    pose(f); bpy.context.view_layer.update(); r.filepath = p; bpy.ops.render.render(write_still=True)
