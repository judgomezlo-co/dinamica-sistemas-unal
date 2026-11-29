import unittest
import sys
import json
import subprocess
import shutil
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
sys.path.insert(0, str(ROOT / 'sustentacion'))
from modelo_mantenimiento import PARAMS, ESCENARIOS, simular, resumen

class ModeloTest(unittest.TestCase):
    def test_balances(self):
        for iv in ESCENARIOS.values():
            with self.subTest(intervalo=iv):
                r = simular(iv)
                np.testing.assert_allclose(r['operativos']+r['en_falla'], 100, atol=1e-10)
                for k in ('operativos','en_falla','salud','costo_total'):
                    self.assertTrue(np.all(np.isfinite(r[k])))
                    self.assertTrue(np.all(r[k]>=0))
                self.assertTrue(np.all(r['salud']<=1))
                self.assertTrue(np.all(r['reparaciones']<=4))
                self.assertTrue(np.all(np.diff(r['costo_total'])>=0))
                self.assertEqual(r['t'][-1],60)
    def test_extremos(self):
        self.assertLess(simular(6, {'tasa_base_fallas':0})['en_falla'][-1], 1e-8)
        np.testing.assert_allclose(simular(0, {'tasa_base_degradacion':0})['salud'], .85)
    def test_politicas(self):
        self.assertEqual(min(ESCENARIOS.values(), key=lambda iv: resumen(simular(iv))['costo_total']),6)
        self.assertEqual(min(np.arange(1,25,.5), key=lambda iv: resumen(simular(iv))['costo_total']),6.5)
    def test_convergencia(self):
        a,b = [resumen(simular(6,dt=dt))['costo_total'] for dt in (.25,.0625)]
        self.assertLess(abs(a-b)/b,.001)
    @unittest.skipUnless(shutil.which('node'),'Node.js no disponible')
    def test_equivalencia_js(self):
        js=next(ROOT.glob('simulador-mantenimiento/**/simulation.js')).read_text()
        p=json.dumps(dict(PARAMS,dt=.25,horizonte=60,metodo='euler'))
        out=subprocess.check_output(['node','-e',js+f'\nconsole.log(JSON.stringify([0,12,6,3].map(i=>simulate(i,{p}))))'],text=True)
        for iv,j in zip([0,12,6,3],json.loads(out)):
            r=simular(iv)
            for k,v in [('salud',r['salud']),('disp',100*r['disponibilidad']),('inact',r['inactividad_pct']),('total',r['costo_total']/1000)]:
                np.testing.assert_allclose(j[k],v,rtol=1e-12,atol=1e-10)
            # El motor web original cuenta también el nodo final en sat.
            # Las trayectorias sí coinciden; se documenta la diferencia de conteo.
            self.assertAlmostEqual(j['sat'],float((r['reparaciones']>=4-1e-9).sum()*.25))

class SustentacionTest(unittest.TestCase):
    def test_equilibrio_fisico(self):
        from verificacion import equilibrio
        for iv in ESCENARIOS.values():
            e = equilibrio(iv)
            self.assertAlmostEqual(e['operativos']+e['en_falla'],100)
            self.assertAlmostEqual(e['residual_salud'],0,places=10)
            self.assertAlmostEqual(e['residual_equipos'],0,places=10)
            r = simular(iv,t_final=600)
            self.assertAlmostEqual(r['operativos'][-1],e['operativos'],places=5)
            self.assertAlmostEqual(r['salud'][-1],e['salud'],places=5)
    def test_retardo(self):
        r=simular(6)
        k=np.arange(len(r['t']))
        np.testing.assert_allclose(r['mp_efectivo'],(1/6)*(1-(1-.25/3)**k),atol=1e-12)
    def test_costo_exogeno(self):
        a,b=simular(6),simular(6,{'costo_inactividad':750})
        np.testing.assert_array_equal(a['operativos'],b['operativos'])
        np.testing.assert_array_equal(a['salud'],b['salud'])
        self.assertAlmostEqual(b['costo_inact'][-1],1.25*a['costo_inact'][-1])
    def test_capacidad(self):
        a,b=simular(6),simular(6,{'capacidad_taller':3})
        self.assertLess(b['disponibilidad'].mean(),a['disponibilidad'].mean())
        self.assertGreater(b['costo_total'][-1],a['costo_total'][-1])
if __name__=='__main__': unittest.main()
