"""Recalcula el WAPE publicado a partir del CSV mensual y lo compara con validacion.json."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[1]
CSV = next(RAIZ.rglob("hotspots_armonizados_estado_mes.csv"))
REFERENCIA = CSV.with_name("validacion.json")

TAU = 100.0
CALIBRACION = range(2012, 2020)
PRUEBA = range(2020, 2026)


def cargar():
    d = pd.read_csv(CSV)
    d["modis"] = d["modis_terra"] + d["modis_aqua"]
    # Enero de 2012 se excluye: VIIRS empieza el día 20.
    return d[~((d["anio"] == 2012) & (d["mes"] == 1))]


def factores(d):
    c = d[d["anio"].isin(CALIBRACION)]
    por_mes = c.groupby("mes")[["modis", "viirs_snpp"]].sum()
    k_nacional = por_mes["modis"] / por_mes["viirs_snpp"]
    g = c.groupby(["estado", "mes"])[["modis", "viirs_snpp"]].sum()
    k_mes = k_nacional.reindex(g.index.get_level_values("mes")).to_numpy()
    return (g["modis"] + TAU * k_mes) / (g["viirs_snpp"] + TAU)


def wape(estimado, observado):
    return float(np.abs(estimado - observado).sum() / observado.sum())


def test_error_fuera_de_muestra_2020_2025():
    d = cargar()
    k = factores(d).rename("k").reset_index()
    p = d[d["anio"].isin(PRUEBA)].merge(k, on=["estado", "mes"])
    p["estimado"] = p["viirs_snpp"] * p["k"]
    mes = p.groupby(["anio", "mes"])[["estimado", "modis"]].sum()
    anio = p.groupby("anio")[["estimado", "modis"]].sum()

    ref = json.loads(REFERENCIA.read_text(encoding="utf-8"))
    ref = next(n for n in ref["niveles"] if n["clave"] == "estado-mes")["holdout"]

    assert wape(p["estimado"], p["modis"]) == pytest.approx(ref["wape_estado_mes"], abs=5e-4)
    assert wape(mes["estimado"], mes["modis"]) == pytest.approx(ref["wape_nacional_mes"], abs=5e-4)
    assert wape(anio["estimado"], anio["modis"]) == pytest.approx(ref["wape_anual"], abs=5e-4)
