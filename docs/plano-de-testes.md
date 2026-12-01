# Plano de qualidade e testes

Texto da **Seção 6** do documento de processo, atualizado para a bateria automatizada.
Os casos CT01 a CT16 mantêm a numeração do documento. Os casos CT17 em diante são novos.
A última parte lista o que fica desatualizado em **outras seções** do documento depois desta mudança.

Como rodar, da pasta `plataforma/`:

```bash
pip install -r requirements-dev.txt
python -m playwright install chromium      # só na primeira vez
python -m pytest                           # tudo: 176 testes, cerca de 1 min e meio
python -m pytest -m "not e2e"              # sem os testes de tela: 135 testes, ~35 s
python -m pytest -m e2e                    # só os de tela: 41 testes, ~50 s
```

Nada disso precisa de chave, de internet ou do Supabase de verdade: os testes usam um
Supabase de mentira, um banco SQLite temporário e cópias temporárias dos modelos. Rodar
os testes não altera nenhum arquivo do repositório.

---

## 6. Plano de Qualidade e Testes

A verificação começou manual, em sessões de teste exploratório sobre o sistema em
funcionamento, e foi automatizada na etapa final. Hoje toda alteração enviada ao GitHub
dispara 176 testes automáticos (GitHub Actions, arquivo `.github/workflows/testes.yml`),
e uma alteração que quebre qualquer um deles aparece como reprovada no pull request antes
de chegar à hospedagem.

A bateria manual cobria bem os fluxos de ponta a ponta, mas não protegia contra regressão:
qualquer alteração exigia repetir tudo à mão. Esse era o ponto que a equipe tinha
identificado como melhoria de processo de maior retorno, e foi o que se fez. Os casos de
teste manuais da versão anterior viraram testes automáticos com a mesma numeração. A
inspeção visual (CT15) continua parcialmente manual, porque bom gosto não se automatiza.
O contraste e a legibilidade para leitor de tela, porém, passaram a ser medidos.

### 6.1 Estratégia de Verificação e Validação

São quatro níveis de teste, todos automatizados:

**Teste de unidade, sobre o pipeline de dados** (`testes/test_pipeline.py`, 24 testes).
Confere cada regra de negócio isoladamente, sobre uma base de isolados fictícia montada
para que cada regra tenha um caso que a prove: um isolado sem antibiograma, um sem genes,
um com resultado intermediário, um gene presente em só dois isolados. Inclui a
reprodutibilidade dos números do documento (RNF05), treinando duas vezes sobre a base
real e comparando.

**Teste de qualidade dos modelos** (`testes/test_qualidade_modelos.py`, 34 testes).
Funciona como portão de qualidade: lê os modelos que vão para a hospedagem e reprova a
alteração se a AUC do modelo principal cair abaixo de 0,85 (RNF02), se os falsos
negativos do ciprofloxacino passarem de 2 (RNF03), se o modelo recomendado não for o de
maior AUC no teste (RN07), ou se um modelo de confiança baixa chegar à tela sem alerta
(RNF09). Também confere que os números de cada modelo fecham entre si e que o modelo
responde de forma biologicamente coerente (mutações em gyrA e parC levam a "resistente").

**Teste de integração, pela API** (`testes/test_previsao_e_bases.py`, `test_acesso.py`,
`test_lgpd_e_analises.py` e `test_token.py`, 77 testes). Chama as rotas da API como as
telas chamam e confere a resposta: previsão, painel, envio e remoção de bases, treino,
cadastro, login, papéis, histórico e prazos da LGPD. Verifica que o servidor recusa toda
operação acima do papel de quem pede, e não só que a tela esconde o botão (RNF12).

**Teste de sistema e de aceitação, pelas telas** (`testes/e2e/test_telas.py`, 41 testes).
Um navegador de verdade (Chromium, controlado pelo Playwright) abre a plataforma e faz o
que uma pessoa faria: entra, marca os genes, analisa, lê o resultado, envia uma base. Em
cada tela também roda o axe-core, a mesma ferramenta de acessibilidade usada pelo
Lighthouse do Google, nas regras WCAG 2 níveis A e AA, nos modos claro e escuro. Qualquer
erro de JavaScript na página também reprova o teste.

**Integração contínua.** O GitHub Actions roda os dois blocos em paralelo a cada push e a
cada pull request: "API, dados e modelos" e "Telas e acessibilidade". Quando um teste de
tela falha, a captura da tela no momento da falha fica disponível para download na
própria execução.

**Execução das atividades.** André Vieira Prado e Yasmin Lourdes e Silva executaram a
bateria manual da versão anterior, que serviu de roteiro para a automação: o acesso com a
conta de usuário, o envio de uma nova base, a conferência com a conta de administrador e a
análise com a base nova. Ambos também fizeram a inspeção visual das páginas, dos botões e
dos temas.

**O que não foi feito.** Não houve medição de cobertura de código nem teste de carga.
A avaliação com usuários foi feita com três pessoas, com questionário SUS respondido
depois da sessão, mas sem medida de tempo nem de erro por tarefa (Seção 6.3).

### 6.2 Casos de Teste

Em "Como é verificado", o nome é o do arquivo em `plataforma/testes/`. Todos os casos
passaram na execução de 22/11/2026.

| Código | Requisito | Descrição do teste | Como é verificado |
|---|---|---|---|
| CT01 | RF01, RF02, RF03 | Importar a base de isolados e conferir se as colunas de genótipo, antibiograma e cluster genético são identificadas automaticamente, inclusive com `#`, maiúsculas e espaços variando | `test_pipeline.py` (3 testes) |
| CT02 | RF05, RN01 | Conferir se isolados sem lista de genes, sem antibiograma ou com resultado intermediário são descartados do treinamento | `test_pipeline.py` |
| CT03 | RF13, RNF06 | Conferir as estatísticas do tratamento de dados: total de isolados, 794 com antibiograma, 728 usáveis e 58 genes como variáveis, na API e no painel | `test_previsao_e_bases.py`, `e2e/test_telas.py` |
| CT04 | RF08, RF09, RNF02 | Treinar os quatro modelos para um antibiótico e conferir se a AUC de cada um é calculada e exibida para comparação | `test_pipeline.py`, `test_qualidade_modelos.py` (6 antibióticos) |
| CT05 | RNF01 | Medir o tempo entre informar o perfil genético e receber a previsão: menos de 2 segundos pela API, para os seis antibióticos, e menos de 10 segundos pela tela, contando o carregamento | `test_previsao_e_bases.py`, `e2e/test_telas.py` |
| CT06 | RF10, RNF07 | Repetir o treinamento para outros antibióticos (tetraciclina, azitromicina) sem alterar a lógica do pipeline | `test_pipeline.py` |
| CT07 | RF03, RF11, RF15 | Selecionar o antibiótico, marcar os genes de um isolado e conferir a probabilidade, a classe, os genes reconhecidos e ignorados, com cada um dos quatro modelos | `test_previsao_e_bases.py` (8 testes), `e2e/test_telas.py` (4 testes) |
| CT08 | RF12, RN06 | Conferir se o aviso de protótipo de pesquisa aparece junto de todo resultado: 6 antibióticos × 4 modelos, no resultado reaberto do histórico e visível na tela | `test_previsao_e_bases.py` (7 testes), `e2e/test_telas.py` |
| CT09 | RNF11 | Entrar com conta de usuário comum e de administrador, conferindo que a senha é aceita, a sessão é criada, a senha errada é recusada e a sessão termina ao sair | `test_acesso.py`, `test_token.py`, `e2e/test_telas.py` (4 testes) |
| CT10 | RNF12 | Conferir que a conta de usuário comum não alcança as funções restritas: 11 rotas de equipe e administrador respondem 403, as telas restritas redirecionam e o menu não as mostra | `test_previsao_e_bases.py` (14 testes), `e2e/test_telas.py` (4 testes) |
| CT11 | RF01 (integração) | Com conta de usuário comum, enviar uma nova base, com e sem o aceite do termo de responsabilidade | `test_previsao_e_bases.py`, `e2e/test_telas.py` |
| CT12 | RF01 (sistema) | Conferir que a equipe é avisada da base nova e que ela passa a constar como disponível para todos | `test_previsao_e_bases.py` |
| CT13 | RF01 (aceitação) | Com outra conta de usuário comum, realizar uma análise usando o modelo da base recém-adicionada; conferir que só o dono treina e apaga | `test_previsao_e_bases.py`, `e2e/test_telas.py` |
| CT14 | RF01, RNF07 | Importar bases em CSV e TSV e conferir que são aceitas; conferir que bases sem genótipo, sem antibiograma, curtas demais ou em formato errado são recusadas com o motivo | `test_pipeline.py`, `test_previsao_e_bases.py` (5 testes) |
| CT15 | RNF04 | Tema claro e escuro, com a escolha guardada; contraste e nomes acessíveis (WCAG 2 AA, axe-core) em 11 telas nos dois temas | `e2e/test_telas.py` (23 testes) e inspeção visual |
| CT16 | RF09, RF16 | Conferir se o painel recebe e exibe a comparação entre os quatro modelos e a distribuição de resistentes e sensíveis, e se a tela Modelos explica cada número e cada modelo (U01) | `test_previsao_e_bases.py`, `e2e/test_telas.py` (2 testes) |
| CT17 | RN02, RF06 | Conferir que nenhum cluster genético aparece ao mesmo tempo no treino e no teste, na base fictícia e na base real do ciprofloxacino | `test_pipeline.py` |
| CT18 | RN03, RF07 | Conferir que só viram variável os genes presentes em pelo menos 3 isolados **do treino**, e que o gene raro fica de fora | `test_pipeline.py` |
| CT19 | RN04, RF04 | Conferir que só R vira resistente (1) e só S vira sensível (0); I, SDD, NS e ausente não geram rótulo | `test_pipeline.py` (8 casos) |
| CT20 | RN05, RN07 | Conferir que cada treino gera um modelo de um único antibiótico e que o modelo escolhido é o de maior AUC no teste, com desempate pela sensibilidade | `test_pipeline.py`, `test_qualidade_modelos.py` |
| CT21 | RNF05 | Treinar o ciprofloxacino duas vezes sobre a base completa e conferir 728 usáveis, 585 de treino, 143 de teste, 58 variáveis e as mesmas métricas nas duas | `test_pipeline.py` |
| CT22 | RNF02, RNF03, RN08, RNF09 | Portão de qualidade dos modelos versionados: AUC ≥ 0,85 nos de confiança alta e média, no máximo 2 falsos negativos no ciprofloxacino e alerta em todo modelo de confiança baixa | `test_qualidade_modelos.py` (8 testes) |
| CT23 | RNF10 | Consentimento no cadastro, histórico de análises visível só ao dono e apagável, limpeza automática após 90 dias e conta desativada apagada após 12 meses | `test_lgpd_e_analises.py` (7 testes), `e2e/test_telas.py` |
| CT24 | RNF10.7 | Ler o arquivo de um isolado em vários formatos sem gravá-lo e recusar arquivo inválido | `test_lgpd_e_analises.py` (4 testes) |

### 6.3 Testes de Aceitação e Avaliação com Usuários

Os critérios de aceitação das histórias de usuário são verificados executando cada
história de ponta a ponta, agora também de forma automática:

| História | Critério | Onde é verificado |
|---|---|---|
| US01 | Importar uma base e ver quantos isolados têm antibiograma | CT11 e CT13: a tela de bases mostra "124 isolados, 123 com antibiograma" logo após o envio |
| US02 | Escolher o antibiótico-alvo | CT07 e CT13: a análise é feita com um antibiótico de fábrica e com um treinado na base nova |
| US03 | Comparar os quatro modelos lado a lado | CT16: a tela Modelos mostra os quatro, com um marcado "Em uso" |
| US04 | Inserir o perfil genético e receber a probabilidade | CT07: genes marcados na tela, resultado com classe e probabilidade |
| US05 | Ver o aviso de que é protótipo | CT08: aviso visível em todo resultado |

O caso mais completo continua sendo o da base nova, que envolve três histórias e mais de
um papel. Uma pesquisadora envia a base pela tela e vê quantos isolados têm antibiograma.
A equipe recebe o aviso, e a base aparece para todos. Ela treina o modelo, e outra pessoa
faz uma análise com ele. Uma terceira conta tenta treinar e apagar a base e é recusada pelo
servidor. A plataforma deixou de exigir aprovação da equipe para uma base nova: a base
passa a valer na hora, e a equipe é avisada. Por isso o CT12 agora confere o aviso, e não
mais a aprovação.

**Avaliação com usuários.** Três pessoas (P1, P2 e P3) usaram a plataforma em
sessões acompanhadas pela equipe, fazendo análises e lendo o resultado. As três
concluíram o uso sem dificuldades. As sessões não foram cronometradas nem registradas em
ficha de observação. Depois das sessões, em 01/12/2026, as três responderam por mensagem
o questionário SUS (*System Usability Scale*), um questionário padrão de dez frases que
dá uma nota de facilidade de uso de 0 a 100, e seis perguntas abertas. As respostas são
usadas sem identificar os participantes.

| Participante | Formação | Contato com antibiograma | Nota SUS |
|---|---|---|---|
| P1 | Ciência da Computação, 3º período | Não | 75,0 |
| P2 | Sistemas de Informação, 2º período | Não | 62,5 |
| P3 | Curso técnico em Enfermagem | Com resultados laboratoriais na formação, não necessariamente antibiograma | 95,0 |
| **Média** | | | **77,5** |

A média de 77,5 fica acima de 68, a referência usual para um sistema de usabilidade
média. A nota mais baixa (62,5) é de P2, que também relatou não entender de início
alguns indicadores do resultado.

**O que as respostas abertas mostram:**

- **O aviso de protótipo funciona.** Os três lembraram de ter visto o aviso de que a
  plataforma não tem validação clínica. Os três disseram que **não** usariam o resultado
  para decidir o tratamento de um paciente, e dois citaram a falta de validação clínica
  como motivo. Esse era o comportamento esperado pelo RN06 e pelo RF12.
- **O que foi mais fácil:** a análise por arquivo (P1) e a consulta e visualização dos
  resultados por antibiótico (P2 e P3).
- **O ponto mais difícil foi o mesmo para os três:** entender a diferença entre os
  modelos de predição.
- **Termos técnicos:** dois não reconheceram alguns nomes de genes e mutações (P1 e P3),
  e um não entendeu de início alguns indicadores do resultado (P2).
- **O que mudariam primeiro:** os três pediram explicações dos resultados e dos termos
  técnicos, com sugestões de exemplos (P2) e de uma legenda (P3).

| Código | Problema | Quantos relataram | Melhoria | Situação |
|---|---|---|---|---|
| U01 | Diferença entre os quatro modelos não é clara | 3 de 3 | Seção "Como ler esta tabela" na tela Modelos: o que é AUC, sensibilidade, especificidade, falso negativo e "Em uso", e uma frase simples sobre cada modelo | **Corrigido.** Verificado por teste de tela (CT16) e pelo axe-core nos dois temas |
| U02 | Indicadores e termos técnicos sem explicação | 3 de 3 | Na tela do resultado, uma frase curta sob a probabilidade, o limiar, a AUC, a sensibilidade e o número de isolados do treino | **Corrigido.** Verificado por teste de tela (CT07) |
| U03 | Nomes de genes e mutações pouco familiares | 2 de 3 | Explicar o formato do nome (gene\_mutação, como gyrA\_S91F) na Nova análise | Proposto |

**Limitações.** O grupo é pequeno, e o perfil não é o público-alvo principal: dois
participantes são de computação, e nenhum trabalha com antibiograma. O questionário foi
respondido depois da sessão, de memória. Não há medida de tempo nem de erro por tarefa.
Os resultados apontam onde a plataforma é difícil de entender, mas não substituem uma
avaliação com pesquisadores e profissionais de microbiologia.

Para as próximas avaliações, a equipe preparou um protocolo em
[`roteiro-teste-usuarios.md`](roteiro-teste-usuarios.md): dez tarefas com critério de
sucesso, ficha de observação, o questionário SUS (*System Usability Scale*) e o modelo
da tabela de resultados. O apêndice do roteiro traz um exemplo de preenchimento com
dados fictícios.

### 6.4 Defeitos encontrados

Os defeitos D01 a D09 continuam como estão no documento. A automação encontrou mais três:

| Código | Onde apareceu | Defeito | Correção |
|---|---|---|---|
| D10 | Todas as telas, tema claro | O texto de apoio (cor `--roxo-suave`) tinha contraste de 3,99:1 sobre o branco e de 3,8:1 sobre o rosa claro, abaixo do mínimo de 4,5:1 da WCAG AA. O projeto declarava conformidade com a WCAG AA. Encontrado pelo axe-core no CT15 | Opacidade da cor de 0,58 para 0,66, que dá 5,1:1 sobre o branco e 4,8:1 sobre o rosa (`web/style.css`) |
| D11 | As 7 telas de entrada: login, cadastro, esqueci a senha, redefinir senha, confirmar e-mail, acesso pendente e acesso recusado | O logo era um link para a página inicial sem nenhum texto, e o leitor de tela anunciava só "link". Encontrado pelo axe-core no CT15 | Texto alternativo "Bionalya, página inicial" no logo |
| D12 | Treino de modelo | Treinar o ciprofloxacino pela **amostra** (que é a base da hospedagem) dá 59 variáveis e outro modelo vencedor, em vez dos 58 e da Random Forest obtidos pela base completa. Os 728 isolados usáveis são os mesmos nas duas. A causa: 164 desses isolados não têm cluster genético, e cada um vira um grupo nomeado pelo número da linha no arquivo, que muda de um arquivo para o outro. Os grupos mudam de nome, e a divisão treino/teste muda junto. Encontrado ao automatizar o CT21 | **Não corrigido.** Os modelos versionados foram treinados pela base completa e não são afetados. Só um retreino feito na hospedagem chegaria a números diferentes dos do documento. A correção é nomear esses grupos pelo identificador do isolado (coluna `Isolate`), que é o mesmo nos dois arquivos. Como isso muda a divisão e os números já apresentados (585/143, 58 variáveis), a decisão fica com a equipe |

### Métricas e o que elas dizem

| Métrica | Valor | Leitura |
|---|---|---|
| Casos de teste | 24 | Os 16 da versão anterior e mais 8, que cobrem as regras de negócio RN01 a RN08. A RN09 é uma decisão de escopo, não um comportamento do sistema |
| Testes automáticos | 176 | 24 de unidade, 34 de qualidade dos modelos, 77 de integração e 41 de tela |
| Requisitos cobertos | 16 de 16 funcionais, 11 de 12 não funcionais | Fica de fora o RNF08 (manutenibilidade), que é verificado por leitura do código, não por teste |
| Casos aprovados | 24 de 24 | Nenhum caso permanece reprovado na entrega |
| Tempo da bateria inteira | cerca de 1 min e meio | Os dois blocos rodam em paralelo no GitHub Actions |
| Defeitos registrados | 12 (11 corrigidos) | D12 registrado, com a correção proposta, aguardando decisão |
| Avaliação com usuários | 3 participantes, SUS médio de 77,5 | Acima da referência de 68. Os três entenderam que o resultado não substitui o antibiograma; os três pediram explicação dos termos técnicos (U01 a U03) |

---

## O que fica desatualizado em outras seções do documento

Isto não é da Seção 6, mas muda por causa dela, ou já estava diferente do sistema:

1. **Seção 8.3 (Trabalhos Futuros)** e os parágrafos que remetem a ela, nas páginas da
   Seção 5 e no começo da Seção 6: a automação dos testes e a integração contínua deixam
   de ser trabalho futuro. Sugestão: trocar por "cobertura de código" e "teste de carga".
2. **Seção 6, "O que não foi feito"**: dizia que não havia testes automatizados nem
   integração contínua. O texto acima já substitui.
3. **RNF10 e RNF11** ainda falam em senha com PBKDF2-SHA256, token de 12 horas e "não
   registra o histórico de previsões". O sistema hoje usa o Supabase Auth (bcrypt), token
   de 1 hora renovado sozinho e histórico de 90 dias. O texto novo está em
   [`requisitos-lgpd.md`](requisitos-lgpd.md).
4. **DA06** fala em "token opaco gravado em tabela de sessões, em vez de JWT". Com o
   Supabase Auth, o token é JWT, e a desativação corta o acesso porque a API confere o
   cadastro a cada pedido.
5. **CT11 e CT12 na Seção 6.3** descreviam a aprovação da base pelo administrador. Essa
   etapa não existe mais: a base vale na hora e a equipe é avisada.
