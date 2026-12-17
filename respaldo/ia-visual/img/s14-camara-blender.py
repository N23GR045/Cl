# IA Visual · Sesion 14 — Camara motivada. La misma actuacion de 8 s (faros a los 5,0 s) rodada con cuatro camaras nuevas.
# Reutiliza escena, personaje y animacion de s13-giro-blender.py (tiene que estar en la misma carpeta).
# Uso: python3 s14-camara-blender.py OUTDIR MODO   (MODO: motivada | adorno | seguir | pila | datos)
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(AQUI, 's13-giro-blender.py')).read().split('sc.render.use_persistent_data')[0])
from bpy_extras.object_utils import world_to_camera_view as w2c
import json
# Arreglo pendiente de la 13: hombros de una pieza (canesu + deltoides) para que el primer plano no ensene cortes
bpy.context.view_layer.update()
sph((0, .01, 1.365), .19, 'jacket', (1.2, .7, .32))
for s in (-1, 1):
    sph((.2*s, .005, 1.35), .078, 'jacket', (1.05, 1.0, .72))
    o = sph((.25*s, 0, 1.33), .07, 'jacket', (1, 1, 1.2)); o.parent = J['sho', s]; o.matrix_parent_inverse = J['sho', s].matrix_world.inverted() @ root.matrix_world
torus((0, .012, 1.42), .078, .022, 'hood', 1.05, .95)
G, FPS, N = 5.0, 12, 96
W, H = 640, 360
def mezcla(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))
P0, M0 = (-1.5, -6.2, 1.45), (-1.5, 1, 1.12)                        # la camara fija de la sesion 13
P1, M1 = (-1.78, -1.5, 1.50), (-2.2, .72, 1.38)                     # final del empuje: plano medio
def camara(modo, t):
    """Devuelve posicion, punto de mira y focal en el segundo t."""
    if modo == 'fija': return P0, M0, 41
    if modo == 'motivada':                                            # espera al giro y 0,25 s de reaccion; se asienta antes del final
        k = ease((t-G-.25)/1.9); return mezcla(P0, P1, k), mezcla(M0, M1, k), 41
    if modo == 'seguir':                                              # traveling lateral: anda cuando ella anda, para cuando ella para
        v = VEL*max(0, min(t, G+.2)-T0); x0 = .25
        ini = ease((t-T0+.1)/.6); fin = v*ini
        return (x0-fin, -4.3, 1.4), (x0-fin, 1, 1.15), 41
    if modo == 'adorno':                                              # deriva constante, sin relacion con lo que pasa
        k = t/8; return (lerp(-3.3, 1.2, k), lerp(-6.3, -5.2, k), lerp(1.2, 2.1, k)), M0, 41
    if modo == 'pila':                                                # travelling + grua + panoramica + zoom, todo a la vez
        a, b, c = ease(t/3), ease((t-2)/3), ease((t-4.2)/3)
        return (lerp(-3.4, 1.0, a)-3.2*c, -6.2+2.2*b-.4*c, 1.0+1.9*a-1.5*c), (lerp(-.2, -2.9, b)+1.6*c, 1, lerp(1.7, .9, a)+.5*c), lerp(30, 58, a)-24*c
def estado(t):
    cuerpo(t, G); n = round((t-G)*FPS)
    k = 0 if n < 0 else (.55, .12, 1)[n] if n < 3 else 1
    faros(k); s = ease((t-G-.15)/.35)
    boca(.02*(1-s)+.001, 0) if s < .5 else boca(0, 0, .0085*s)
    for q in (-1, 1): J['brow', q].location.z = CEJA[q] + .012*s
CEJA = {q: J['brow', q].location.z for q in (-1, 1)}
sc.render.use_persistent_data = True
if MODO == 'datos':
    D = {}
    for m in ('fija', 'motivada', 'seguir', 'adorno', 'pila'):
        D[m] = dict(vel=[], x=[], alto=[]); prev = None
        for i in range(N):
            t = i/FPS; estado(t); p, q, l = camara(m, t); apunta(p, q, l, W, H); bpy.context.view_layer.update()
            c = J['head'].matrix_world @ Vector((0, 0, .1)); f = J['head'].matrix_world.translation.copy(); f.z = 0
            a, b = w2c(sc, cam, c), w2c(sc, cam, f)
            # velocidad aparente del fondo: cuanto se desplaza en pantalla un punto quieto de la fachada (% del ancho por segundo)
            D[m]['x'].append(round(a.x, 4)); D[m]['alto'].append(round(a.y-b.y, 4))
            pts = [w2c(sc, cam, Vector(v)) for v in ((-3, 3.8, 1), (-1.5, 3.8, 2), (0, 3.8, 1), (-1.5, 3.8, .5))]
            if prev: D[m]['vel'].append(round(100*FPS*sum(math.hypot(u.x-w.x, (u.y-w.y)*H/W) for u, w in zip(pts, prev))/4, 2))
            else: D[m]['vel'].append(0)
            prev = pts
    json.dump(D, open(f'{OUT}/s14-datos.json', 'w')); print({k: (max(v['vel']), v['alto'][0], v['alto'][-1]) for k, v in D.items()})
else:
    solo = os.environ.get('MARCOS')
    ini = int(os.environ.get('DESDE', 0))
    for i in range(ini, N, int(os.environ.get('PASO', 1))):
        if solo and str(i) not in solo.split(','): continue
        t = i/FPS; estado(t); apunta(*camara(MODO, t), W, H); sc.frame_set(i+1); render_n = f'{MODO}-{i:03d}'
        sc.render.filepath = f'{OUT}/{render_n}.png'
        if os.path.exists(sc.render.filepath) and not solo: continue
        bpy.ops.render.render(write_still=True)
print('OK')
