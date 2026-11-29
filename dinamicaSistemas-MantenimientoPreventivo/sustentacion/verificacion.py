"""Comprobaciones de equilibrio operativo, retardo y sensibilidad para G3/G4/I3.
Uso: python sustentacion/verificacion.py [--intervalo 6 --parametro capacidad_taller --valor 3]
No modifica el motor. El equilibrio se calcula para los estados físicos, no los costos.
"""
import argparse
import sys
import json
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from modelo_mantenimiento import PARAMS, ESCENARIOS, simular, resumen


def equilibrio(intervalo, p=None):
    p = {**PARAMS, **(p or {})}
    N, T, C = (p[k] for k in ('equipos_totales', 'tiempo_reparacion', 'capacidad_taller'))
    f = 0 if intervalo == 0 else 1 / intervalo
    a = p['efectividad_mp'] * f
    def estados(S):
        lam = p['tasa_base_fallas'] * (1 + p['sens_falla_salud'] * (1-S))
        F = N * lam / (lam + 1/T)
        if F / T > C:
            F = N - C/lam
        deg = p['tasa_base_degradacion'] * S * (1+p['factor_sobrecarga']*F/N)
        return a*(1-S)-deg, F, lam
    # Continuidad y cambio de signo en [0,1] para los parámetros base.
    lo, hi = 0., 1.
    for _ in range(100):
        mid = (lo+hi)/2
        if estados(mid)[0] > 0: lo = mid
        else: hi = mid
    S = (lo+hi)/2
    if a == 0 and p['tasa_base_degradacion'] > 0: S = 0.
    residual, F, lam = estados(S)
    O = N-F
    R = min(F/T, C)
    return dict(salud=S, operativos=O, en_falla=F, mp_efectivo=f,
                fallas=O*lam, reparaciones=R, residual_salud=residual,
                residual_equipos=O*lam-R, saturado=F/T >= C,
                costo_mensual=f*O*p['costo_mp']+R*p['costo_mc']+F*p['costo_inactividad'])


def indicadores(intervalo, p=None):
    p = {**PARAMS, **(p or {})}
    r = simular(intervalo,p)
    return {**{k: float(v) for k,v in resumen(r).items()},
            'meses_saturacion': float(np.sum(r['reparaciones'][:-1]>=p['capacidad_taller']-1e-9)*.25),
            'salud_min': float(r['salud'].min()),
            'mes_salud_min': float(r['t'][r['salud'].argmin()])}


def generar():
    datos = {'equilibrios': {}, 'escenarios': {}, 'cambios': {}, 'convergencia': {}}
    for nombre, i in ESCENARIOS.items():
        datos['equilibrios'][nombre] = equilibrio(i)
        datos['escenarios'][nombre] = indicadores(i)
    for k,v in [('capacidad_taller',3),('capacidad_taller',5),('tiempo_reparacion',3),('costo_inactividad',750),('retraso_mp',6)]:
        datos['cambios'][f'{k}={v}'] = indicadores(6,{k:v})
    for dt in (.5,.25,.125,.0625):
        datos['convergencia'][str(dt)] = float(simular(6,dt=dt)['costo_total'][-1])
    dest = Path(__file__).with_name('verificacion_sustentacion.json')
    dest.write_text(json.dumps(datos,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return datos

if __name__ == '__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--intervalo',type=float,default=6)
    ap.add_argument('--parametro',choices=["capacidad_taller", "tiempo_reparacion", "costo_inactividad", "retraso_mp"])
    ap.add_argument('--valor',type=float)
    args=ap.parse_args()
    if args.parametro is None:
        print(json.dumps(generar(),ensure_ascii=False,indent=2))
    else:
        if args.valor is None or not np.isfinite(args.valor) or args.valor < 0 or not np.isfinite(args.intervalo) or args.intervalo < 0:
            ap.error('Indique un valor y un intervalo finitos no negativos.')
        p={**PARAMS,args.parametro:args.valor}
        if any(p[k]<=0 for k in ('equipos_totales','tiempo_reparacion','retraso_mp')) or not 0<=p['salud_inicial']<=1 or not 0<=p['falla_inicial']<=p['equipos_totales']:
            ap.error('Parámetros físicos inválidos.')
        if (0 < args.intervalo < 1) or p['retraso_mp']<.25 or p['tiempo_reparacion']<.25:
            ap.error('Use intervalo 0 o al menos 1 mes y escalas temporales de al menos 0,25 meses.')
        print(json.dumps({'base':indicadores(args.intervalo),'modificado':indicadores(args.intervalo,p)},ensure_ascii=False,indent=2))
