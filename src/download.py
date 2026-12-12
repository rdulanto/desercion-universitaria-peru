"""Descarga la ENAHO anual del INEI (módulo 300 Educación y Sumaria) y arma una base de universitarios.

Fuente: INEI, Encuesta Nacional de Hogares, microdatos públicos (proyectos.inei.gob.pe/microdatos).
No necesita claves. Los ZIP se guardan en data/raw/ (no se versionan); el resultado en data/universitarios.parquet.
"""
from __future__ import annotations

import io
import time
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
URL = "https://proyectos.inei.gob.pe/iinei/srienaho/descarga/CSV/{codigo}-Modulo{modulo}.zip"
# Código del INEI para la ENAHO anual (metodología actualizada) de cada año.
CODIGOS = {2019: 687, 2020: 737, 2021: 759, 2022: 784, 2023: 906, 2024: 966, 2025: 1031}

COLS_300 = ["AÑO", "MES", "CONGLOME", "VIVIENDA", "HOGAR", "CODPERSO", "UBIGEO", "DOMINIO", "ESTRATO",
            "P301A", "P303", "P304A", "P304B", "P304D", "P305", "P306", "P307", "P308A", "P313",
            "P207", "P208A", "P300A", "FACTOR07"]
COLS_SUM = ["CONGLOME", "VIVIENDA", "HOGAR", "MIEPERHO", "GASHOG2D", "POBREZA", "FACTOR07"]
LLAVE_HOGAR = ["CONGLOME", "VIVIENDA", "HOGAR"]
LLAVE_PERSONA = LLAVE_HOGAR + ["CODPERSO"]
COLS_500 = LLAVE_PERSONA + ["OCU500"]  # condición de actividad: 1 = ocupado
# Lenguas originarias en P300A (1 quechua, 2 aimara, 3 otra nativa; 10-15 lenguas amazónicas). Verificar en el diccionario de cada año.
LENGUAS_ORIGINARIAS = {1, 2, 3, 10, 11, 12, 13, 14, 15}


def _zip(codigo: int, modulo: str, intentos: int = 4) -> zipfile.ZipFile:
    destino = DATA / "raw" / f"{codigo}-{modulo}.zip"
    if not destino.exists():
        destino.parent.mkdir(parents=True, exist_ok=True)
        for i in range(intentos):
            try:
                with urllib.request.urlopen(URL.format(codigo=codigo, modulo=modulo), timeout=600) as r:
                    destino.write_bytes(r.read())
                break
            except OSError:
                if i == intentos - 1:
                    raise
                time.sleep(2 ** i * 5)
    return zipfile.ZipFile(destino)


def _leer(z: zipfile.ZipFile, patron: str, columnas: list[str]) -> pd.DataFrame:
    """Lee un CSV del ZIP. Cada año cambia detalles: separador (',' o ';'), mayúsculas, la Ñ de AÑO."""
    nombre = next(n for n in z.namelist() if patron.lower() in n.lower() and n.lower().endswith(".csv")
                  and "12g" not in n.lower())
    crudo = z.read(nombre)
    sep = ";" if crudo[:2000].count(b";") > crudo[:2000].count(b",") else ","
    df = pd.read_csv(io.BytesIO(crudo), sep=sep, encoding="latin-1", low_memory=False, dtype=str)
    if sep == ";":  # los archivos con ';' (2025) usan coma decimal
        df = df.apply(lambda c: c.str.replace(",", ".", regex=False))
    df.columns = [c.strip().upper() for c in df.columns]
    df = df.rename(columns={c: "AÑO" for c in df.columns if c.startswith("A") and c.endswith("O") and len(c) == 3})
    faltan = [c for c in columnas if c not in df.columns]
    if faltan:
        raise ValueError(f"{nombre}: faltan columnas {faltan}")
    return df[columnas]


def _num(df: pd.DataFrame, excepto=("UBIGEO",)) -> pd.DataFrame:
    for c in df.columns:
        if c not in excepto:
            df[c] = pd.to_numeric(df[c].str.strip(), errors="coerce")
    return df


def anio(a: int) -> pd.DataFrame:
    codigo = CODIGOS[a]
    edu = _num(_leer(_zip(codigo, "03"), "-300.csv", COLS_300))
    suma = _num(_leer(_zip(codigo, "34"), "sumaria", COLS_SUM)).rename(columns={"FACTOR07": "FACTOR_HOGAR"})
    # Gasto per cápita mensual del hogar y quintil nacional ponderado por personas.
    suma["gasto_pc"] = suma["GASHOG2D"] / suma["MIEPERHO"] / 12
    suma = suma[suma["gasto_pc"].notna() & (suma["MIEPERHO"] > 0)]
    orden = suma.sort_values("gasto_pc")
    peso = (orden["FACTOR_HOGAR"] * orden["MIEPERHO"]).cumsum()
    orden["quintil"] = np.minimum(5, (peso / peso.iloc[-1] * 5).apply(np.ceil)).astype(int)
    suma = suma.merge(orden[LLAVE_HOGAR + ["quintil"]], on=LLAVE_HOGAR)
    df = edu.merge(suma[LLAVE_HOGAR + ["gasto_pc", "quintil", "POBREZA"]], on=LLAVE_HOGAR, how="left")
    emp = _num(_leer(_zip(codigo, "05"), "-500.csv", COLS_500))
    df = df.merge(emp, on=LLAVE_PERSONA, how="left")
    df["AÑO"] = a
    return df


REGION = {**{d: "Costa" for d in (1, 2, 3)}, **{d: "Sierra" for d in (4, 5, 6)}, 7: "Selva", 8: "Lima Metropolitana"}


def construir(anios=CODIGOS) -> pd.DataFrame:
    base = pd.concat([anio(a) for a in anios], ignore_index=True)
    base["region"] = base["DOMINIO"].map(REGION)
    base["area"] = np.where(base["ESTRATO"] <= 5, "Urbana", "Rural")  # estratos 6-8 = rural (INEI)
    base["sexo"] = base["P207"].map({1: "Hombre", 2: "Mujer"})
    base["gestion"] = base["P304D"].map({1: "Pública", 2: "Privada"})
    base["departamento"] = base["UBIGEO"].str.zfill(6).str[:2]
    # El módulo 500 cubre a personas de 14 años a más; sin registro se toma como "no trabaja".
    base["trabaja"] = base["OCU500"].eq(1).astype(int)
    base["lengua_indigena"] = base["P300A"].isin(LENGUAS_ORIGINARIAS).astype(int)
    return base


if __name__ == "__main__":
    b = construir()
    DATA.mkdir(exist_ok=True)
    b.to_parquet(DATA / "enaho_educacion.parquet", index=False)
    print(b.groupby("AÑO").size())
