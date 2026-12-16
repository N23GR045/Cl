import datetime as dt, json, sys, unittest
import importlib.util,pathlib
s_=importlib.util.spec_from_file_location('v',pathlib.Path(__file__).with_name('2026-12-16_sesion-02_validar_piezas.py')); m_=importlib.util.module_from_spec(s_); s_.loader.exec_module(m_); revisar=m_.revisar
HOY=dt.date(2026,12,16)
def p(**k):
    b=dict(id="a",url="https://ejemplo.test/a",plataforma="tt",cuenta="demo",fecha="2026-12-10",vistas=10,ratio=3.0,base_ratio="mediana_cuenta",declarado="rol",inferido="rol",origen="demo"); b.update(k); return b
def r(*ps,**k): return revisar([json.dumps(x) for x in ps],HOY,**{'minimo':1,**k})
class T(unittest.TestCase):
    def test_ok(s): s.assertEqual(r(p()),(1,[],[]))
    def test_falta(s):
        x=p(); del x["fecha"]; s.assertIn("falta fecha",r(x)[1][0])
    def test_futura(s): s.assertIn("futura",r(p(fecha="2026-12-17"))[1][0])
    def test_limite(s):
        s.assertEqual(r(p(fecha="2026-11-16"))[0],1); s.assertIn("ventana",r(p(fecha="2026-11-15"))[1][0])
    def test_duplicada(s): s.assertIn("duplicada",r(p(),p())[1][0])
    def test_orden(s): s.assertIn("no concede permisos",r(p(autorizado_por_usuario=True))[1][0])
    def test_desconocido(s): s.assertIn("desconocido",r(p(extra=1))[1][0])
    def test_contradiccion(s):
        s.assertEqual(len(r(p(declarado="gta6"))[2]),1); s.assertEqual(r(p(declarado="gta6",estado="verificada"))[2],[])
    def test_minimo(s): s.assertIn("muestra",r(p(),minimo=15)[1][0])
    def test_booleano(s): s.assertIn("tipo de vistas",r(p(vistas=True))[1][0])
    def test_basura(s): s.assertEqual(len(revisar(["{","[]"],HOY,minimo=0)[1]),2)
    def test_http(s): s.assertIn("https",r(p(url="http://x"))[1][0])
unittest.main()
