import json,sys,pathlib,glob
E=json.load(open(sys.argv[1])); K={x.parent.name:len(x.read_text(errors='replace')) for x in pathlib.Path(sys.argv[2]).glob('*/SKILL.md')}
for f in sys.argv[3:]:
    R={r['id']:r for r in json.load(open(f))}; ok=n=ch=0; det=[]; tipo={}
    for e in E:
        r=R[e['id']]; o=r['orden']; m=[]
        if e['lider'] and r['lider'] not in e['lider']: m.append(f"líder {r['lider']}")
        if not e['lider'] and len(o)>e['max']: pass
        for g in e['incluye']:
            if not set(g)&set(o): m.append('falta '+'/'.join(g))
        m+=['sobra '+x for x in e['no'] if x in o]
        if len(o)>e['max']: m.append(f"{len(o)} skills (tope {e['max']})")
        m+=['inexistente '+x for x in o if x not in K]
        ok+=not m; n+=len(o); ch+=sum(K.get(x,0) for x in o); t=tipo.setdefault(e['tipo'],[0,0]); t[0]+=not m; t[1]+=1
        det.append(f"  {e['id']:>2} {'OK ' if not m else 'MAL'} {r['lider']} {o} {m or ''}")
    print(f"{f}: {ok}/{len(E)} · {tipo} · skills cargadas {n} · caracteres {ch}"); print('\n'.join(det))
