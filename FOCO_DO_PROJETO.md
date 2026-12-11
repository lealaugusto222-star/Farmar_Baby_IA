# Foco do projeto — Farmar Baby

> **Duas branches (11/12):** `telas-foco` é a **versão enxuta para a
> apresentação** — o menu mostra SÓ as telas principais listadas
> abaixo. `telas-novas` é a **versão completa**, com todas as telas
> (originais + novas). Nada foi apagado: as telas fora do menu da
> `telas-foco` continuam no código e na `telas-novas`, para trazer de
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
   topo: 4 de 14 registros, nas semanas 17 a 24**.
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

## Sugestão para a apresentação (3 pontos)

1. **O básico em 1 frase**: cadastro de gestante e profissional,
   acompanhamento pré-natal.
2. **O diferencial (o centro)**: diário → análise dos sintomas por
   período → recomendação para gestante e profissional. Mostrar a
   tela Orientações Personalizadas com o cartão de recomendação e o
   Painel Coletivo / Indicadores do profissional.
3. **O que dá para entregar**: as telas FOCO da tabela acima. O resto
   é apoio ou fica para depois.
