import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from articulo import alert_flags, fairlie, signed_gap  # noqa: E402


def _sintetico(n=6000, semilla=0):
    """La brecha privada/pública se debe solo a que las privadas tienen más alumnos de quintiles bajos."""
    rng = np.random.default_rng(semilla)
    privada = rng.random(n) < 0.6
    quintil = np.where(privada, rng.integers(1, 4, n), rng.integers(3, 6, n))
    p = 1 / (1 + np.exp(-(-1.5 - 0.5 * quintil)))
    return pd.DataFrame({"gestion": np.where(privada, "Privada", "Pública"), "quintil": quintil,
                         "sexo": rng.choice(["Hombre", "Mujer"], n), "interrumpe": (rng.random(n) < p).astype(int),
                         "FACTOR07": 1.0})


def test_fairlie_atribuye_la_brecha_al_bloque_que_la_causa():
    d = _sintetico()
    r = fairlie(d, "gestion", "Privada", "Pública", {"economico": ["quintil"], "demografico": ["sexo"]}, reps=30).set_index("componente")
    assert r.loc["brecha", "aporte"] > 0.03
    assert r.loc["economico", "aporte_pct_brecha"] > 0.8
    assert abs(r.loc["demografico", "aporte_pct_brecha"]) < 0.1
    assert abs(r.loc["no_explicada", "aporte_pct_brecha"]) < 0.2


def test_alerta_marca_exactamente_la_capacidad():
    p = np.linspace(0, 1, 100)
    f = alert_flags(p, 0.2)
    assert f.sum() == 20 and f[-20:].all()


def test_brecha_con_signo_se_orienta_por_tasa_base():
    y = np.array([1, 0, 0, 0, 1, 1, 0, 0])
    f = np.array([1, 0, 0, 0, 1, 0, 0, 0], dtype=bool)
    g = np.array(["a"] * 4 + ["b"] * 4)
    t = signed_gap(y, f, g)
    assert t.loc[0, "grupo"] == "a" and t.loc[0, "brecha_fnr"] == 0
    assert t.loc[1, "brecha_fnr"] == 0.5


def test_reglas_simples_suman_factores_de_riesgo():
    from articulo import ReglasSimples
    cols = ["gestion_Pública", "sexo_Mujer", "anio_estudio_2", "quintil_2", "quintil_5"]
    x = pd.DataFrame([[0, 0, 0, 1, 0],   # privada, hombre, primer año, quintil 2: 4 puntos
                      [1, 1, 1, 0, 1]],  # pública, mujer, segundo año, quintil 5: 0 puntos
                     columns=cols)
    p = ReglasSimples(cols).fit(x, None).predict_proba(x)[:, 1]
    assert p[0] > 0.79 and p[1] < 0.01
