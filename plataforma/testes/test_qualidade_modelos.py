"""Qualidade dos modelos que vão para a hospedagem (plataforma/modelos/).

Um modelo retreinado e pior não chega à produção sem este arquivo falhar.
Casos de teste do documento: CT04 (RF08, RF09, RNF02) e as regras RN07, RN08,
RNF03 e RNF09.
"""

from __future__ import annotations

import json

import joblib
import numpy as np
import pytest

from conftest import MODELOS_DO_REPOSITORIO

QUATRO = {"regressao_logistica", "random_forest", "xgboost", "rede_neural"}
AUC_MINIMA = 0.85          # RNF02 e RN08
CIPRO = "ciprofloxacin"

METAS = {p.stem: json.loads(p.read_text("utf-8"))
         for p in sorted(MODELOS_DO_REPOSITORIO.glob("*/*.json"))}


def test_os_seis_antibioticos_tem_modelo():
    assert set(METAS) == {"azithromycin", "cefixime", "ceftriaxone",
                          "ciprofloxacin", "penicillin", "tetracycline"}


@pytest.mark.parametrize("ab", sorted(METAS))
def test_ct04_quatro_algoritmos_com_auc(ab):
    """RF08 e RF09: os quatro treinados, cada um com AUC para comparar."""
    meta = METAS[ab]
    assert {d["id"] for d in meta["disponiveis"]} == QUATRO
    for d in meta["disponiveis"]:
        assert 0.0 <= d["auc"] <= 1.0


@pytest.mark.parametrize("ab", sorted(METAS))
def test_rn07_recomendado_e_o_melhor_no_teste(ab):
    """RN07 e RNF03: maior AUC no teste, empate pela sensibilidade."""
    meta = METAS[ab]
    melhor = max(meta["disponiveis"],
                 key=lambda d: (round(d["auc"], 4), d["sensibilidade"] or 0))
    assert meta["recomendado"] == melhor["id"]


def test_rnf02_modelo_principal_passa_da_meta():
    """RNF02: o modelo do protótipo final (ciprofloxacino) tem AUC >= 0,85."""
    assert METAS[CIPRO]["metricas"]["auc"] >= AUC_MINIMA
    assert METAS[CIPRO]["confianca"] == "alta"


@pytest.mark.parametrize("ab", sorted(a for a, m in METAS.items()
                                       if m["confianca"] in ("alta", "media")))
def test_rn08_modelo_confiavel_passa_da_meta(ab):
    """RN08: todo antibiótico com confiança alta ou média tem AUC >= 0,85."""
    assert METAS[ab]["metricas"]["auc"] >= AUC_MINIMA


@pytest.mark.parametrize("ab", sorted(a for a, m in METAS.items()
                                       if m["confianca"] == "baixa"))
def test_rnf09_confianca_baixa_vem_com_alerta(ab):
    """RNF09: quando o número não é confiável, a tela recebe um alerta."""
    assert METAS[ab]["alerta"]


def test_rnf03_falsos_negativos_do_ciprofloxacino():
    """RNF03: no máximo 2 resistentes previstos como sensíveis no teste."""
    m = METAS[CIPRO]["metricas"]
    assert m["falsos_negativos"] <= 2
    assert m["sensibilidade"] >= 0.95


@pytest.mark.parametrize("ab", sorted(METAS))
def test_numeros_batem_entre_si(ab):
    """A matriz de confusão fecha com o tamanho do teste, e o treino mais o
    teste dão o total de isolados usáveis."""
    meta = METAS[ab]
    m = meta["metricas"]
    assert m["verdadeiros_positivos"] + m["falsos_negativos"] == meta["n_resistente_teste"]
    assert m["verdadeiros_negativos"] + m["falsos_positivos"] == meta["n_sensivel_teste"]
    assert meta["n_treino"] + meta["n_teste"] == meta["n_total"]
    assert meta["n_resistente"] + meta["n_sensivel"] == meta["n_total"]
    assert meta["n_features"] == len(meta["features"])


@pytest.mark.parametrize("ab", sorted(METAS))
def test_arquivo_do_modelo_abre_e_preve(ab):
    """O .joblib bate com o .json e os quatro devolvem probabilidade válida."""
    meta = METAS[ab]
    pacote = joblib.load(MODELOS_DO_REPOSITORIO / meta["base_id"] / f"{ab}.joblib")
    assert pacote["features"] == meta["features"]
    assert set(pacote["modelos"]) == QUATRO
    x = np.zeros((2, len(meta["features"])), dtype=int)
    x[1, :] = 1
    for mid, modelo in pacote["modelos"].items():
        p = modelo.predict_proba(x)[:, 1]
        assert np.all((p >= 0) & (p <= 1)), mid


def test_ciprofloxacino_faz_sentido_biologico():
    """Mutações em gyrA e parC são a causa conhecida da resistência ao
    ciprofloxacino. Com elas, resistente; sem nenhuma, sensível."""
    from api import modelos
    chave = f"neisseria-gonorrhoeae__{CIPRO}"
    com = modelos.prever(chave, ["gyrA_S91F", "parC_S87R"])
    sem = modelos.prever(chave, ["mtrR"])
    assert com["classe"] == "resistente"
    assert sem["classe"] == "sensivel"
    assert com["probabilidade"] > sem["probabilidade"]
