# Foco do projeto — Farmar Baby

> **Duas branches (11/12):** `versao-foco` é a **versão enxuta para a
> apresentação** — o menu mostra SÓ as telas principais listadas
> abaixo. `telas-novas` é a **versão completa**, com todas as telas
> (originais + novas). Nada foi apagado: as telas fora do menu da
> `versao-foco` continuam no código e na `telas-novas`, para trazer de
> volta depois no curso, se o professor quiser mexer nelas.
>
> Menu enxuto — **gestante:** Início, Diário Gestacional, Minha
> Evolução, Orientações Personalizadas, Acompanhamento Fetal,
> Medições Pré-natais. **Profissional:** Painel Coletivo, Pacientes,
> Alertas, Indicadores e Análises, Orientações Personalizadas,
> Acompanhamento Fetal, Medições Pré-natais.
>
> Orientação do professor (10/12): a apresentação e o sistema devem
> focar nos pontos principais e no diferencial, sem encher o projeto
> de informação que ninguém usa. Focar no que é realmente importante
> para a gestante e para o profissional, e nas funcionalidades que dá
> para entregar.

## O diferencial (em 1 parágrafo)

O Farmar Baby não é só um cadastro de gestantes: ele **analisa os
dados do banco e devolve uma recomendação**. A gestante registra o
diário (sintomas por semana); o sistema agrega esses registros,
encontra o padrão do período — por exemplo, que em certo mês a
gestante costuma ter mais náuseas — e recomenda conversar com o
profissional de saúde sobre isso. O profissional vê o mesmo padrão
agregado das suas pacientes (trimestre, sintomas mais frequentes) e
age sobre ele. É isso que o projeto faz de diferente de outras
plataformas: **dados do diário → análise → recomendação**.

## Classificação das telas

**FOCO** = central para o diferencial (dados → recomendação/ação).
**APOIO** = útil, mantém, mas fora do centro da apresentação.
**PODAR / DEPOIS** = código fica, fora da entrega e da apresentação
atuais (não foi apagado nada).

### Dashboard da gestante (telas originais)

| Tela | Classificação | Motivo |
|---|---|---|
| Início | APOIO | Resumo e porta de entrada; não analisa nada |
| Caderneta Digital | APOIO | Registro e consulta de dados da gestação |
| Assistente IA | PODAR / DEPOIS | Responde perguntas genéricas sem usar os dados do banco; não é o diferencial e exige curadoria das respostas |
| Monitoramento | APOIO | Sinais vitais do momento (FC, pressão, SpO₂, temperatura) |
| Diário Gestacional | FOCO | Matéria-prima da análise: sintomas por semana |
| Minha Evolução | FOCO | Gráficos de sono e sintomas ao longo do tempo; é aqui que o padrão aparece |
| Checklist e Orientações | APOIO | Tarefas e orientações gerais, sem análise |
| Conteúdos Educativos | APOIO | Educação por trimestre; apoia, não analisa |

### Dashboard do profissional (telas originais)

| Tela | Classificação | Motivo |
|---|---|---|
| Painel Coletivo | FOCO | Total, gestantes por trimestre e ranking de sintomas das vinculadas |
| Pacientes | APOIO | Lista e acesso às pacientes |
| Alertas | FOCO | Ação sobre o padrão: o que precisa de atenção agora |
| Agenda do Dia | APOIO | Rotina de consultas do dia |

### Telas novas (branch telas-novas)

| Tela | Perfil | Classificação | Motivo |
|---|---|---|---|
| Diário Detalhado | Gestante | APOIO | Duplica o Diário Gestacional original, que já lê o banco; a versão nova ainda é demo |
| Tarefas e Checklist | Gestante | APOIO | Checklist da gestante, sem análise |
| Orientações Personalizadas | Ambos | FOCO | **Onde a recomendação é entregue** (ver abaixo) |
| Exames Laboratoriais | Ambos | APOIO | Resultados de exames; apoia a decisão clínica |
| Acompanhamento Fetal | Ambos | FOCO | Evolução do bebê por semana (BPM, peso, percentil) |
| Medições Pré-natais | Ambos | FOCO | Tendência de pressão e peso ao longo da gestação |
| Pós-parto e Bebês | Profissional | PODAR / DEPOIS | Outra fase (pós-parto): amplia o escopo; fica no app, fora da apresentação |
| Conteúdos e Recursos | Gestante | APOIO | Conteúdos por trimestre e organizações de apoio |
| Indicadores e Análises | Profissional | FOCO | Visão agregada: gestantes por trimestre/risco, consultas e alertas |
| Locais e Profissionais | Profissional | APOIO | Lista estática de locais e profissionais |

## O que foi podado / deferido (e por quê)

- **Assistente IA**: fora do diferencial — não usa os dados do banco.
  Fica no app, fora da apresentação.
- **Pós-parto e Bebês**: é outro produto dentro do produto (a fase
  pós-parto). Fica no app, fora da apresentação.
- **Diário Detalhado (tela nova)**: não é o foco da apresentação —
  o Diário Gestacional original já é a fonte real dos dados. A tela
  nova continua existindo como visão de demonstração.

Nada foi apagado: podar, aqui, significa **tirar do centro da
apresentação e da entrega atual**, não excluir código.

## A funcionalidade do diferencial: recomendação baseada nos dados

Implementada em `recomendacoes.py` e exibida na tela **Orientações
Personalizadas** (gestante e profissional), no cartão
"Recomendações baseadas nos seus dados":

1. **Fonte dos dados**: tenta ler o diário do banco via
   `RepositorioEngajamento.listar_registros_diario` (gestante) ou o
   resumo coletivo via `obter_resumo_gestantes_profissional`
   (profissional). Sem banco, sem registros ou com poucos registros,
   usa dados fixos de demonstração — o mesmo padrão que o seed
   `popular_banco_demo.py` cria (14 registros, semanas 17 a 24) — e
   a tela diz qual é a fonte.
2. **Análise**: conta os sintomas por semana gestacional e escolhe o
   mais frequente do período (desempate: menor primeira semana, depois
   a ordem do catálogo). Com os dados do seed, **Náuseas fica no
   topo: 9 de 14 registros (64%), nas semanas 17 a 24** — a
   distribuição do seed é desigual de propósito (ver "Distribuição
   dos sintomas no seed" abaixo), para o gráfico mostrar um ranking
   e não um empate.
3. **Recomendação**: mostra o sintoma, em quantos registros ele
   apareceu e em que semanas, com uma orientação **genérica** — por
   exemplo, "converse com seu profissional de saúde sobre a
   frequência e a intensidade". **Nunca prescreve medicação nem dá
   diagnóstico.** Com menos de 3 registros, a tela mostra "Sem
   registros suficientes para recomendar" em vez de inventar.
4. **O que é demo e o que é banco**: as telas novas ainda mostram
   dados fixos de demonstração (avisado em cada tela). A recomendação
   é a primeira parte das telas novas que **lê o banco de verdade**
   quando ele está disponível — e diz na tela quando está usando
   demonstração.

**Linguagem do cartão por perfil**: a tela da **gestante** continua
com "Recomendações baseadas nos seus dados" e termina com "Converse
com seu profissional de saúde." A tela do **profissional** fala com
o profissional: o cartão é "Recomendações baseadas nos dados das
suas pacientes", a explicação traz os números da base ("Em 64 de 88
gestantes vinculadas apareceu náuseas...") e a frase final é
"Avalie orientar as gestantes com esse sintoma nas próximas
consultas." — e a tela traz o selo "Visão do profissional — dados
das suas pacientes vinculadas", para ninguém confundir com a tela
da gestante na apresentação. Nos dois perfis continua o aviso de
que é sugestão geral, não diagnóstico nem prescrição de remédio.

## Distribuição dos sintomas no seed (11/12)

Antes, cada sintoma aparecia 4 vezes nos 14 registros do diário — um
empate que enfraquecia o gráfico e a recomendação. Agora a
distribuição é desigual, para o ranking aparecer (Náuseas 9, Dor nas
costas 6, Cansaço 5, Inchaço 4, Ansiedade 2, Insônia 1, Azia 1 — 28
menções em 14 registros). É só a distribuição das ocorrências:
nenhum valor clínico foi inventado. O mesmo padrão está nos dados
fixos de demonstração de `recomendacoes.py`.

**Atenção — o banco atual do usuário ainda tem a distribuição
antiga**: quem já rodou o seed precisa limpar e rodar de novo para
ver o ranking novo no banco:

python popular_banco_demo.py --limpar --sim
python popular_banco_demo.py --limpar --force
python popular_banco_demo.py

O `--limpar --sim` é só simulação (mostra o que seria apagado, sem
apagar nada); o `--limpar --force` apaga de verdade sem perguntar
(sem `--force`, ele pergunta SIM). O `--limpar` apaga só o que o
seed criou (manifesto do lote demo e registros filhos que apontam
para os pais demo), nada real é apagado. Sem rodar de novo, o app continua mostrando
os dados antigos (empate) nas telas que leem o banco — Minha
Evolução, Orientações e Diário — e os dados de demonstração nas
telas novas.

### Padrão da base: as 88 gestantes (volume do profissional)

As 5 gestantes nomeadas usam os 14 pares acima (todas têm todos os
sintomas). As 83 do volume usavam os 8 primeiros pares — e Náuseas
estava em todos os registros, então **todos os sintomas apareciam em
100% das 88 gestantes** e o gráfico "Sintomas no período" do
profissional não diferenciava nada (Náuseas 2127 • 100%, Dor nas
costas 837 • 100%...). Agora cada gestante do volume tem só alguns
sintomas (ver `_pares_diario_volume` no seed): Náuseas em ~70%
delas, Dor nas costas ~40%, Cansaço ~30%, Inchaço ~40%, Ansiedade
~25%, Insônia ~15%, Azia ~12%. O padrão da base fica:

| Sintoma | Gestantes com o sintoma | % das 88 | Menções no diário |
|---|---|---|---|
| Náuseas | 64 | 73% | 480 |
| Cansaço | 55 | 62% | 304 |
| Dor nas costas | 50 | 57% | 328 |
| Inchaço | 39 | 44% | 203 |
| Ansiedade | 25 | 28% | 101 |
| Insônia | 14 | 16% | 29 |
| Azia | 12 | 14% | 23 |

Náuseas continua claramente no topo (73%, 480 menções) e varia por
trimestre: 65% no 1º (11 de 17), 71% no 2º (29 de 41) e 80% no 3º
(24 de 30), na data do seed. **É preciso limpar e rodar o seed de
novo (`--limpar --force` + `popular_banco_demo.py`) para ver esses
números** — o banco atual ainda tem o padrão antigo de 100%.

### Alertas e consultas de hoje: as 88 divididas (11/12)

Antes a tela de Pacientes mostrava 88 no total, mas só 1 em alerta
e 0 consultas hoje — a base parecia parada. Agora o seed divide
as 88:
- **Em alerta: 6 pacientes.** A Ana Paula Silva continua com o
  alerta de pressão alta dela; mais 5 gestantes do volume ganham 1
  alerta clínico cada (pressão alta ou exame pendente), com Alta,
  Média e Baixa. Os Indicadores passam a mostrar 7 alertas (Alta 3,
  Média 2, Baixa 2).
- **Consultas hoje: 12.** As 12 primeiras gestantes do volume têm
  uma consulta no dia em que o seed roda (data relativa, nunca
  fixa), para o número valer no dia da apresentação. O total
  continua 264 consultas (3 por gestante).
- As 5 nomeadas não mudam e o padrão de Náuseas (73%) não muda.
  **É preciso limpar e rodar o seed de novo (`--limpar --force` +
  `popular_banco_demo.py`) para ver esses números.**

### Padrão visual único dos gráficos (11/12)

Todos os gráficos do app (telas novas, Início e Minha Evolução) usam
o mesmo padrão, definido em `analise_gestacional.py`
(`criar_figura_padrao`, `padronizar_eixo`, `legenda_padrao`) e
reaproveitado por `telas_novas.py`:

- Paleta rosa do app: `#C65378` / `#D7658A`; segunda série em cinza
  `#8A99A8` (ex.: diastólica) — nunca azul fora da identidade. O azul
  `#6b8eb0` da linha diastólica do Início foi trocado por esse cinza.
- Mesma figura `(8, 3.6)` em todas as telas; títulos curtos e limpos;
  legenda sempre no canto superior esquerdo; grade leve; linhas com
  marcador e espessura 2; folga no eixo y para a linha não encostar
  na borda; barras com valor no topo (e % no fim, no gráfico de
  sintomas). A rosca do Painel Coletivo mantém o tamanho (6, 5) por
  ser um gráfico circular, mas usa as mesmas cores rosa/cinza.
- O script `graficos_farmar_baby.py` (PNGs de demonstração) não foi
  alterado: ele gera arquivos avulsos e não é o que aparece no app.

### Modal "Registrar sinais vitais" (11/12)

O modal que abre em "+ Registrar medição" no Início pré-preenchia
valores fixos (78 BPM, 120/80, 98%, 36,6 °C), diferentes dos últimos
valores mostrados nos cards do Início. Agora ele pré-preenche com os
últimos valores registrados da gestante (os mesmos do Início) quando
há registro; só usa os valores fixos quando não há nenhum registro.
O comportamento de salvar (MySQL, origem entrada manual) não mudou.

## Sugestão para a apresentação (3 pontos)

1. **O básico em 1 frase**: cadastro de gestante e profissional,
   acompanhamento pré-natal.
2. **O diferencial (o centro)**: diário → análise dos sintomas por
   período → recomendação para gestante e profissional. Mostrar a
   tela Orientações Personalizadas com o cartão de recomendação e o
   Painel Coletivo / Indicadores do profissional.
3. **O que dá para entregar**: as telas FOCO da tabela acima. O resto
   é apoio ou fica para depois.

### Ordem sugerida para mostrar as telas (olho do público, 11/12)

1. **Login** (10 s) — entrar como convidado na aba Gestante. Mostra
   que há dois perfis sem gastar tempo.
2. **Início da gestante** (30 s) — só os 4 cartões de sinais vitais
   + "Próxima consulta". Não clicar em "Quer conversar com a
   assistente?" (fora do foco).
3. **Diário Gestacional** (30 s) — "é aqui que tudo começa: a
   gestante registra como está se sentindo". Avisar em voz alta que
   a Ana já tem 14 registros (a tela mostra só o formulário).
4. **Minha Evolução** (1 min) — o padrão aparece: sono por semana +
   "Sintomas mais registrados" (Náuseas 9 • 64%).
5. **Orientações Personalizadas (gestante)** (1 min) — **o centro**:
   o cartão 64% com a explicação ao lado. Ler a frase em voz alta.
6. **Painel Coletivo** (1 min) — virada para o profissional: 88
   gestantes, rosca por trimestre (17/41/30), ranking de sintomas.
7. **Orientações Personalizadas (profissional)** (1 min) — o
   fechamento do diferencial: 73%, 64 de 88, por trimestre
   (65%/71%/80%).
8. **Indicadores e Análises** (30 s) — o resumo executivo (88, 21 em
   alto risco, 264 consultas, 7 alertas). Fechar aqui.
9. **Se sobrar tempo (ou nem mostrar):** Pacientes + Detalhes (10 s,
   fechar com o botão "Fechar"), Alertas (só citar). **Fetal e
   Medições por último e avisando que são demonstração** — os
   gráficos ainda são valores fixos de exemplo, não leem o banco.
