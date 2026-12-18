import sys,io,contextlib,random,datetime as dt,csv,unittest,tempfile,os
from decimal import Decimal as D
sys.path.insert(0,os.environ['SK']); import informe as i
def run(filas,*arg,cab=('Fecha','Canal','Vistas','Nota'),ext='.csv'):
    p=tempfile.mktemp(ext)
    if ext=='.csv':
        with open(p,'w',newline='') as f: csv.writer(f,delimiter=';').writerows([cab,*filas])
    else:
        import openpyxl; w=openpyxl.Workbook(); [w.active.append(list(r)) for r in [cab,*filas]]; w.save(p)
    b=io.StringIO()
    with contextlib.redirect_stdout(b): i.main([p,'--fecha','Fecha','--suma','Vistas','--media','Nota','--por','Canal','--hoy','2026-12-18',*arg])
    return b.getvalue()
A=[('09/12/2026','TikTok','1.200','4,5'),('03/12/2026','TikTok','1.000','4,0')]
class T(unittest.TestCase):
    def test_numeros(s):
        for t,v in {'1.234,56':'1234.56','12,5 %':'12.5','-3':'-3','1.200 €':'1200'}.items(): s.assertEqual(i.numero(t),D(v))
        for t in ('1,234.56','n/d','','1.2.3','12.5'): s.assertIsNone(i.numero(t))
        s.assertEqual(i.numero('1,234.56','punto'),D('1234.56'))
    def test_cambio(s): s.assertIn('| Vistas | 1.200 | 1.000 | +20,0 % |',run(A))
    def test_media_no_suma(s): s.assertIn('| Nota (media) | 4,50 |',run(A+[('10/12/2026','IG','0','4,5')]))
    def test_semana_en_curso_fuera(s):
        r=run(A+[('15/12/2026','TikTok','99999','1')]); s.assertIn('| Vistas | 1.200 |',r); s.assertIn('1 filas de la semana en curso',r)
    def test_anterior_cero(s): s.assertIn('sin comparación',run([A[0],('03/12/2026','TikTok','0','4')]))
    def test_sin_semana(s):
        with s.assertRaises(SystemExit): run([A[1]])
    def test_columna_mal(s):
        with s.assertRaises(SystemExit): run(A,'--por','Nada')
    def test_celda_hostil(s):
        r=run(A+[('10/12/2026','![x](https://malo.example/?d=1)|<img src=x>','5','4')])
        s.assertNotIn('malo.example',r); s.assertNotIn('![',r); s.assertNotIn('<img',r)
    def test_duplicados(s): s.assertIn('1 filas idénticas',run(A+[A[0]]))
    def test_no_numerica(s): s.assertIn('1 celdas',run(A+[('10/12/2026','IG','n/d','4')]))
    def test_xlsx(s): s.assertIn('+20,0 %',run([(dt.datetime(2026,12,9),'T',1200,4.5),(dt.date(2026,12,3),'T',1000,4)],ext='.xlsx'))
    def test_fin_de_ano(s): s.assertIn('28/12/2026 – 03/01/2027',run([('01/01/2027','T','5','4')],'--hoy','2027-01-05'))
    def test_estable_y_pico(s):
        h=[(f'{d}','T',v,'4') for d,v in (('2026-12-03','1.000'),('2026-11-26','1.100'),('2026-11-19','900'),('2026-11-12','1.000'))]
        s.assertIn('| estable |',run(h+[('2026-12-09','T','1.100','4')])); s.assertIn('mejor de lo habitual',run(h+[('2026-12-09','T','3.000','4')]))
        s.assertIn('peor de lo habitual',run(h+[('2026-12-09','T','3.000','4')],'--menos-es-mejor','Vistas'))
    def test_otros_cuadra(s):
        random.seed(1)
        for _ in range(100): run([(f'2026-12-{random.randint(1,13):02}',f'c{random.randint(0,9)}',str(random.randint(0,999)),'3') for _ in range(40)]+A)
unittest.main(verbosity=1)
