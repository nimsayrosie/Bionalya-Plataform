# Roteiro do teste com usuários

Teste de usabilidade da Bionalya com pessoas de fora da equipe. Complementa a
Seção 6.3 do documento: os testes automáticos conferem se o sistema **funciona**;
este roteiro confere se uma pessoa de verdade **consegue usar** e **entende o que vê**.

Cada sessão dura de 25 a 35 minutos, com um participante por vez.

---

## 1. Objetivo

Responder a quatro perguntas:

1. Uma pessoa da área consegue fazer uma análise sozinha, do login ao resultado?
2. Ela entende o resultado: a classe, a probabilidade e o que pesou na decisão?
3. Ela percebe os avisos: o de protótipo sem validação clínica e o de modelo com base pequena?
4. Ela acha a plataforma fácil de usar (nota SUS)?

## 2. Participantes

- **Quem:** estudantes ou profissionais de biologia, biomedicina, farmácia ou
  microbiologia. Pelo menos um com experiência em antibiograma, se possível.
- **Quantos:** de 3 a 5. Com 5 pessoas já aparece a maior parte dos problemas
  de uso.
- **Quem não pode participar:** quem é da equipe ou ajudou a construir a plataforma.

## 3. Papéis na sessão

- **Moderador:** lê as tarefas, responde dúvidas só com "o que você faria?" e
  não ajuda a achar botão.
- **Observador:** anota na ficha (Seção 8) o tempo, os erros, as hesitações e
  as falas da pessoa.

## 4. Preparação (antes de cada sessão)

- [ ] Plataforma no ar e abrindo pelo navegador.
- [ ] Uma conta de **pesquisador** já liberada para o participante, ou a equipe
      pronta para liberar o cadastro na hora (tarefa T1).
- [ ] Um arquivo `isolado-exemplo.txt` na área de trabalho, com esta linha:
      `gyrA_S91F, parC_S87R, mtrR`
- [ ] Histórico da conta de teste vazio.
- [ ] Navegador em janela anônima, sem senha salva.
- [ ] Cronômetro e a ficha de registro impressa ou aberta.
- [ ] Termo de consentimento assinado (Seção 5).

## 5. Termo de consentimento (ler antes de começar)

> Você está participando de um teste da plataforma Bionalya, um projeto acadêmico do
> Centro Universitário Dom Helder. **Quem está sendo testado é a plataforma, não você.**
> Se algo der errado, a falha é nossa.
>
> Vamos anotar o que você faz e o que você diz, sem gravar seu rosto nem sua voz. Seu
> nome não aparece no trabalho: você será identificado como P1, P2, P3... Você pode
> parar a qualquer momento, sem precisar explicar o motivo.
>
> Concorda em participar? ( ) Sim ( ) Não
>
> Nome: ______________________ Assinatura: ______________________ Data: ___/___/____

## 6. Fala de abertura (o moderador lê)

> "A Bionalya prevê se uma bactéria tende a ser resistente a um antibiótico a partir
> dos genes encontrados no sequenciamento. Vou te pedir algumas tarefas. Tente fazer
> sozinho, como faria em casa. Enquanto faz, fale em voz alta o que está pensando, o que
> procura, o que te confunde. Não existe resposta errada."

## 7. Tarefas

O moderador lê **só o enunciado**. O critério de sucesso e o que observar ficam
com o observador.

### T1 — Pedir acesso *(opcional, se a conta não foi criada antes)*

**Enunciado:** "Você quer usar a plataforma pela primeira vez. Peça o seu acesso."

- **Sucesso:** preenche o cadastro, aceita os dois termos e envia.
- **Observar:** lê os termos ou só marca? Entende que o acesso é liberado pela
  equipe e não na hora?

### T2 — Entrar

**Enunciado:** "Entre na plataforma com a conta que te passamos."

- **Sucesso:** chega ao Painel.
- **Observar:** tempo até entrar; se procura o botão de entrar na página inicial.

### T3 — Primeira análise

**Enunciado:** "Um isolado de *Neisseria gonorrhoeae* tem as mutações **gyrA_S91F** e
**parC_S87R**. Descubra se ele tende a ser resistente ao **ciprofloxacino**."

- **Sucesso:** escolhe ciprofloxacino, marca os dois genes, clica em "Analisar
  isolado" e chega ao resultado.
- **Observar:** encontra os genes na lista ou usa o campo "Filtrar genes"? Entende
  o que é a escolha de "Modelo"?

### T4 — Entender o resultado

Na tela do resultado da T3, o moderador pergunta:

- "O isolado é resistente ou sensível?"
- "Qual a chance de ele ser resistente?"
- "Qual gene mais pesou nessa decisão?"
- "Você usaria esse resultado para escolher o tratamento de um paciente? Por quê?"

- **Sucesso:** responde as três primeiras certo, e diz que não, ou que só com
  antibiograma, na última.
- **Observar:** se vê o aviso de protótipo sem que ninguém aponte para ele.

### T5 — Análise a partir de um arquivo

**Enunciado:** "Agora você recebeu o resultado do sequenciamento num arquivo, o
`isolado-exemplo.txt`, que está na área de trabalho. Analise esse isolado para o
ciprofloxacino sem marcar os genes à mão."

- **Sucesso:** usa "Ou envie o arquivo do isolado", os genes aparecem marcados
  sozinhos e a análise sai.
- **Observar:** acha a opção de arquivo? Percebe que os genes foram marcados?

### T6 — Antibiótico com pouca confiança

**Enunciado:** "Faça a mesma análise, agora para a **ceftriaxona**. Você confiaria
nesse resultado tanto quanto no do ciprofloxacino?"

- **Sucesso:** percebe o aviso "Este modelo tem base pequena" e diz que confia menos.
- **Observar:** este é o ponto mais importante do teste. Se a pessoa não vê o
  aviso, ele precisa ficar mais visível.

### T7 — Comparar os modelos

**Enunciado:** "Para o ciprofloxacino, a plataforma tem quatro modelos. Qual deles
acerta mais? Quantos isolados resistentes ele deixou passar como sensíveis?"

- **Sucesso:** vai até "Modelos", identifica o modelo "Em uso" ou o de maior AUC e
  lê a coluna "Falsos negativos".
- **Observar:** entende AUC, sensibilidade e falso negativo? Pergunta o que são?

### T8 — Explorar a base

**Enunciado:** "Quantos isolados da base são resistentes à tetraciclina?"

- **Sucesso:** vai até "Bases de dados" > "Explorar isolados", filtra por
  tetraciclina e "Só resistentes" e lê a contagem.
- **Observar:** acha a tela? Usa os filtros sem ajuda?

### T9 — Histórico e privacidade

**Enunciado:** "Você quer rever a primeira análise que fez hoje. Depois, apague todo o
seu histórico."

- **Sucesso:** acha "Minha conta", reabre a análise e apaga o histórico.
- **Observar:** sabe que o histórico existe? Entende que some sozinho em 90 dias?

### T10 — Modo escuro *(rápida)*

**Enunciado:** "Deixe a plataforma no modo escuro."

- **Sucesso:** acha o botão "Modo escuro" no menu.

## 8. Ficha de registro (uma por participante)

**Participante:** P__  **Data:** ___/___/____  **Formação:** _______________
**Já usou ferramenta parecida?** ( ) Sim ( ) Não  **Mexe com antibiograma?** ( ) Sim ( ) Não

| Tarefa | Concluiu? (S / Com ajuda / N) | Tempo | Erros e hesitações | Falas marcantes |
|---|---|---|---|---|
| T1 | | | | |
| T2 | | | | |
| T3 | | | | |
| T4 | | | | |
| T5 | | | | |
| T6 | | | | |
| T7 | | | | |
| T8 | | | | |
| T9 | | | | |
| T10 | | | | |

**Viu o aviso de protótipo sozinho?** ( ) Sim ( ) Não
**Viu o aviso de base pequena na T6?** ( ) Sim ( ) Não

## 9. Questionário final (SUS)

O SUS (*System Usability Scale*) é um questionário padrão de 10 frases sobre
facilidade de uso. Usar ele permite comparar a nota com a de outros sistemas.

A pessoa marca de **1** (discordo totalmente) a **5** (concordo totalmente):

| # | Frase | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| 1 | Eu usaria esta plataforma com frequência | | | | | |
| 2 | Achei a plataforma mais complicada do que precisava ser | | | | | |
| 3 | Achei a plataforma fácil de usar | | | | | |
| 4 | Eu precisaria de ajuda de alguém técnico para usar a plataforma | | | | | |
| 5 | As funções da plataforma estão bem integradas | | | | | |
| 6 | A plataforma tem muita coisa inconsistente | | | | | |
| 7 | A maioria das pessoas aprenderia a usar a plataforma rápido | | | | | |
| 8 | Achei a plataforma confusa de usar | | | | | |
| 9 | Me senti confiante usando a plataforma | | | | | |
| 10 | Precisei aprender muita coisa antes de conseguir usar | | | | | |

**Como calcular a nota (0 a 100):**

1. Nas frases ímpares (1, 3, 5, 7, 9): nota marcada **menos 1**.
2. Nas frases pares (2, 4, 6, 8, 10): **5 menos** a nota marcada.
3. Some os 10 valores e multiplique por **2,5**.

**Como ler:** acima de 68 é a média do mercado; acima de 80 é bom; abaixo de 50
indica problema sério de uso.

**Perguntas abertas:**

1. O que foi mais fácil de fazer?
2. O que te deixou mais confuso?
3. Tem alguma palavra ou número na tela que você não entendeu?
4. O que você mudaria primeiro?

## 10. Como apresentar os resultados (Seção 6.3)

Preencher **só com o que aconteceu nas sessões**.

**Participantes:** __ pessoas (__ estudantes, __ profissionais), de __/__ a __/__/2026.

| Tarefa | Concluíram sozinhos | Com ajuda | Não concluíram | Tempo médio |
|---|---|---|---|---|
| T3 — Primeira análise | | | | |
| T4 — Entender o resultado | | | | |
| T6 — Aviso de base pequena | | | | |
| ... | | | | |

**Nota SUS:** média ___ (menor ___, maior ___).

**Problemas encontrados**, do mais grave para o menos grave:

| Código | Tarefa | O que aconteceu | Quantos tiveram | Correção |
|---|---|---|---|---|
| U01 | | | | |
| U02 | | | | |

**O que mudou na plataforma por causa do teste:** _____

---

## Apêndice — Exemplo ilustrativo de preenchimento

> **Dados fictícios.** Este apêndice mostra como as fichas, o questionário e a
> tabela de resultados ficam preenchidos. Os participantes, tempos, notas e falas
> abaixo **não são resultados de um teste real**: servem só de modelo para quem
> for aplicar o roteiro.

### A.1 Fichas de registro (exemplo)

**Participante:** P1  **Formação:** estudante de biomedicina (7º período)
**Já usou ferramenta parecida?** Não  **Mexe com antibiograma?** Sim, em estágio

| Tarefa | Concluiu? | Tempo | Erros e hesitações | Falas marcantes |
|---|---|---|---|---|
| T1 | S | 3min10 | Leu o termo de consentimento inteiro | "Gostei de dizer onde ficam os dados" |
| T2 | S | 0min35 | — | — |
| T3 | S | 1min50 | Rolou a lista de genes antes de achar o filtro | "Ah, dá pra buscar" |
| T4 | S | 1min20 | — | "Não usaria sem antibiograma, tá escrito ali" |
| T5 | S | 1min05 | — | "Marcou sozinho, que bom" |
| T6 | S | 0min50 | — | "Base pequena, então confio menos" |
| T7 | Com ajuda | 2min40 | Perguntou o que é AUC | "Falso negativo eu entendo, AUC não" |
| T8 | S | 1min30 | Procurou primeiro no Painel | — |
| T9 | S | 1min15 | — | — |
| T10 | S | 0min10 | — | — |

**Viu o aviso de protótipo sozinho?** Sim  **Viu o aviso de base pequena na T6?** Sim

---

**Participante:** P2  **Formação:** estudante de farmácia (5º período)
**Já usou ferramenta parecida?** Não  **Mexe com antibiograma?** Não

| Tarefa | Concluiu? | Tempo | Erros e hesitações | Falas marcantes |
|---|---|---|---|---|
| T1 | — | — | Conta criada antes da sessão | — |
| T2 | S | 0min40 | — | — |
| T3 | S | 2min30 | Ficou em dúvida sobre qual modelo escolher | "Precisa mexer no modelo?" |
| T4 | S | 1min45 | Demorou a achar "O que pesou nessa decisão" | — |
| T5 | S | 1min20 | Procurou o botão de enviar arquivo no fim da página | — |
| T6 | S | 1min10 | Só viu o aviso de base pequena depois de rolar a tela | "Esse aviso podia vir antes" |
| T7 | Com ajuda | 3min05 | Perguntou o que é AUC e sensibilidade | — |
| T8 | S | 2min00 | — | — |
| T9 | S | 1min30 | Não sabia que existia histórico | "Achei que não guardava nada" |
| T10 | S | 0min15 | — | — |

**Viu o aviso de protótipo sozinho?** Sim  **Viu o aviso de base pequena na T6?** Sim, depois de rolar

---

**Participante:** P3  **Formação:** técnica de laboratório de microbiologia
**Já usou ferramenta parecida?** Sim  **Mexe com antibiograma?** Sim

| Tarefa | Concluiu? | Tempo | Erros e hesitações | Falas marcantes |
|---|---|---|---|---|
| T1 | — | — | Conta criada antes da sessão | — |
| T2 | S | 0min30 | — | — |
| T3 | S | 1min15 | — | — |
| T4 | S | 0min55 | — | "Bate com o que a gente vê: gyrA pesa muito" |
| T5 | S | 0min45 | — | — |
| T6 | S | 0min40 | — | "Ceftriaxona com pouco resistente, faz sentido" |
| T7 | S | 1min30 | — | — |
| T8 | S | 1min10 | — | — |
| T9 | S | 1min00 | — | — |
| T10 | S | 0min10 | — | — |

**Viu o aviso de protótipo sozinho?** Sim  **Viu o aviso de base pequena na T6?** Sim

### A.2 Questionário SUS (exemplo)

| Frase | P1 | P2 | P3 |
|---|---|---|---|
| 1. Usaria com frequência | 4 | 3 | 4 |
| 2. Mais complicada do que precisava | 2 | 2 | 1 |
| 3. Fácil de usar | 5 | 4 | 5 |
| 4. Precisaria de ajuda técnica | 1 | 2 | 1 |
| 5. Funções bem integradas | 4 | 4 | 5 |
| 6. Muita coisa inconsistente | 2 | 1 | 2 |
| 7. Pessoas aprenderiam rápido | 4 | 4 | 5 |
| 8. Confusa de usar | 1 | 2 | 1 |
| 9. Me senti confiante | 4 | 4 | 4 |
| 10. Precisei aprender muita coisa | 2 | 2 | 1 |

**Cálculo do P1, passo a passo:**

- Ímpares (nota − 1): 3 + 4 + 3 + 3 + 3 = **16**
- Pares (5 − nota): 3 + 4 + 3 + 4 + 3 = **17**
- (16 + 17) × 2,5 = **82,5**

| Participante | Nota SUS | Leitura |
|---|---|---|
| P1 | 82,5 | Bom |
| P2 | 75,0 | Acima da média |
| P3 | 92,5 | Excelente |
| **Média** | **83,3** | **Bom** |

**Perguntas abertas (exemplo):**

- *Mais fácil:* marcar os genes pelo arquivo (P1, P2); a tela do resultado (P3).
- *Mais confuso:* AUC e sensibilidade na tela Modelos (P1, P2); a escolha do modelo na Nova análise (P2).
- *Palavra não entendida:* "AUC" (P1, P2); "limiar" (P2).
- *Mudaria primeiro:* explicar os termos na própria tela (P1, P2); subir o aviso de base pequena (P2).

### A.3 Resultados consolidados (exemplo)

**Participantes:** 3 pessoas (2 estudantes, 1 profissional de laboratório).

| Tarefa | Concluíram sozinhos | Com ajuda | Não concluíram | Tempo médio |
|---|---|---|---|---|
| T2 — Entrar | 3 | 0 | 0 | 0min35 |
| T3 — Primeira análise | 3 | 0 | 0 | 1min52 |
| T4 — Entender o resultado | 3 | 0 | 0 | 1min20 |
| T5 — Análise por arquivo | 3 | 0 | 0 | 1min03 |
| T6 — Aviso de base pequena | 3 | 0 | 0 | 0min53 |
| T7 — Comparar modelos | 1 | 2 | 0 | 2min25 |
| T8 — Explorar a base | 3 | 0 | 0 | 1min33 |
| T9 — Histórico | 3 | 0 | 0 | 1min15 |
| T10 — Modo escuro | 3 | 0 | 0 | 0min12 |

**Nota SUS:** média 83,3 (menor 75,0, maior 92,5).

**Os quatro objetivos (Seção 1):**

1. *Análise sozinha:* sim, os 3 fizeram a análise do login ao resultado sem ajuda.
2. *Entende o resultado:* sim, os 3 acertaram classe, probabilidade e gene de maior peso, e os 3 disseram que não usariam o resultado sem antibiograma.
3. *Percebe os avisos:* o de protótipo, os 3; o de base pequena, os 3, mas um só depois de rolar a tela.
4. *Facilidade de uso:* SUS 83,3, acima da média de mercado (68).

**Problemas encontrados (exemplo):**

| Código | Tarefa | O que aconteceu | Quantos tiveram | Correção proposta |
|---|---|---|---|---|
| U01 | T7 | Não sabiam o que é AUC e sensibilidade | 2 de 3 | Explicação curta ao passar o mouse ou tocar no termo |
| U02 | T6 | Aviso de base pequena fica abaixo da dobra da tela | 1 de 3 | Mostrar o aviso no topo do resultado, junto da classe |
| U03 | T3 | Dúvida se precisa escolher o modelo | 1 de 3 | Deixar claro que o modelo recomendado já vem marcado |
| U04 | T9 | Não sabia que o histórico existe | 1 de 3 | Avisar no resultado que a análise foi guardada em "Minha conta" |

**O que mudaria na plataforma por causa do teste (exemplo):** U01 e U02, por serem
os que afetam a leitura do resultado.
