"""Pipeline de dados e treino: as regras de negócio RN01 a RN05.

Casos de teste do documento: CT01, CT02, CT04, CT06 e CT14. Usa a base de
mentira de fabrica.py, que treina em poucos segundos, e a base de verdade
para conferir os números que o documento apresenta (RNF05).
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import fabrica
from api import config, treino

REPO = Path(__file__).resolve().parents[2]
BASE_COMPLETA = REPO / "dados" / "neisseria-gonorrheae.csv"
AMOSTRA = REPO / "dados" / "amostra-neisseria-gonorrhoeae.csv"
QUATRO = {"regressao_logistica", "random_forest", "xgboost", "rede_neural"}


@pytest.fixture
def base(tmp_path):
    return fabrica.salvar(tmp_path / "base.csv")


@pytest.fixture
def espiao(monkeypatch):
    """Guarda a divisão treino/teste que o treino usou, para conferir depois."""
    visto = {}

    class GroupShuffleSplitEspiao(treino.GroupShuffleSplit):
        def split(self, X, y=None, groups=None):
            for tr, te in super().split(X, y, groups):
                visto.update(genes=X, tr=tr, te=te, grupos=np.asarray(groups))
                yield tr, te

    monkeypatch.setattr(treino, "GroupShuffleSplit", GroupShuffleSplitEspiao)
    return visto


def _treinar(base, destino, antibiotico="drogax"):
    treino.treinar(antibiotico, base, destino, especie="Bacteria ficticia",
                   base_id="teste")
    return json.loads((destino / f"{treino.chave(antibiotico)}.json").read_text("utf-8"))


# ------------------------------------------------------------- CT01: colunas

def test_ct01_colunas_identificadas_pelo_nome(base):
    """RF02: genótipo, antibiograma e cluster são achados sem configurar nada,
    mesmo com '#', maiúsculas e espaços variando entre exportações."""
    df = treino.carregar_base(base)
    assert treino._achar_coluna(df, "amr", "genotype") == "AMR genotypes"
    assert treino._achar_coluna(df, "ast", "phenotype") == "AST phenotypes"
    assert treino._achar_coluna(df, "snp", "cluster") == "SNP cluster"

    outro = pd.DataFrame(columns=["#AMR Genotypes ", "AST PHENOTYPES", "SNP Cluster",
                                  "Isolate", "Isolate identifiers"])
    assert treino._achar_coluna(outro, "amr", "genotype") == "#AMR Genotypes "
    assert treino._achar_coluna(outro, "isolate") == "Isolate"


def test_ct01_colunas_na_base_real():
    df = treino.carregar_base(AMOSTRA)
    for palavras in (("amr", "genotype"), ("ast", "phenotype"), ("snp", "cluster")):
        assert treino._achar_coluna(df, *palavras), palavras


def test_ct01_antibioticos_encontrados_na_base(base):
    """RF03: a plataforma lista o que dá para treinar e diz por que não dá."""
    achados = {a["nome_base"]: a for a in
               treino.antibioticos_disponiveis(treino.carregar_base(base))}
    assert achados["drogax"]["treinavel"]
    assert achados["drogax"]["n_resistente"] == 61 and achados["drogax"]["n_sensivel"] == 60
    assert not achados["drogay"]["treinavel"] and achados["drogay"]["motivo"]


# ------------------------------------------------ RN04: o rótulo de cada um

@pytest.mark.parametrize("ast, esperado", [
    ("drogax=R", 1),
    ("drogax=S", 0),
    ("outra=S,drogax=R", 1),
    ("drogax=I", None),
    ("drogax=SDD", None),
    ("drogax=NS", None),
    ("outra=R", None),
    (None, None),
])
def test_rn04_so_r_ou_s_viram_rotulo(ast, esperado):
    """RF04: resistente = 1, sensível = 0. Intermediário e afins não entram."""
    df = pd.DataFrame({"AST phenotypes": [ast]})
    valor = treino._rotulos(df, "drogax").iloc[0]
    if esperado is None:
        assert pd.isna(valor)
    else:
        assert valor == esperado


def test_genes_extraidos_da_coluna_de_genotipo():
    assert treino.extrair_genes("gyrA_S91F=POINT, mtrR=COMPLETE,,gyrA_S91F=POINT") == \
        ["gyrA_S91F", "mtrR"]
    assert treino.extrair_genes(None) == [] and treino.extrair_genes(float("nan")) == []


# ------------------------------------------- CT02: descarte dos incompletos

def test_ct02_isolados_incompletos_sao_descartados(base, tmp_path):
    """RF05 e RN01: sem antibiograma, sem genes, ou com resultado I/SDD, fica
    de fora. Só os 120 completos da base de mentira entram."""
    meta = _treinar(base, tmp_path / "m")
    total = len(fabrica.linhas())
    assert meta["n_total"] == total - fabrica.INCOMPLETAS == 120
    assert meta["n_resistente"] + meta["n_sensivel"] == meta["n_total"]
    assert meta["n_treino"] + meta["n_teste"] == meta["n_total"]


# ------------------------------------------- RN02: separação por cluster

def test_rn02_cluster_nunca_aparece_nos_dois_lados(base, tmp_path, espiao):
    """RF06: isolados do mesmo cluster genético ficam todos do mesmo lado."""
    _treinar(base, tmp_path / "m")
    grupos = espiao["grupos"]
    assert set(grupos[espiao["tr"]]).isdisjoint(grupos[espiao["te"]])
    assert len(espiao["te"]) > 0


@pytest.mark.skipif(not BASE_COMPLETA.exists(), reason="base completa ausente")
def test_rn02_na_base_real_do_ciprofloxacino(tmp_path, espiao):
    treino.treinar("ciprofloxacin", BASE_COMPLETA, tmp_path)
    grupos = espiao["grupos"]
    assert set(grupos[espiao["tr"]]).isdisjoint(grupos[espiao["te"]])


# --------------------------------------- RN03: genes contados só no treino

def test_rn03_gene_vira_variavel_so_com_3_isolados_no_treino(base, tmp_path, espiao):
    """RF07: a frequência é contada no treino, nunca na base inteira."""
    meta = _treinar(base, tmp_path / "m")
    genes, tr = espiao["genes"], espiao["tr"]
    no_treino = Counter(g for lista in genes.iloc[tr] for g in lista)
    esperado = sorted(g for g, n in no_treino.items() if n >= 3)
    assert meta["features"] == esperado
    assert "raro" not in meta["features"]
    assert meta["n_features"] == len(meta["features"])


# ---------------------------------------- CT04: os quatro modelos e a AUC

def test_ct04_quatro_modelos_treinados_e_avaliados(base, tmp_path):
    """RF08 e RF09: os quatro algoritmos treinam e cada um tem AUC no teste."""
    meta = _treinar(base, tmp_path / "m")
    ids = {m["id"] for m in meta["comparacao"]}
    assert ids == QUATRO
    for m in meta["comparacao"]:
        assert 0.0 <= m["auc"] <= 1.0, m
        assert m["sensibilidade"] is not None and m["especificidade"] is not None


def test_rn07_modelo_escolhido_e_o_de_maior_auc_no_teste(base, tmp_path):
    """RN07 e RNF03: maior AUC no teste; empate vai para a maior sensibilidade."""
    meta = _treinar(base, tmp_path / "m")
    melhor = max(meta["disponiveis"],
                 key=lambda d: (round(d["auc"], 4), d["sensibilidade"] or 0))
    assert meta["modelo_id"] == melhor["id"] == meta["recomendado"]


def test_rn05_um_antibiotico_por_execucao(base, tmp_path):
    """RN05: cada treino gera um modelo binário de um antibiótico só."""
    meta = _treinar(base, tmp_path / "m")
    assert meta["nome_base"] == "drogax"
    assert sorted(p.name for p in (tmp_path / "m").iterdir()) == \
        ["drogax.joblib", "drogax.json"]


def test_antibiotico_sem_dado_suficiente_e_recusado(base, tmp_path):
    with pytest.raises(ValueError, match="não tem dado suficiente"):
        _treinar(base, tmp_path / "m", "drogay")


# --------------------------------- CT06: outro antibiótico, mesmo pipeline

@pytest.mark.parametrize("antibiotico", ["tetracycline", "azithromycin"])
def test_ct06_outro_antibiotico_sem_mudar_o_codigo(antibiotico, tmp_path):
    """RF10 e RNF07: trocar o antibiótico é trocar um nome, mais nada."""
    treino.treinar(antibiotico, AMOSTRA, tmp_path)
    meta = json.loads((tmp_path / f"{antibiotico}.json").read_text("utf-8"))
    assert {m["id"] for m in meta["comparacao"]} == QUATRO
    assert meta["n_features"] > 0 and meta["metricas"]["auc"] > 0.5


# ------------------------------------------- RNF05: reproduz os números

@pytest.mark.skipif(not BASE_COMPLETA.exists(), reason="base completa ausente")
def test_rnf05_reproduz_os_numeros_do_documento(tmp_path):
    """728 usáveis, 585 no treino, 143 no teste e 58 genes, e o mesmo
    resultado ao treinar duas vezes."""
    metas = []
    for i in range(2):
        destino = tmp_path / str(i)
        treino.treinar("ciprofloxacin", BASE_COMPLETA, destino)
        metas.append(json.loads((destino / "ciprofloxacin.json").read_text("utf-8")))
    a, b = metas
    assert (a["n_total"], a["n_treino"], a["n_teste"], a["n_features"]) == (728, 585, 143, 58)
    assert a["versao"] == b["versao"] and a["features"] == b["features"]
    assert a["metricas"] == b["metricas"]

    versionado = json.loads(
        (config.PASTA_MODELOS / config.BASE_PADRAO / "ciprofloxacin.json").read_text("utf-8"))
    assert a["features"] == versionado["features"]
    assert a["metricas"]["auc"] == pytest.approx(versionado["metricas"]["auc"])


# ------------------------------------------- CT14: bases de outras fontes

def test_ct14_tsv_e_csv_dao_a_mesma_base(tmp_path):
    """RF01: a exportação em TSV é lida igual à em CSV."""
    csv_ = treino.carregar_base(fabrica.salvar(tmp_path / "b.csv"))
    tsv = treino.carregar_base(fabrica.salvar(tmp_path / "b.tsv", sep="\t"))
    pd.testing.assert_frame_equal(csv_, tsv)
