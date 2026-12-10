# Farmar Baby — Telas novas (branch `telas-novas`)

## O que entrou nesta branch

10 telas novas, sem refazer Login, Cadastro, Dashboard Gestante
(Início/Caderneta/Monitoramento) nem Dashboard Profissional
(Pacientes/Alertas/Agenda):

| # | Tela | Chave (`abrir_telas_novas`) | Fonte no banco |
|---|---|---|---|
| 1 | Diário Gestacional | `diario` | diario_gestacional (migration diario_e_engajamento.py) + sintomas + registro_sintomas |
| 2 | Tarefas e Checklist | `tarefas` | tarefas_gestante |
| 3 | Orientações Personalizadas | `orientacoes` | orientacoes_profissionais + v_orientacoes_personalizadas_demo |
| 4 | Exames Laboratoriais | `exames` | exames_laboratoriais |
| 5 | Acompanhamento Fetal | `fetal` | acompanhamentos_fetais |
| 6 | Medições Pré-natais | `medicoes` | medicoes_prenatais |
| 7 | Pós-parto e Bebês | `posparto` | pacientes_pos_parto_demo, bebes_demo, alertas_neonatais_demo |
| 8 | Conteúdos Educativos e Recursos | `conteudos` | conteudos_educativos (+demo), recursos_organizacoes_demo |
| 9 | Indicadores e Análises | `indicadores` | gestantes, consultas, alertas + v_indicadores_prenatal_demo, v_indicadores_neonatais_demo |
| 10 | Locais e Profissionais | `locais` | locais_atendimento, profissionais |

## Arquivos

- `telas_novas.py` — módulo novo: uma classe por tela nova
  (`TelaDiarioGestacional`, `TelaTarefasChecklist`,
  `TelaOrientacoesPersonalizadas`, `TelaExamesLaboratoriais`,
  `TelaAcompanhamentoFetal`, `TelaMedicoesPrenatais`,
  `TelaPosPartoBebes`, `TelaConteudosRecursos`,
  `TelaIndicadoresAnalises`, `TelaLocaisProfissionais`) mais o
  container `TelaNovas`, no padrão `Sidebar` + `GradientFrame` dos
  dashboards existentes. Cada tela mostra "Fonte no banco" e o aviso
  de dados fictícios de demonstração (não é orientação médica).
- `graficos_farmar_baby.py` — gráficos pandas + matplotlib
  (`python graficos_farmar_baby.py` gera os PNGs em `graficos/`).
  Os gráficos dentro do app usam `FigureCanvasTkAgg` com fallback
  para texto/tabela; este arquivo usa o backend Agg e por isso não é
  importado por `telas_novas.py`.
- `main.py` — mudança mínima: guarda `usuario_atual`/`perfil_atual`,
  adiciona `abrir_telas_novas(tela, usuario)` e
  `voltar_para_dashboard()`. Nenhuma tela existente foi removida ou
  reordenada.
- `dashboard.py` — só o item de menu "Telas novas" no final da
  Sidebar da gestante (abre o Diário Gestacional).
- `dashboard_profissional.py` — só o item de menu "Telas novas" no
  final da Sidebar do profissional (abre os Indicadores).

## Como ver no PC

```bash
git fetch origin
git checkout telas-novas
git pull origin telas-novas
pip install -r requirements.txt
python main.py
```

Depois de entrar, clique em **Telas novas** no menu lateral
(último item). Dentro da janela de telas novas, o menu lateral
lista as 10 telas; o botão **Sair** volta para o dashboard de origem.

## Popular o banco demo (telas vazias? rode isto)

Se as telas aparecem vazias — por exemplo, "Minha Evolução" com
"Sem registros de sono" e "Sem sintomas registrados" — é porque o
banco não tem registros para o usuário logado. O script
`popular_banco_demo.py` cria dados fictícios de demonstração
(idempotente: pode rodar 2x sem duplicar):

```bash
python popular_banco_demo.py --dry-run   # só mostra o que faria
python popular_banco_demo.py             # popula de verdade
python popular_banco_demo.py --limpar --sim   # apaga SÓ o que o seed criou
```

Ele usa a conexão do projeto (`.env` na raiz) e não contém nenhuma
credencial. Login demo criado por ele (só demonstração, senha
`demo123`):

- Gestante: `demo@farmarbaby.local` (Ana Paula Silva, 24 semanas)
- Profissional: `mariana.costa@farmarbaby.local` (Dra. Mariana Costa)

O que ele popula: 14 registros de diário por gestante (sono, humor,
sintomas), sinais vitais (FC, pressão, SpO2, temperatura), 12
medições pré-natais, 7 acompanhamentos fetais, 6 exames, tarefas,
orientações, consultas, gestantes, alertas, conteúdos, locais,
profissionais, pós-parto e bebês — 430 registros na primeira
execução contra um banco vazio. Depois, entre com a gestante demo e
veja Minha Evolução, Diário, Checklist, Monitoramento e o painel do
profissional com gráficos.

Importante: os usuários demo são criados com origem `legado` (e não
`demo`) de propósito — o login e as consultas do app só aceitam
origem `legado`/`real` e filtram usuários `demo`, então um usuário
`demo` nem entraria no app e as telas continuariam vazias. O
rastreio do que é demonstração é feito por um lote em `demo_lotes`
(`generator_version='popular_banco_demo_v1'`) e pelo manifesto
`demo_lote_registros`, que o `--limpar` usa para apagar só o seed.

E atenção: as telas novas de `telas_novas.py` mostram dados demo
fixos no código e ainda não leem o banco. Popular o banco enche as
telas JÁ EXISTENTES; as novas continuam com os dados fixos até a
ligação com o MySQL ser implementada.

## Divergências conhecidas (não inventar por cima)

1. `medicoes_prenatais` **não** tem frequência cardíaca, saturação
   de oxigênio nem temperatura. A tela de Medições Pré-natais mostra
   isso explicitamente e marca os valores desses sinais como só
   demonstração. Para guardá-los, seria preciso adicionar colunas à
   tabela.
2. O `diario_gestacional` do `farmar_baby_demo.sql` tem colunas
   diferentes das da migration `diario_e_engajamento.py`. Vale a
   versão da migration, que é a do app.
3. O `farmar_baby_mysql.sql` é um arquivo local e não está no GitHub;
   a fonte foi o `farmar_baby_demo.sql` + as migrations.
4. Os dados exibidos são fictícios, de demonstração. A ligação com
   os dados reais do MySQL (via `repositorio_clinico.py` /
   `repositorio_engajamento.py`) ainda não foi feita: as telas novas
   mostram os dados demo até essa ligação ser implementada.

## Testes feitos

- `python -m py_compile` em todos os arquivos `.py` novos/alterados.
- Smoke test de importação e abertura das 10 telas com display
  virtual (Xvfb), sem MySQL real.
- O app completo com MySQL real **não** foi testado aqui.
