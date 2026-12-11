# Farmar Baby — Telas novas (branch `telas-novas`)

## O que entrou nesta branch

10 telas novas, sem refazer Login, Cadastro, Dashboard Gestante
(Início/Caderneta/Monitoramento) nem Dashboard Profissional
(Pacientes/Alertas/Agenda):

| # | Tela | Chave (item `nova-<chave>` no menu) | Fonte no banco |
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

## Distribuição por perfil (refatoração de 10/12)

O item único "Telas novas" foi removido dos dois dashboards. Agora
cada perfil tem os seus itens individuais no menu lateral, cada um
abrindo direto a sua tela DENTRO do próprio dashboard — o menu
inteiro (itens originais + itens novos) fica parado no lugar e
nunca há janela separada só com as telas novas (uma chave inválida
para o perfil cai na primeira tela permitida dele, nunca numa tela
do outro perfil).

| Tela | Chave | Gestante | Profissional |
|---|---|---|---|
| Diário Gestacional | `diario` | ✅ Diário Detalhado | — |
| Tarefas e Checklist | `tarefas` | ✅ | — |
| Orientações Personalizadas | `orientacoes` | ✅ | ✅ |
| Exames Laboratoriais | `exames` | ✅ | ✅ |
| Acompanhamento Fetal | `fetal` | ✅ | ✅ |
| Medições Pré-natais | `medicoes` | ✅ | ✅ |
| Conteúdos Educativos e Recursos | `conteudos` | ✅ Conteúdos e Recursos | — |
| Indicadores e Análises | `indicadores` | — | ✅ |
| Locais e Profissionais | `locais` | — | ✅ |
| Pós-parto e Bebês | `posparto` | — | ✅ |

7 telas por perfil (4 compartilhadas: orientações, exames, fetal,
medições). "Pós-parto e Bebês" fica só no profissional: é uma visão
de acompanhamento de várias mães/bebês, não da gestação atual da
usuária logada.

Decisão documentada: as seções já existentes da gestante — "Diário
Gestacional", "Checklist e Orientações" e "Conteúdos Educativos" —
continuam lendo o MySQL e NÃO foram substituídas pelas telas novas
(dados fixos de demonstração). Trocar seria uma regressão: a
gestante veria dados fictícios no lugar dos dados reais dela. Por
isso as telas novas ganharam rótulos distintos no menu ("Diário
Detalhado", "Tarefas e Checklist", "Orientações Personalizadas",
"Conteúdos e Recursos") e as abas originais continuam no lugar.

## Arquivos

- `telas_novas.py` — módulo novo: uma classe por tela nova
  (`TelaDiarioGestacional`, `TelaTarefasChecklist`,
  `TelaOrientacoesPersonalizadas`, `TelaExamesLaboratoriais`,
  `TelaAcompanhamentoFetal`, `TelaMedicoesPrenatais`,
  `TelaPosPartoBebes`, `TelaConteudosRecursos`,
  `TelaIndicadoresAnalises`, `TelaLocaisProfissionais`) mais
  `montar_tela_nova(painel, chave, usuario, perfil)`, que monta a
  tela num `CTkScrollableFrame` dentro do `painel_conteudo` do
  dashboard. Cada tela mostra "Fonte no banco" e o aviso de dados
  fictícios de demonstração (não é orientação médica). A antiga
  classe `TelaNovas` (janela separada com Sidebar só das telas
  novas) foi removida em 10/12 — ver "Integração dentro dos
  dashboards".
- `graficos_farmar_baby.py` — gráficos pandas + matplotlib
  (`python graficos_farmar_baby.py` gera os PNGs em `graficos/`).
  Os gráficos dentro do app usam `FigureCanvasTkAgg` com fallback
  para texto/tabela; este arquivo usa o backend Agg e por isso não é
  importado por `telas_novas.py`.
- `main.py` — mudança mínima: guarda `usuario_atual`/`perfil_atual`
  e instala o handler global da roda do mouse
  (`instalar_rolagem_sob_cursor`). Os métodos `abrir_telas_novas()`
  e `voltar_para_dashboard()` foram removidos em 10/12 junto com a
  `TelaNovas` — as telas novas agora abrem dentro dos dashboards.
  Nenhuma tela existente foi removida ou reordenada.
- `dashboard.py` — removido o item único "Telas novas"; no lugar,
  7 itens individuais da gestante no final da Sidebar (Diário
  Detalhado, Tarefas e Checklist, Orientações Personalizadas, Exames
  Laboratoriais, Acompanhamento Fetal, Medições Pré-natais,
  Conteúdos e Recursos); cada item chama `mudar_aba("nova-<chave>")`,
  que monta a tela dentro do `painel_conteudo` deste dashboard.
- `dashboard_profissional.py` — removido o item único "Telas
  novas"; no lugar, 7 itens individuais do profissional
  (Indicadores e Análises, Locais e Profissionais, Pós-parto e
  Bebês, Exames Laboratoriais, Acompanhamento Fetal, Medições
  Pré-natais, Orientações Personalizadas); cada item chama
  `mudar_aba("nova-<chave>")`, que monta a tela dentro do
  `painel_conteudo` deste dashboard.

## Como ver no PC

```bash
git fetch origin
git checkout telas-novas
git pull origin telas-novas
pip install -r requirements.txt
python main.py
```

Depois de entrar, o menu lateral já mostra os itens novos, cada um
abrindo a sua tela DENTRO do dashboard — o menu inteiro fica no
lugar, sem janela separada, e voltar a um item original é só clicar
nele (não é preciso apertar **Sair**). Não existe mais o item único
"Telas novas" nem a janela separada de telas novas.

Para conferir a separação por perfil:
- Entre como gestante demo (`demo@farmarbaby.local` / `demo123`):
  o menu tem Diário Detalhado, Tarefas e Checklist, Orientações
  Personalizadas, Exames Laboratoriais, Acompanhamento Fetal,
  Medições Pré-natais e Conteúdos e Recursos — e NÃO tem
  Indicadores, Locais e Profissionais nem Pós-parto e Bebês.
- Entre como profissional demo (`mariana.costa@farmarbaby.local` /
  `demo123`): o menu tem Indicadores e Análises, Locais e
  Profissionais, Pós-parto e Bebês, Exames Laboratoriais,
  Acompanhamento Fetal, Medições Pré-natais e Orientações
  Personalizadas — e NÃO tem Diário, Tarefas nem Conteúdos.

## Correção do Painel Gerencial Coletivo (10/12)

**Causa raiz:** em `dashboard_profissional.py`, `self.resumo_coletivo`
era inicializado como `[]` e **nunca era preenchido** —
`carregar_dados_mysql()` só carregava PACIENTES, consultas, alertas
e locais. Por isso `carregar_painel_coletivo()` sempre mostrava
total 0 e o gráfico "Sem dados de trimestre". O seed sozinho não
resolvia: os dados estavam no banco, mas ninguém os agregava.

**O que mudou (só em `dashboard_profissional.py`):**
- Novo `preparar_resumo_coletivo()`, chamado por
  `carregar_dados_mysql()` depois de carregar os dados: uma linha
  base por paciente vinculada (id_usuario, trimestre,
  semana_gestacional) alimenta o total e o gráfico; uma linha por
  sintoma registrado no diário da paciente (via
  `repositorio_engajamento.listar_registros_diario`) alimenta o
  ranking de sintomas.
- Trimestre derivado da `data_provavel_concepcao` (semanas desde a
  concepção; <14 = 1º, <28 = 2º, senão 3º); sem ela, da
  `data_provavel_parto` (40 semanas menos o tempo restante). Sem
  nenhuma das duas, o trimestre fica vazio e nada é inventado.
- O gráfico recebe também a `semana_gestacional`, então ele mesmo
  deriva o trimestre como redundância.
- Se não houver gestante vinculada (seed não rodado), o painel
  continua mostrando total 0 — mas agora com o aviso escrito na
  tela ("Nenhuma gestante vinculada a esta conta. Rode o seed..."),
  em vez de só o zero sem explicação. Pacientes, Alertas, Agenda e
  o menu por perfil não foram alterados.

**Como testar:** rode o seed primeiro (`python
popular_banco_demo.py`), depois `git pull` na branch
`telas-novas` e `python main.py`. Entre como profissional demo
(`mariana.costa@farmarbaby.local` / `demo123`) e abra **Painel
Coletivo**: total **5 gestantes vinculadas**; gráfico de rosca com
2º trimestre 60% (3 gestantes: Ana 24 sem, Camila 16 sem, Eduarda
20 sem) e 3º trimestre 40% (2 gestantes: Beatriz 32 sem, Daniela
36 sem); ranking de sintomas com Náuseas no topo. Sem o seed, o
painel continua 0 — por falta de vínculo, não por bug.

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
- Refatoração por perfil (10/12), smoke test com Xvfb: a gestante
  vê só as 7 telas dela (na ordem do menu) e o profissional só as 7
  dele; chave de outro perfil cai na primeira tela permitida
  (gestante → Diário, profissional → Indicadores); os 7 botões
  novos de cada dashboard chamam a tela certa; o item único "Telas
  novas" não existe mais em nenhum dos dois menus. Os dashboards
  abriram sem MySQL (sem `.env` no teste) e registraram a falha de
  conexão como já faziam antes, sem travar. (Na época as telas
  abriam numa janela separada `TelaNovas`; ver "Integração dentro
  dos dashboards" para a mudança de 10/12 que acabou com ela.)
- O app completo com MySQL real **não** foi testado aqui.
- Correção do Painel Coletivo (10/12), smoke test com Xvfb e
  dados simulados no formato de `listar_pacientes_profissional`:
  cenário seed-like (5 pacientes, 24/32/16/36/20 semanas) → total
  5, trimestres {2º: 3, 3º: 2}, rosca com 2 fatias, ranking com
  Náuseas em 1º (4 registros); cenário com os 3 trimestres (8/16/
  24/32/36 semanas) → rosca com 3 fatias; derivação só pela DPP →
  2º trimestre/24 sem; sem datas → (None, None); cenário vazio →
  total 0 com o aviso "Nenhuma gestante vinculada". O app completo
  com MySQL real **não** foi testado aqui.
- Correção da rolagem e aumento da fonte (10/12), smoke test com
  Xvfb: rolar para baixo e soltar não volta ao topo; trocar de tela
  pelo item de baixo do menu abre a nova tela no topo, com a mesma
  Sidebar; a roda do mouse com o foco num botão do menu rola o
  conteúdo sob o cursor (1 unidade por clique, sem duplicar);
  gráficos cabem na janela em 1366x768, 1280x720, 1024x768 e com
  escala de 125%; nenhum rótulo transborda e todos os botões do
  menu cabem com a fonte maior. O app completo com MySQL real e o
  PC do usuário **não** foram testados aqui.

## Correção da rolagem / pulo e aumento da fonte (10/12)

### O que o usuário viu
Ao clicar num item lá embaixo do menu, o conteúdo "subia para
cima". Na prática eram duas coisas juntas: (1) a tela nova sempre
abre no topo — comportamento esperado, mas nada deixava isso
explícito, então parecia um pulo no meio da navegação; (2) depois
de clicar num botão do menu, a roda do mouse parava de rolar o
conteúdo — no Windows o evento `<MouseWheel>` vai para o widget
com o foco do teclado (o botão clicado), não para o widget sob o
cursor, e o CustomTkinter só rola quando o widget do evento está
dentro do quadro rolável. A tela parecia travada no topo. Além
disso, os gráficos podiam ser cortados na direita em janelas mais
estreitas ou com escala de exibição maior que 100%, e a fonte
estava pequena.

### O que mudou
- `ui_components.py`: novo `instalar_rolagem_sob_cursor(janela)`,
  instalado uma vez em `App.__init__` (`main.py`). Handler global
  (`bind_all` para `<MouseWheel>`/`<Button-4>`/`<Button-5>`) que
  rola o `CTkScrollableFrame` sob o cursor quando o handler do
  CustomTkinter não agiria (foco fora do quadro). Nunca rola duas
  vezes: se o widget do evento já está dentro de um quadro rolável,
  o handler do CustomTkinter já rola e o global não age. Caixas de
  texto, sliders e barras de rolagem mantêm o comportamento próprio.
  Vale para as telas novas e para os dois dashboards.
- `telas_novas.py`: `montar_tela_nova()` (antes `TelaNovas.mudar_tela()`)
  volta explicitamente ao topo
  (`update_idletasks()` + `_parent_canvas.yview_moveto(0)`) — tela
  nova sempre começa no topo, por desenho. `grafico()` ajusta a
  figura à largura real do card (só encolhe, nunca amplia, com
  guarda contra ciclos) e reage ao redimensionar da janela, para
  não cortar na direita.
- Fonte maior (nada diminuiu, cores e identidade iguais):
  `telas_novas.py` — título 24→30, subtítulo 12→15, avisos e
  "Fonte no banco" 11→13, título de card 14→17, linhas 12→14,
  título do gráfico 11→13 e rótulos dos eixos 12; `ui_components.py`
  (Sidebar, usada nas telas novas e nos dois dashboards) — botões
  12→14, altura 42→46, nome 12→14, perfil 10→12, "Sair" 12→14;
  `dashboard_profissional.py` — título da aba 22→26 e subtítulo
  12→14. A Sidebar passou de 270 para 300 px de largura (telas
  novas e os dois dashboards) para os rótulos maiores caberem sem
  cortar; `wraplength` dos textos longos ficou mais conservador
  (680/620) para não cortar em janelas estreitas.
- Conteúdo, dados e distribuição por perfil não mudaram. As telas
  novas continuam com dados fictícios de demonstração.

## Correção do pulo da rolagem que persistiu no Windows (10/12)

O usuário já tinha dado pull do commit b5419680 (fontes maiores
visíveis no vídeo) e a rolagem continuava travada no Diário
Gestacional NOVA. Investigação com o vídeo quadro a quadro e
reprodução em Xvfb:

- Não há retorno ao topo durante a rolagem da mesma tela: fixada a
  posição em 0,15, ela ficou estável por 3 s, e após rolar ficou
  estável por 2 s. Tela nova abrir no topo ao trocar de item do menu
  é comportamento esperado, não bug.
- O fix anterior (handler global que rola o quadro sob o cursor)
  funcionava no teste quando o evento trazia a posição do cursor e
  o cursor estava sobre o conteúdo — mas o vídeo mostra o cursor
  parado sobre o menu lateral o tempo todo (é onde o mouse fica
  depois de clicar no item do menu). Com o cursor no menu, nada
  rolava: a roda não encontrava nenhum quadro rolável sob o cursor.
- O que mudou (`ui_components.py`): o handler global ganhou
  fallback — se não há quadro rolável sob o cursor (ou o evento não
  traz a posição do cursor), a roda rola a página atual: o quadro
  ativo registrado por `definir_quadro_ativo()` ou, sem registro,
  o único `CTkScrollableFrame` visível e rolável da janela. O
  fallback não age sobre campos de entrada (texto, campo, combo,
  slider, barra de rolagem) e nunca duplica a rolagem do
  CustomTkinter.
- O que mudou (`telas_novas.py`): `montar_tela_nova()` registra o quadro
  novo como ativo e dá foco a ele (`corpo.focus_set()`), para que no
  Windows a roda seja entregue a um widget dentro do quadro e o
  handler nativo do CustomTkinter também funcione.
- O botão "Sair" NÃO foi renomeado nem ganhou botão "Voltar": a
  pedido do usuário, o "Sair" continua como está — ele volta ao
  dashboard de origem nas telas novas e vai para o login nos
  dashboards. Com a rolagem corrigida, não é preciso apertar "Sair"
  para voltar de tela.
- Testes (Xvfb, venv do projeto): roda sobre o conteúdo (1 unidade
  por clique, sem duplicar), roda com foco no botão do menu, roda
  sem posição do cursor no evento, roda com o cursor parado no menu
  lateral (antes: não rolava; agora: rola), roda após trocar de tela
  3 vezes e foco no quadro após montar a tela. Não testado no PC
  do usuário nem com roda física no Windows — a confirmação final é
  o teste dele.

## Integração dentro dos dashboards (10/12)

### Diagnóstico corrigido: não era rolagem, era separação
O usuário explicou com um vídeo novo e claro: "Ele não sobe pra
cima... tipo ele meio que separa a parte de baixo, essa parte de
baixo é a mesma". O que acontecia: ao clicar num item de baixo do
menu (ex.: Diário Detalhado), o app destruía o dashboard inteiro
(`limpar_janela()` em `main.abrir_telas_novas()`) e abria a
`TelaNovas` — uma janela/tela separada que só tinha os itens novos
no menu. Ou seja, os itens de baixo se descolavam do painel e
viravam outra tela, e a parte de baixo era a mesma nos dois menus
(duplicada). Para voltar aos itens originais (Início etc.) era
preciso apertar Sair, porque a TelaNovas não tinha esses itens. A
investigação do "pulo da rolagem" foi cancelada: o sintoma era a
troca de janela, não a rolagem.

### O que mudou
- `telas_novas.py`: a classe `TelaNovas` foi removida e substituída
  por `montar_tela_nova(painel, chave, usuario, perfil)`, que monta
  a tela num `CTkScrollableFrame` dentro do painel que recebe. A
  validação por perfil continua: chave do outro perfil cai na
  primeira tela permitida dele. Também foi removido o dicionário
  `_TELAS_POR_CHAVE_ROTULO`, que só servia ao menu da `TelaNovas`.
- `dashboard.py` e `dashboard_profissional.py`: os 7 itens
  "nova-*" de cada dashboard agora chamam
  `mudar_aba("nova-<chave>")` em vez de
  `master.abrir_telas_novas(<chave>, usuario)`. O `mudar_aba()`
  ganhou o ramo `nova-*`: limpa o `painel_conteudo`, marca o item
  como ativo (`set_active`) e chama `montar_tela_nova()` com o
  perfil do dashboard. O menu inteiro (originais + novos) fica
  parado no lugar; voltar a um item original é só clicar nele.
- `main.py`: removidos `abrir_telas_novas()` e
  `voltar_para_dashboard()`, que só existiam para a `TelaNovas`.
- `ui_components.py`: só o comentário do quadro ativo, que citava
  `TelaNovas.mudar_tela()` e agora cita `montar_tela_nova()`.
- O "Sair" continua como está (nos dashboards vai para o login).
  Não foi criado botão "Voltar" — cancelado pelo usuário.
- Conteúdo, dados, fontes e distribuição por perfil não mudaram.
  As telas novas continuam com dados fictícios de demonstração e
  sem ligação com o banco.

### Testes (Xvfb, venv do projeto, sem MySQL real)
Smoke test do fluxo exato do usuário — tudo passou: gestante
entra, clica Diário Detalhado e o menu continua com os 15 itens,
o mesmo objeto dashboard, a mesma janela (1 filho na raiz) e o
Diário dentro do `painel_conteudo`; clica Início e volta ao Início
sem apertar Sair; clica Tarefas, Orientações, Fetal e Medições com
o menu intacto; profissional clica Indicadores, Locais e Pós-parto
com o menu de 11 itens intacto e volta a Pacientes sem Sair;
`main` não tem mais `abrir_telas_novas` nem
`voltar_para_dashboard`; trava de perfil: gestante pedindo
"indicadores" cai em "diario". O app completo com MySQL real e o
PC do usuário **não** foram testados aqui.

## Foco do projeto e recomendação baseada nos dados (10/12)

Orientação do professor (10/12): focar nos pontos principais e no
diferencial — análise dos dados do banco com recomendações — e podar
o excesso. O documento completo está em `FOCO_DO_PROJETO.md`
(diferencial, tabela tela → FOCO / APOIO / PODAR-DEPOIS, e sugestão
de apresentação em 3 pontos). Resumo da poda: Assistente IA e
Pós-parto e Bebês ficam fora da apresentação (código mantido); o
Diário Detalhado (tela nova, demo) é apoio — a fonte real dos dados
continua sendo o Diário Gestacional original.

### O que mudou

- `recomendacoes.py` (novo): agrega os sintomas do diário por
  semana gestacional e por frequência e devolve o sintoma mais
  frequente do período, com orientação genérica. Nunca prescreve
  medicação nem dá diagnóstico; com menos de 3 registros, não há
  recomendação ("Sem registros suficientes para recomendar").
- `telas_novas.py`: a tela Orientações Personalizadas ganhou o
  cartão "Recomendações baseadas nos seus dados" (gestante e
  profissional), e `montar_tela_nova()` agora passa o perfil para
  as telas (`_BaseTelaNova.__init__(..., perfil=...)`).
- Fonte dos dados: tenta o banco via
  `RepositorioEngajamento.listar_registros_diario` (gestante) ou
  `obter_resumo_gestantes_profissional` (profissional); sem banco,
  sem registros ou com login de demonstração/convidado, usa dados
  fixos de demonstração (mesmo padrão do seed: 14 registros,
  semanas 17 a 24, Náuseas no topo com 4 de 14) e a tela declara a
  fonte. É a primeira parte das telas novas que lê o banco de
  verdade quando disponível; o restante das telas novas continua
  com dados fixos de demonstração.
- Conteúdo, fontes, cores e distribuição por perfil não mudaram.

### Testes (Xvfb, venv do projeto, sem MySQL real)

- Lógica pura: demo agrega 14 registros, semanas 17–24, Náuseas
  no topo (4); sem dados ou com 1 registro, sem recomendação;
  resumo profissional agrega por paciente (Náuseas 7 menções em
  2 gestantes no cenário de teste); sem banco, cai para demonstração.
- Tela (smoke): Orientações Personalizadas como gestante e como
  profissional mostram o cartão com "Náuseas foi o sintoma mais
  registrado: 4 de 14 registros, nas semanas 17 a 24", fonte
  "dados de demonstração" e o aviso de que não é diagnóstico; as
  7 telas de cada perfil continuam montando e a trava de perfil
  continua (gestante pedindo "indicadores" cai em "diario").
- Dashboard (smoke): gestante abre Orientações dentro do painel
  com o menu de 15 itens intacto e volta ao Início sem Sair;
  profissional abre com o menu de 11 itens intacto. O app com
  MySQL real e o PC do usuário **não** foram testados aqui.
