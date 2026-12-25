import unittest
import importlib.util as _u, pathlib as _p
_s=_u.spec_from_file_location("riesgo", _p.Path(__file__).with_name("2026-12-25_sesion-06_riesgo.py")); R=_u.module_from_spec(_s); _s.loader.exec_module(R)

class Normativa(unittest.TestCase):
    def t(self, esc, norma):
        return R.aplicabilidad(R.RASGOS[esc])[norma][0]
    def test_hoy_nada_aplica(self):
        for n in ("RGPD", "PSD2", "DORA"):
            self.assertEqual(self.t("E0 · Hoy (local, APK por Releases)", n), "no aplica")
    def test_sync_activa_rgpd_no_psd2(self):
        e = "E1 · Con sync en Supabase"
        self.assertEqual(self.t(e, "RGPD"), "aplica")
        self.assertEqual(self.t(e, "PSD2"), "no aplica")
        self.assertEqual(self.t(e, "DORA"), "no aplica")
    def test_bizum_no_te_hace_entidad_de_pago(self):
        e = "E2 · Botón «Pagar con Bizum»"
        self.assertEqual(self.t(e, "PSD2"), "no aplica")
        self.assertEqual(self.t(e, "DORA"), "no aplica")
    def test_iniciar_pago_arrastra_psd2_y_dora(self):
        e = "E3 · La app inicia el pago"
        self.assertEqual(self.t(e, "PSD2"), "aplica")
        self.assertEqual(self.t(e, "DORA"), "aplica")
    def test_leer_cuentas_tambien(self):
        r = dict(R.RASGOS["E1 · Con sync en Supabase"], lee_cuentas=True)
        self.assertEqual(R.aplicabilidad(r)["DORA"][0], "aplica")
    def test_analitica_sin_servidor_activa_rgpd(self):
        r = dict(R.RASGOS["E0 · Hoy (local, APK por Releases)"], analitica=True)
        self.assertEqual(R.aplicabilidad(r)["RGPD"][0], "aplica")

class Impacto(unittest.TestCase):
    n = 4000
    def test_reproducible(self):
        a = R.simular(R.RIESGOS[0], n=self.n); b = R.simular(R.RIESGOS[0], n=self.n)
        self.assertEqual(a, b)
    def test_control_baja_la_perdida(self):
        for r in R.RIESGOS:
            self.assertLess(R.simular(r, True, self.n)["media"], R.simular(r, False, self.n)["media"], r["id"])
    def test_escenarios_crecen(self):
        m = [R.escenario(i, n=self.n)["media"] for i in range(4)]
        self.assertTrue(m[0] < m[1] < m[2] < m[3], m)
    def test_cumplimiento_domina_e3(self):
        e3 = R.escenario(3, n=self.n)
        self.assertGreater(e3["cumplimiento"], e3["media"] - e3["cumplimiento"])
    def test_pert_en_rango(self):
        import random
        g = random.Random(1)
        xs = [R.pert(g, 2, 6, 8) for _ in range(2000)]
        self.assertTrue(min(xs) >= 2 and max(xs) <= 8)
        self.assertAlmostEqual(sum(xs) / len(xs), (2 + 4 * 6 + 8) / 6, delta=0.15)
    def test_poisson_media(self):
        import random
        g = random.Random(2)
        xs = [R.poisson(g, 0.5) for _ in range(20000)]
        self.assertAlmostEqual(sum(xs) / len(xs), 0.5, delta=0.03)
    def test_valor_hora_cero_solo_directo(self):
        viejo = R.VALOR_HORA; R.VALOR_HORA = 0
        try:
            self.assertEqual(R.simular(R.RIESGOS[0], n=500)["media"], 0)
            self.assertGreater(R.simular(R.RIESGOS[7], n=2000)["media"], 0)
        finally:
            R.VALOR_HORA = viejo

if __name__ == "__main__":
    unittest.main()
