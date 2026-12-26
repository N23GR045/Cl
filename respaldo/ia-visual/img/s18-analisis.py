# IA Visual · Sesión 18 — pasa el medidor por los cinco clips y prepara curvas y tiras para la página.
# Uso: python3 s18-analisis.py DIR
import sys, json, importlib.util, os
import numpy as np, cv2
D = sys.argv[1]; aqui = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location('lab', f'{aqui}/s18-labios.py'); lab = importlib.util.module_from_spec(sp); sp.loader.exec_module(lab)
M = {k: lab.medir(f'{D}/s18-{k}.mp4') for k in ['bien', 'tarde', 'pronto', 'muneco', 'rapido']}
esperado = {'bien': 'limpio', 'tarde': 'sonido tarde', 'pronto': 'sonido antes', 'muneco': 'no cierra', 'rapido': 'rápido'}
acierto = {k: (M[k]['veredicto'] == 'limpio') if k == 'bien' else any(esperado[k] in a for a in M[k]['avisos']) for k in M}
M['_aciertos'] = acierto
M['_nota'] = (f"El medidor acierta {sum(acierto.values())} de 5. Primera versión: buscaba la boca y encontró los ojos (el parpadeo). "
              "Segunda: medía el desfase con los cambios sílaba a sílaba y daba +270 ms en el clip bueno, el pico de la sílaba de al lado. "
              "Tercera: el clip rápido daba +210 ms por un cabeceo en mitad de la frase; se movió el gesto fuera de la frase. Ahora ignora parpadeos y mide con los niveles de boca y voz.")
json.dump(M, open(f'{D}/s18-medidas.json', 'w'), ensure_ascii=False, indent=1)
# Curvas a 24 fps para la gráfica
G = json.load(open(f'{D}/s18-guion-bien.json'))
cur = {'m': [p['t0'] for p in G['fonemas'] if p['f'] == 'm']}
for k in ['bien', 'muneco']:
    fr, fps = lab.leer_video(f'{D}/s18-{k}.mp4'); roi = lab.zona_boca(fr)
    ab = lab.apertura(fr, roi); x, sr = lab.leer_audio(f'{D}/s18-{k}.mp4')
    env = np.sqrt(lab.envolvente(x, sr, 24)); env = env / env.max()
    n = min(len(ab), len(env)); cur[k] = {'boca': [round(float(v), 3) for v in ab[:n]], 'voz': [round(float(v), 3) for v in env[:n]]}
json.dump(cur, open(f'{D}/s18-curvas.json', 'w'))
# Tiras: fotogramas en me, mi, a (así) y je
F = G['fonemas']
def t_de(idx): return (F[idx]['t0'] + F[idx]['t1']) / 2
momentos = [('me', 2), ('mi', 4), ('a', 9), ('je', 21)]
for k in ['bien', 'muneco']:
    cap = cv2.VideoCapture(f'{D}/s18-{k}.mp4'); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(f)
    piezas = []
    for lbl, idx in momentos:
        t = F[idx]['t0'] + 0.03 if lbl in ('me', 'mi') else t_de(idx)
        i = min(int(round(t * 24)), len(fr) - 1)
        c = fr[i][150:290, 230:410].copy()
        c = cv2.resize(c, (270, 210))
        cv2.rectangle(c, (0, 0), (70, 34), (20, 20, 20), -1)
        cv2.putText(c, lbl, (8, 25), cv2.FONT_HERSHEY_SIMPLEX, .8, (61, 200, 255), 2, cv2.LINE_AA)
        piezas.append(c)
    cv2.imwrite(f'{D}/s18-tira-{k}.jpg', np.hstack(piezas), [cv2.IMWRITE_JPEG_QUALITY, 82])
print(json.dumps({k: (M[k]['desfase_ms'], M[k]['cierres_en_habla'], M[k]['silabas_s'], M[k]['avisos']) for k in esperado}, ensure_ascii=False, indent=0))
print('aciertos', acierto)
