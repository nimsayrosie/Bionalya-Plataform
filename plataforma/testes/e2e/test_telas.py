"""O que uma pessoa faz nas telas, do login ao resultado.

Casos de teste do documento: CT05, CT07, CT08, CT09, CT10, CT11, CT13, CT15
e CT16, agora clicando nas telas em vez de chamar a API.
"""

from __future__ import annotations

import re
import time

import pytest

pytest.importorskip("playwright", reason="Playwright não instalado")
from playwright.sync_api import expect  # noqa: E402

import fabrica  # noqa: E402
from conftest import cab
from test_acesso import _aprovado

CIPRO = "neisseria-gonorrhoeae__ciprofloxacin"
SENHA = "SenhaBoa123"


def entrar(page, email, senha=SENHA):
    page.goto("/login.html")
    page.fill("#email", email)
    page.fill("#senha", senha)
    page.click("#form-login button[type=submit]")
    page.wait_for_url("**/index.html")


@pytest.fixture(scope="module")
def pesquisadora(cliente, supabase):
    email = "telas.qa@uni.br"
    _aprovado(cliente, supabase, email)
    return email


def _analisar(page, antibiotico, genes):
    page.goto("/nova-analise.html")
    page.select_option("#antibiotico", antibiotico)
    for g in genes:
        page.check(f'#lista-genes input[value="{g}"]')
    page.click("#btn-analisar")
    page.wait_for_url("**/resultado.html")


# ------------------------------------------------------------ CT09: entrar

def test_ct09_senha_errada_avisa_e_fica_no_login(page, pesquisadora, erros_js):
    page.goto("/login.html")
    page.fill("#email", pesquisadora)
    page.fill("#senha", "SenhaErrada99")
    page.click("#form-login button[type=submit]")
    expect(page.locator("#recado")).to_be_visible()
    expect(page).to_have_url(re.compile(r"login\.html"))


def test_ct09_entrar_e_ver_o_painel(page, pesquisadora, erros_js):
    """CT03 e RF13 na tela: o painel mostra os números da base."""
    entrar(page, pesquisadora)
    expect(page.locator('[data-campo="usaveis"]')).to_have_text("728")
    expect(page.locator('[data-campo="n_features"]')).to_have_text("58")
    expect(page.locator("[data-usuario]")).to_have_text("Pessoa")


def test_ct09_sem_login_a_tela_manda_para_o_login(page, erros_js):
    page.goto("/nova-analise.html")
    page.wait_for_url(re.compile(r"login\.html\?volta=nova-analise\.html"))


def test_ct09_sair_encerra_a_sessao(page, pesquisadora, erros_js):
    entrar(page, pesquisadora)
    page.click("[data-sair]")
    page.wait_for_url("**/login.html")
    page.goto("/conta.html")
    page.wait_for_url(re.compile(r"login\.html"))


# --------------------------------------------- CT07, CT08 e CT05: a análise

def test_ct07_da_marcacao_dos_genes_ao_resultado(page, pesquisadora, erros_js):
    """RF11, RF15 e RNF01: marca os genes, analisa, vê a probabilidade."""
    entrar(page, pesquisadora)
    inicio = time.perf_counter()
    _analisar(page, CIPRO, ["gyrA_S91F", "parC_S87R"])
    expect(page.locator("#etiqueta-classe")).to_have_text("Resistente")
    assert time.perf_counter() - inicio < 10           # CT05: segundos, não dias
    expect(page.locator("#probabilidade")).to_contain_text("%")
    expect(page.locator("#contribuicoes")).to_contain_text("gyrA_S91F")
    expect(page.locator("#m-auc")).not_to_have_text("—")


def test_ct07_resultado_explica_os_numeros(page, pesquisadora, erros_js):
    """U02 do teste com usuários: cada número do resultado vem com explicação."""
    entrar(page, pesquisadora)
    _analisar(page, CIPRO, ["gyrA_S91F", "parC_S87R"])
    expect(page.locator("#explica-probabilidade")).to_be_visible()
    expect(page.locator("#explica-probabilidade")).to_contain_text("limiar")
    expect(page.locator("section[aria-labelledby=t-confianca] .explica")).to_have_count(3)


def test_ct07_sem_mutacao_sai_sensivel(page, pesquisadora, erros_js):
    entrar(page, pesquisadora)
    _analisar(page, CIPRO, ["mtrR"])
    expect(page.locator("#etiqueta-classe")).to_have_text("Sensível")


def test_ct08_aviso_aparece_junto_do_resultado(page, pesquisadora, erros_js):
    """RF12 e RN06: o aviso está na tela, visível, não só na resposta da API."""
    entrar(page, pesquisadora)
    _analisar(page, CIPRO, ["gyrA_S91F"])
    aviso = page.locator("#texto-aviso")
    expect(aviso).to_be_visible()
    expect(aviso).to_contain_text("não é diagnóstico")


def test_ct07_busca_filtra_a_lista_de_genes(page, pesquisadora, erros_js):
    entrar(page, pesquisadora)
    page.goto("/nova-analise.html")
    page.select_option("#antibiotico", CIPRO)
    page.fill("#busca", "parC")
    visiveis = page.locator("#lista-genes li:visible")
    expect(visiveis.first).to_be_visible()
    for texto in visiveis.all_inner_texts():
        assert "parC" in texto


def test_historico_na_minha_conta(page, pesquisadora, erros_js):
    """RNF10.6: a análise feita aparece em Minha conta."""
    entrar(page, pesquisadora)
    _analisar(page, CIPRO, ["gyrA_S91F", "parC_S87R"])
    page.goto("/conta.html")
    expect(page.get_by_text("Ciprofloxacino").first).to_be_visible()


# ----------------------------------------------- CT10: o que não é dela

@pytest.mark.parametrize("tela", ["usuarios.html", "equipe.html"])
def test_ct10_pesquisador_nao_abre_tela_restrita(page, pesquisadora, erros_js, tela):
    entrar(page, pesquisadora)
    page.goto(f"/{tela}")
    page.wait_for_url("**/index.html")


def test_ct10_menu_nao_mostra_o_que_e_da_equipe(page, pesquisadora, erros_js):
    entrar(page, pesquisadora)
    for el in page.locator('[data-papel="admin"], [data-papel="equipe"], '
                           '[data-so-equipe]').all():
        expect(el).to_be_hidden()


def test_ct10_admin_ve_a_tela_de_usuarios(page, erros_js):
    entrar(page, "admin@teste.br", "SenhaAdmin123")
    page.goto("/usuarios.html")
    expect(page).to_have_url(re.compile(r"usuarios\.html"))
    expect(page.get_by_text("telas.qa@uni.br").first).to_be_visible()


# --------------------------------------- CT11 e CT13: base nova pela tela

def test_ct11_e_ct13_enviar_base_e_analisar_com_ela(page, pesquisadora, cliente,
                                                     erros_js, tmp_path):
    """US01: envia a base pela tela e vê quantos isolados têm antibiograma.
    Depois treina e analisa com o modelo novo."""
    entrar(page, pesquisadora)
    page.goto("/bases.html")
    arquivo = fabrica.salvar(tmp_path / "base-tela.csv")
    page.set_input_files("#arquivo", str(arquivo))
    page.fill("#nome", "Base pela tela")
    page.fill("#especie", "Bacteria ficticia")
    page.check("#termo")
    page.click("#btn-enviar")
    n = len(fabrica.linhas())
    expect(page.locator(".recado-ok")).to_contain_text(f"{n} isolados, {n - 1} com antibiograma")

    # O treino leva segundos; pela API, para o teste não depender do tempo da tela.
    token = page.evaluate("localStorage.getItem('bionalya-token')")
    r = cliente.post("/api/antibioticos/treinar", headers=cab(token),
                     json={"antibiotico": "drogax", "base": "base-pela-tela"})
    assert r.status_code == 200, r.text

    _analisar(page, "base-pela-tela__drogax", ["geneR_S91F"])
    expect(page.locator("#etiqueta-classe")).to_have_text("Resistente")
    expect(page.locator("#texto-aviso")).to_contain_text("não é diagnóstico")
    cliente.delete("/api/bases/base-pela-tela", headers=cab(token))


def test_ct11_base_sem_aceitar_o_termo(page, pesquisadora, erros_js, tmp_path):
    entrar(page, pesquisadora)
    page.goto("/bases.html")
    page.set_input_files("#arquivo", str(fabrica.salvar(tmp_path / "b.csv")))
    page.fill("#nome", "Sem termo")
    page.fill("#especie", "Bacteria ficticia")
    page.click("#btn-enviar")
    expect(page.locator("#recado")).to_contain_text("termo")


# ---------------------------------------------- CT16: modelos e gráficos

def test_ct16_tela_modelos_compara_os_quatro(page, pesquisadora, erros_js):
    """RF09 e RF16."""
    entrar(page, pesquisadora)
    page.goto("/modelos.html")
    page.select_option("#antibiotico", CIPRO)
    linhas = page.locator("#corpo-tabela tr")
    expect(linhas).to_have_count(4)
    for nome in ("Random Forest", "Regressão Logística", "XGBoost", "Redes Neurais"):
        expect(page.locator("#corpo-tabela")).to_contain_text(nome)
    expect(page.locator("#corpo-tabela").get_by_text("Em uso")).to_have_count(1)
    expect(page.locator("#importancias")).not_to_be_empty()


def test_ct16_tela_modelos_explica_os_termos(page, pesquisadora, erros_js):
    """U01 do teste com usuários: a tela explica os números e os quatro modelos."""
    entrar(page, pesquisadora)
    page.goto("/modelos.html")
    page.select_option("#antibiotico", CIPRO)
    numeros = page.locator("#legenda-numeros")
    for termo in ("AUC", "Sensibilidade", "Especificidade", "Falsos negativos", "Em uso"):
        expect(numeros.locator("dt", has_text=termo)).to_be_visible()
    modelos = page.locator("#legenda-modelos")
    for nome in ("Regressão Logística", "Random Forest", "XGBoost", "Redes Neurais"):
        expect(modelos.locator("dt", has_text=nome)).to_be_visible()
    # a régua da AUC marca o modelo em uso
    expect(page.locator("#escala-marcador")).to_be_visible()
    expect(page.locator("#escala-texto")).to_contain_text("em uso: 0,9")


# ------------------------------------------------- CT15: tema e contraste

def test_ct15_tema_claro_e_escuro(page, pesquisadora, erros_js):
    page.goto("/login.html")
    html = page.locator("html")
    botao = page.locator("[data-tema-botao]").first
    antes = html.get_attribute("data-theme")
    botao.click()
    depois = html.get_attribute("data-theme")
    assert depois in ("dark", "light") and depois != antes
    page.reload()
    expect(html).to_have_attribute("data-theme", depois)     # a escolha fica guardada


TELAS_PUBLICAS = ["inicio.html", "login.html", "cadastro.html", "esqueci-senha.html"]
TELAS_LOGADAS = ["index.html", "nova-analise.html", "modelos.html", "bases.html",
                 "isolados.html", "antibioticos.html", "conta.html"]


def _sem_violacao(page, tema):
    """axe-core, a mesma ferramenta do Lighthouse, nas regras WCAG 2 A e AA."""
    from axe_playwright_python.sync_playwright import Axe
    page.evaluate(f"document.documentElement.setAttribute('data-theme', '{tema}')")
    r = Axe().run(page, options={"runOnly": {"type": "tag",
                                             "values": ["wcag2a", "wcag2aa"]}})
    assert r.violations_count == 0, r.generate_report()


@pytest.mark.parametrize("tema", ["light", "dark"])
@pytest.mark.parametrize("tela", TELAS_PUBLICAS)
def test_ct15_acessibilidade_telas_publicas(page, erros_js, tela, tema):
    page.goto(f"/{tela}")
    page.wait_for_load_state("networkidle")
    _sem_violacao(page, tema)


@pytest.mark.parametrize("tema", ["light", "dark"])
@pytest.mark.parametrize("tela", TELAS_LOGADAS)
def test_ct15_acessibilidade_telas_logadas(page, pesquisadora, erros_js, tela, tema):
    entrar(page, pesquisadora)
    page.goto(f"/{tela}")
    page.wait_for_load_state("networkidle")
    _sem_violacao(page, tema)
