import io
import sys
import zipfile
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from analysis import tasa, universo  # noqa: E402
from download import _leer, _num  # noqa: E402


def _fila(**k):
    base = dict(AÑO=2025, MES=6, CONGLOME=1, P303=1, P304A=5, P304B=1, P301A=9, P208A=20, P306=1, P313=None, FACTOR07=1.0)
    base.update(k)
    return base


def test_universo_excluye_graduados_verano_y_vacaciones():
    b = pd.DataFrame([
        _fila(),                                  # sigue estudiando
        _fila(P306=2, P313=1),                    # interrumpe por problemas económicos
        _fila(P306=2, P313=6),                    # "de vacaciones": no cuenta como interrupción
        _fila(P306=2, P313=1, MES=2),             # entrevistado en verano: fuera del universo
        _fila(P306=2, P301A=10),                  # ya terminó la carrera: fuera del universo
        _fila(P304A=4),                           # instituto, no universidad: fuera
    ])
    u = universo(b)
    assert len(u) == 3
    assert u["interrumpe"].tolist() == [0, 1, 0]
    assert u["no_matriculado"].tolist() == [0, 1, 1]


def test_tasa_usa_factor_de_expansion():
    d = pd.DataFrame({"interrumpe": [1, 0], "FACTOR07": [3.0, 1.0]})
    assert tasa(d) == 0.75


def test_lectura_detecta_punto_y_coma_y_coma_decimal():
    csv = "AÑO;FACTOR07;UBIGEO\n2025;87,5;010101\n".encode("latin-1")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("1031-Modulo03/Enaho01A-2025-300.csv", csv)
    df = _num(_leer(zipfile.ZipFile(buf), "-300.csv", ["AÑO", "FACTOR07", "UBIGEO"]))
    assert df.loc[0, "FACTOR07"] == 87.5
    assert df.loc[0, "UBIGEO"] == "010101"
