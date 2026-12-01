"""Previsão, painel, bases e permissões, pela API.

Casos de teste do documento: CT03, CT05, CT07, CT08, CT10, CT11, CT12, CT13,
CT14 e CT16.
"""

from __future__ import annotations

import time

import pytest

import fabrica
from conftest import cab
from test_acesso import _admin, _aprovado

BASE = "neisseria-gonorrhoeae"
CIPRO = f"{BASE}__ciprofloxacin"
ANTIBIOTICOS = [f"{BASE}__{a}" for a in ("azithromycin", "cefixime", "ceftriaxone",
                                         "ciprofloxacin", "penicillin", "tetracycline")]
QUATRO = ["regressao_logistica", "random_forest", "xgboost", "rede_neural"]


@pytest.fixture(scope="module")
def pesquisador(cliente, supabase):
    return _aprovado(cliente, supabase, "pesquisador.qa@uni.br")["token"]


@pytest.fixture(scope="module")
def outro(cliente, supabase):
    return _aprovado(cliente, supabase, "outro.qa@uni.br")["token"]


def _prever(cliente, token, antibiotico=CIPRO, genes=("gyrA_S91F", "parC_S87R"),
            modelo=None):
    return cliente.post("/api/prever", headers=cab(token), json={
        "antibiotico": antibiotico, "genes": list(genes), "modelo": modelo})


def _enviar(cliente, token, nome, conteudo=None, arquivo="base.csv", termo=True):
    conteudo = fabrica.texto() if conteudo is None else conteudo
    return cliente.post(
        "/api/bases", headers=cab(token),
        files={"arquivo": (arquivo, conteudo.encode("utf-8"), "text/csv")},
        data={"nome": nome, "especie": "Bacteria ficticia",
              "termo": "true" if termo else "false"})


# ------------------------------------------------------- CT07: a previsão

def test_ct07_previsao_com_genes_marcados(cliente, pesquisador):
    """RF03, RF11 e RF15: escolhe o antibiótico, marca os genes, recebe a
    probabilidade."""
    r = _prever(cliente, pesquisador)
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["classe"] == "resistente"
    assert 0 <= d["probabilidade"] <= 1 and d["probabilidade"] >= d["limiar"]
    assert d["genes_reconhecidos"] == ["gyrA_S91F", "parC_S87R"]
    assert d["contribuicoes"] and d["modelo"]["auc"]


def test_ct07_gene_desconhecido_e_ignorado_e_avisado(cliente, pesquisador):
    d = _prever(cliente, pesquisador, genes=("gyrA_S91F", "gene_inventado")).json()
    assert d["genes_reconhecidos"] == ["gyrA_S91F"]
    assert d["genes_ignorados"] == ["gene_inventado"]


def test_ct07_lista_de_genes_para_marcar(cliente, pesquisador):
    """RF15: a tela recebe só os genes que o modelo conhece."""
    d = cliente.get(f"/api/antibioticos/{CIPRO}/genes", headers=cab(pesquisador)).json()
    assert d["n_features"] == 58 == len(d["genes"])
    assert any(g["destaque"] for g in d["genes"])


@pytest.mark.parametrize("modelo", QUATRO)
def test_ct07_cada_um_dos_quatro_modelos_responde(cliente, pesquisador, modelo):
    d = _prever(cliente, pesquisador, modelo=modelo).json()
    assert d["modelo"]["id"] == modelo


def test_ct07_entradas_invalidas(cliente, pesquisador):
    assert _prever(cliente, pesquisador, genes=()).status_code == 400
    assert _prever(cliente, pesquisador, antibiotico=f"{BASE}__nada").status_code == 404
    assert _prever(cliente, pesquisador, modelo="svm").status_code == 422
    assert _prever(cliente, "token-falso").status_code == 401


# ------------------------------------------------------ CT05: o tempo

def test_ct05_previsao_responde_em_menos_de_2_segundos(cliente, pesquisador):
    """RNF01: minutos é o teto do documento; aqui o teto é 2 segundos."""
    _prever(cliente, pesquisador)                  # o primeiro carrega o modelo
    for ab in ANTIBIOTICOS:
        inicio = time.perf_counter()
        r = _prever(cliente, pesquisador, antibiotico=ab, genes=("mtrR",))
        assert r.status_code == 200, (ab, r.text)
        assert time.perf_counter() - inicio < 2.0, ab


# -------------------------------------------------------- CT08: o aviso

@pytest.mark.parametrize("ab", ANTIBIOTICOS)
def test_ct08_todo_resultado_vem_com_o_aviso(cliente, pesquisador, ab):
    """RF12 e RN06: nenhum resultado sai sem dizer que não é diagnóstico."""
    for modelo in QUATRO:
        aviso = _prever(cliente, pesquisador, antibiotico=ab, modelo=modelo).json()["aviso"]
        assert "não é diagnóstico" in aviso and "antibiograma" in aviso


def test_ct08_aviso_tambem_no_resultado_reaberto(cliente, pesquisador):
    aid = _prever(cliente, pesquisador).json()["analise_id"]
    d = cliente.get(f"/api/eu/analises/{aid}", headers=cab(pesquisador)).json()
    assert "não é diagnóstico" in d["aviso"]


# ---------------------------------------------- CT03: estatísticas da base

def test_ct03_estatisticas_do_tratamento_de_dados(cliente, pesquisador):
    """RF13: total de isolados, quantos têm antibiograma, quantos são usáveis
    e quantos genes viraram variáveis."""
    d = cliente.get("/api/base/resumo", headers=cab(pesquisador)).json()
    assert d["total_isolados"] >= d["com_ast"] >= d["usaveis"] > 0
    assert d["com_ast"] == 794
    assert (d["usaveis"], d["n_features"]) == (728, 58)
    assert d["n_antibioticos"] == 6


def test_rf14_filtro_por_antibiograma(cliente, pesquisador):
    """RF14: filtra os isolados que têm resultado para o antibiótico."""
    def total(**q):
        return cliente.get("/api/base/isolados", headers=cab(pesquisador),
                           params={"antibiotico": "ciprofloxacin", **q}).json()["total"]
    todos, r, s = total(), total(fenotipo="resistente"), total(fenotipo="sensivel")
    assert r > 0 and s > 0 and r + s == todos
    pagina = cliente.get("/api/base/isolados", headers=cab(pesquisador), params={
        "antibiotico": "ciprofloxacin", "fenotipo": "resistente"}).json()["isolados"]
    assert all("ciprofloxacin=R" in i["ast"] for i in pagina)


# ------------------------------------------------- CT16: painel e gráficos

def test_ct16_dados_da_comparacao_entre_modelos(cliente, pesquisador):
    """RF09 e RF16: a tela Modelos recebe os quatro com as métricas."""
    d = cliente.get("/api/modelos", params={"antibiotico": CIPRO},
                    headers=cab(pesquisador)).json()
    assert {m["id"] for m in d["comparacao"]} == set(QUATRO)
    assert all(m["auc"] is not None for m in d["comparacao"])
    assert d["importancias"] and d["validacao_cruzada"]["folds"] >= 2


def test_ct16_distribuicao_de_resistentes_e_sensiveis(cliente, pesquisador):
    """RF16: o painel recebe quantos resistentes e sensíveis cada base tem."""
    lista = cliente.get("/api/base/antibioticos", params={"base": BASE},
                        headers=cab(pesquisador)).json()
    assert len(lista) == 6
    for a in lista:
        assert a["n_resistente"] + a["n_sensivel"] == a["n_isolados"]
        assert a["auc"] is not None and a["confianca"] in ("alta", "media", "baixa")


# -------------------------------------------- CT10: o que o pesquisador não faz

@pytest.mark.parametrize("metodo, rota, corpo", [
    ("get", "/api/admin/usuarios", None),
    ("post", "/api/admin/usuarios", {"nome": "Intrusa", "email": "x@uni.br"}),
    ("post", "/api/admin/usuarios/1/papel", {"papel": "admin"}),
    ("post", "/api/admin/usuarios/1/ativo", {"ativo": False}),
    ("delete", "/api/admin/usuarios/1", None),
    ("get", "/api/equipe/solicitacoes", None),
    ("post", "/api/equipe/solicitacoes/1/decidir", {"aprovar": True}),
    ("get", "/api/notificacoes", None),
    ("post", "/api/antibioticos/treinar", {"antibiotico": "ciprofloxacin"}),
    ("post", f"/api/antibioticos/{CIPRO}/padrao", {"modelo": "xgboost"}),
    ("get", "/api/antibioticos/disponiveis", None),
])
def test_ct10_servidor_nega_o_que_e_da_equipe(cliente, pesquisador, metodo, rota, corpo):
    """RNF12: a recusa vem do servidor, não só de esconder o botão."""
    kw = {"headers": cab(pesquisador)}
    if corpo is not None:
        kw["json"] = corpo
    r = getattr(cliente, metodo)(rota, **kw)
    assert r.status_code == 403, (rota, r.status_code, r.text)


def test_ct10_base_de_fabrica_nao_sai(cliente, pesquisador):
    assert cliente.delete(f"/api/bases/{BASE}", headers=cab(pesquisador)).status_code == 400
    assert cliente.get(f"/api/bases/{BASE}/arquivo",
                       headers=cab(pesquisador)).status_code == 403


def test_ct10_sem_login_nada_abre(cliente):
    for rota in ("/api/eu", "/api/base/resumo", "/api/modelos", "/api/bases",
                 "/api/eu/analises"):
        assert cliente.get(rota).status_code == 401, rota


def test_ct10_equipe_faz_o_que_o_pesquisador_nao_faz(cliente):
    adm = _admin(cliente)
    assert cliente.get("/api/admin/usuarios", headers=cab(adm)).status_code == 200
    assert cliente.get("/api/antibioticos/disponiveis", headers=cab(adm)).status_code == 200
    r = cliente.post(f"/api/antibioticos/{CIPRO}/padrao", headers=cab(adm),
                     json={"modelo": "xgboost"})
    assert r.status_code == 200 and r.json()["modelo_padrao"] == "xgboost"
    cliente.post(f"/api/antibioticos/{CIPRO}/padrao", headers=cab(adm), json={"modelo": None})


# -------------------------------------- CT11 a CT13: o ciclo de uma base nova

def test_ct11_a_ct13_base_nova_do_envio_a_analise(cliente, supabase, pesquisador, outro):
    """US01 e US02. Um pesquisador envia a base, a equipe é avisada, ele
    treina, e outra pessoa faz uma análise com o modelo novo."""
    # CT11: sem aceitar o termo não entra.
    assert _enviar(cliente, pesquisador, "Base QA", termo=False).status_code == 400

    r = _enviar(cliente, pesquisador, "Base QA")
    assert r.status_code == 201, r.text
    d = r.json()
    base_id = d["id"]
    assert d["n_isolados"] == len(fabrica.linhas())          # US01: quantos isolados
    assert d["n_com_ast"] == len(fabrica.linhas()) - 1       # e quantos têm antibiograma
    assert [a["nome_base"] for a in d["treinaveis"]] == ["drogax"]

    # CT12: a equipe recebe o aviso e a base aparece para todo mundo.
    adm = _admin(cliente)
    avisos = cliente.get("/api/notificacoes", headers=cab(adm)).json()["avisos"]
    assert any(a["tipo"] == "base_nova" and "Base QA" in a["titulo"] for a in avisos)
    bases = {b["id"]: b for b in cliente.get("/api/bases", headers=cab(outro)).json()}
    assert base_id in bases and bases[base_id]["situacao"] == "aprovada"
    assert not bases[base_id]["posso_treinar"] and not bases[base_id]["posso_apagar"]

    # Só o dono (ou a equipe) treina e apaga.
    treinar = {"antibiotico": "drogax", "base": base_id}
    assert cliente.post("/api/antibioticos/treinar", headers=cab(outro),
                        json=treinar).status_code == 403
    r = cliente.post("/api/antibioticos/treinar", headers=cab(pesquisador), json=treinar)
    assert r.status_code == 200, r.text
    chave = r.json()["id"]
    assert chave == f"{base_id}__drogax"
    assert cliente.post("/api/antibioticos/treinar", headers=cab(pesquisador), json={
        "antibiotico": "drogay", "base": base_id}).status_code == 422

    # CT13: outra pessoa analisa com o modelo da base nova.
    p = _prever(cliente, outro, antibiotico=chave, genes=("geneR_S91F", "mtrR"))
    assert p.status_code == 200, p.text
    assert p.json()["classe"] == "resistente" and "não é diagnóstico" in p.json()["aviso"]
    assert _prever(cliente, outro, antibiotico=chave,
                   genes=("mtrR",)).json()["classe"] == "sensivel"

    # E o dono remove: some a base e o modelo.
    assert cliente.delete(f"/api/bases/{base_id}", headers=cab(outro)).status_code == 403
    r = cliente.delete(f"/api/bases/{base_id}", headers=cab(pesquisador))
    assert r.status_code == 200, r.text
    from api import config
    assert not (config.PASTA_MODELOS / base_id).exists()
    assert _prever(cliente, outro, antibiotico=chave).status_code == 404
    assert base_id not in {b["id"] for b in
                           cliente.get("/api/bases", headers=cab(outro)).json()}


# ------------------------------------------ CT14: bases de outras fontes

def test_ct14_base_em_tsv_e_aceita(cliente, outro):
    r = _enviar(cliente, outro, "Base TSV", fabrica.texto(sep="\t"), arquivo="base.tsv")
    assert r.status_code == 201, r.text
    assert r.json()["n_isolados"] == len(fabrica.linhas())
    cliente.delete(f"/api/bases/{r.json()['id']}", headers=cab(outro))


@pytest.mark.parametrize("conteudo, arquivo, status, trecho", [
    ("Isolate,AST phenotypes\nA,drogax=R\n", "sem-genes.csv", 422, "genótipo"),
    ("Isolate,AMR genotypes\nA,mtrR=COMPLETE\n", "sem-ast.csv", 422, "antibiograma"),
    (fabrica.texto().split("\n", 1)[0] + "\nA,,,,,drogax=R,mtrR=COMPLETE\n",
     "curta.csv", 422, "mínimo"),
    ("qualquer coisa", "planilha.xlsx", 400, ".csv"),
])
def test_ct14_base_que_nao_serve_e_recusada_com_motivo(cliente, outro, conteudo,
                                                       arquivo, status, trecho):
    r = _enviar(cliente, outro, f"Ruim {arquivo}", conteudo, arquivo=arquivo)
    assert r.status_code == status, r.text
    assert trecho in r.json()["detail"]


def test_limite_de_bases_por_pesquisador(cliente, supabase):
    tok = _aprovado(cliente, supabase, "cota.qa@uni.br")["token"]
    ids = []
    for i in range(3):
        r = _enviar(cliente, tok, f"Cota {i}")
        assert r.status_code == 201, r.text
        ids.append(r.json()["id"])
    assert _enviar(cliente, tok, "Cota 3").status_code == 409
    for base_id in ids:
        cliente.delete(f"/api/bases/{base_id}", headers=cab(tok))
