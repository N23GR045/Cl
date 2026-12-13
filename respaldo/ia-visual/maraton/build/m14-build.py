# Monta la página: <!--CSS--> -> m14-head.css ; {{nombre}} -> img/m14/nombre.jpg en base64
import re, base64, sys, os
B = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(B, '..', 'img', 'm14')
src, dst = sys.argv[1], sys.argv[2]
t = open(src).read().replace('<!--CSS-->', open(os.path.join(B, 'm14-head.css')).read())
def rep(m):
    return 'data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(M, m.group(1) + '.jpg'), 'rb').read()).decode()
open(dst, 'w').write(re.sub(r'\{\{([\w-]+)\}\}', rep, t))
print(dst, os.path.getsize(dst))
