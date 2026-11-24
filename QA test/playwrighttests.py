import os
import re
from pathlib import Path
from playwright.sync_api import Page, expect


# Lê automaticamente o arquivo .env (da raiz ou de plataforma/.env)
def _carregar_env():
    pasta_atual = Path(__file__).resolve().parent
    for caminho in [pasta_atual / ".env", Path(".env"), Path("plataforma/.env")]:
        if caminho.exists():
            for linha in caminho.read_text(encoding="utf-8").splitlines():
                linha = linha.strip()
                if linha and not linha.startswith("#") and "=" in linha:
                    chave, valor = linha.split("=", 1)
                    os.environ.setdefault(chave.strip(), valor.strip().strip("'\""))


_carregar_env()

BASE_URL = os.getenv("PLAYWRIGHT_BASE_URL", "https://bionalya-uvqh.onrender.com")
EMAIL_TESTE = os.getenv("PLAYWRIGHT_EMAIL", "")
SENHA_TESTE = os.getenv("PLAYWRIGHT_SENHA", "")


def test_pagina_inicial_e_modo_escuro(page: Page):
    page.goto(f"{BASE_URL}/inicio.html", timeout=90000)

    # Verifica título e cabeçalho principal
    expect(page).to_have_title(re.compile("Bionalya"))
    expect(page.locator("h1")).to_contain_text("Resistência prevista a partir do genoma")

    # Testa o botão de alternar para Modo Escuro
    botao_tema = page.locator("[data-tema-botao]")
    expect(botao_tema).to_have_attribute("aria-pressed", "false")
    botao_tema.click()
    expect(botao_tema).to_have_attribute("aria-pressed", "true")


def test_login_invalido_mostra_erro(page: Page):
    page.goto(f"{BASE_URL}/login.html")
    page.locator("#email").fill("naoexiste@universidade.br")
    page.locator("#senha").fill("SenhaErrada123")
    page.locator("#form-login button[type='submit']").click()

    recado = page.locator("#recado")
    expect(recado).to_be_visible()
    expect(recado).to_contain_text("E-mail ou senha incorretos.")


def test_fluxo_previsao_resistencia_ciprofloxacino(page: Page):
    # 1. Faz o login
    page.goto(f"{BASE_URL}/login.html")
    page.locator("#email").fill(EMAIL_TESTE)
    page.locator("#senha").fill(SENHA_TESTE)
    page.locator("#form-login button[type='submit']").click()
    expect(page).to_have_url(re.compile("index.html"))

    # 2. Vai para a tela de Nova Análise
    page.goto(f"{BASE_URL}/nova-analise.html")

    # Aguarda os genes carregarem na lista
    lista_genes = page.locator("#lista-genes")
    expect(lista_genes.locator("input[name='gene']").first).to_be_visible()

    # 3. Testa validação de erro ao tentar analisar sem marcar nenhum gene
    page.locator("#btn-analisar").click()
    expect(page.locator("#recado")).to_contain_text("Marque pelo menos um gene")

    # 4. Seleciona o antibiótico Ciprofloxacino
    page.locator("#antibiotico").select_option("neisseria-gonorrhoeae__ciprofloxacin")

    # 5. Filtra e marca os genes ligados à resistência (gyrA_S91F e parC_S87R)
    page.locator("#busca").fill("gyrA_S91F")
    page.locator("input[name='gene'][value='gyrA_S91F']").check()

    page.locator("#busca").fill("parC_S87R")
    page.locator("input[name='gene'][value='parC_S87R']").check()

    # 6. Submete a análise
    page.locator("#btn-analisar").click()

    # 7. Valida o resultado na tela resultado.html
    expect(page).to_have_url(re.compile("resultado.html"))
    expect(page.locator("#etiqueta-classe")).to_have_text("Resistente")
    expect(page.locator("#probabilidade")).to_contain_text("%")
    expect(page.locator("#contribuicoes")).to_contain_text("gyrA_S91F")

    page.wait_for_timeout(2000)