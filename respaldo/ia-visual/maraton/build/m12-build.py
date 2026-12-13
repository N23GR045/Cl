# Incrusta las imágenes en base64: {{nombre}} -> img/m12/nombre.jpg
import re, base64, sys, os
B = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(B, '..', 'img', 'm12')
src, dst = sys.argv[1], sys.argv[2]
def rep(m):
    return 'data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(M, m.group(1) + '.jpg'), 'rb').read()).decode()
open(dst, 'w').write(re.sub(r'\{\{([\w-]+)\}\}', rep, open(src).read()))
print(dst, os.path.getsize(dst))
