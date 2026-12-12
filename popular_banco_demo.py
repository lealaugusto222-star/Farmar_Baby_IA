#!/usr/bin/env python3
"""Popular o banco do Farmar Baby com dados fictícios de demonstração.

Roda NO PC do usuário, dentro da pasta do projeto, usando a conexão
já existente do projeto (config_database.DatabaseConnection, .env na
raiz). Não contém nenhuma credencial: host/usuário/senha/banco vêm do
.env, como no resto do app.

Uso (na branch versao-foco, dentro da pasta do projeto):

    python popular_banco_demo.py            # popula (idempotente)
    python popular_banco_demo.py --dry-run  # só mostra o que faria
    python popular_banco_demo.py --limpar --sim
                                            # SIMULAÇÃO: só mostra o que
                                            # seria apagado, sem apagar nada
    python popular_banco_demo.py --limpar   # pergunta SIM e apaga só o
                                            # que este seed criou
    python popular_banco_demo.py --limpar --force
                                            # apaga sem perguntar

Login demo criado por este script (só demonstração):

    Gestante:      demo@farmarbaby.local / demo123   (Ana Paula Silva)
    Profissional:  mariana.costa@farmarbaby.local / demo123
                   (Dra. Mariana Costa, Obstetrícia)

O seed cria 88 gestantes demo no total (Ana + Beatriz, Camila,
Daniela e Eduarda + 83 novas com e-mails demoNN@farmarbaby.local),
todas vinculadas à Dra. Mariana Costa por consulta, para o Painel
Coletivo e os Indicadores do profissional mostrarem a base toda.

ATENÇÃO — decisão deliberada sobre a origem dos registros:
o app só mostra dados de usuários com origem_registro 'legado' ou
'real' e lote_demo_id NULL (veja banco.validar_login,
repositorio_clinico._ESCOPO_OPERACIONAL e
repositorio_engajamento.listar_registros_diario). Um usuário com
origem_registro='demo' NÃO consegue nem entrar no app, e o diário,
as tarefas e as orientações dele seriam filtrados — as telas
continuariam vazias, que é exatamente o problema que este script
resolve. Por isso os usuários criados aqui são 'legado' com
lote_demo_id NULL (como um cadastro normal), e o rastreio do que é
demonstração é feito de outras duas formas, sem misturar com dados
reais:

1. um lote em demo_lotes (generator_version='popular_banco_demo_v1',
   status 'active'), com todas as chaves criadas registradas no
   manifesto demo_lote_registros;
2. e-mails e códigos demo identificáveis (demo@farmarbaby.local,
   DEMO-PRE-SEED-*, DEMO-MAE-SEED-*, DEMO-BEBE-SEED-*, ...).

O --limpar apaga somente os registros do lote demo (e os usuários
demo por e-mail). Nada real é apagado ou alterado. Além do manifesto,
ele remove os registros FILHOS que apontam para os pais demo — por
exemplo, orientações criadas no app pela profissional demo, ou
feedbacks dos conteúdos demo — porque sem isso o MySQL trava a
exclusão dos pais (erro 1451: a chave estrangeira ainda aponta para
eles). A varredura por vínculo usa o e-mail demo para achar os
filhos de usuários (e só pelo lado da gestante: orientação ou
consulta de uma gestante REAL atendida pela profissional demo é dado
real e fica — nesse caso o usuário demo fica para trás com um aviso,
em vez de apagar dado real). Com --sim, nada é executado: o script
só lista o lote e quantas linhas seriam apagadas por tabela.

Outras divergências conhecidas (não inventadas por cima):
- medicoes_prenatais NÃO tem frequência cardíaca, saturação (SpO2)
  nem temperatura. Esses sinais vivem em sinais_vitais (bpm, spo2,
  temperatura), que este script também popula — é essa tabela que
  alimenta os cards de sinais vitais do dashboard.
- diario_gestacional tem DOIS formatos no projeto: o da migration
  diario_e_engajamento.py (id_usuario, data_registro, semana,
  horas_sono, humor, disposicao, observacoes, alerta) — usado pelo
  app — e o do farmar_baby_demo.sql (id_gestante, humor, sintomas
  como texto, peso_kg, pressao_arterial, anotacoes). O script detecta
  qual formato existe no banco e popula esse; se nenhum existir,
  avisa e pula.
- O mesmo vale para consultas: formato do app (usuarios_id_gestante,
  usuarios_id_profissional, locais_id_local, situacao) versus formato
  do demo.sql (id_gestante, id_profissional, id_local, tipo_consulta,
  status). O script detecta o formato presente.
- dados_gestacao não tem DDL no GitHub (só é referenciado pelas
  migrations e repositórios); o script lê as colunas que existirem
  (usuarios_id_usuario, data_provavel_parto, data_provavel_concepcao,
  tipo_sanguineo) e só usa essas.
- As telas novas de telas_novas.py mostram dados demo fixos no código,
  com duas exceções que já leem o banco: Orientações Personalizadas
  (a recomendação e a lista de orientações) e Indicadores e Análises
  (trimestre, risco, consultas e alertas). Popular o banco faz
  aparecer os gráficos das telas JÁ EXISTENTES — "Minha Evolução"
  (sono e sintomas), Diário, Checklist, Monitoramento, Caderneta e
  o painel do profissional — que são as que estavam vazias na foto
  do usuário, além das duas telas novas ligadas ao banco.
"""

import argparse
import hashlib
import os
import sys
import uuid
from datetime import date, datetime, time, timedelta

try:
    # Import preguiçoso na prática: se o script for rodado fora da pasta
    # do projeto, o --help ainda funciona e o erro de conexão explica
    # onde rodar. Dentro da pasta, config_database.py está ao lado.
    from config_database import DatabaseConnection, DatabaseConnectionError
except ImportError:  # fora da pasta do projeto
    DatabaseConnection = None

    class DatabaseConnectionError(Exception):
        pass

GENERATOR_VERSION = "popular_banco_demo_v1"
SENHA_DEMO = "demo123"
DIAS_SEED = 60

GESTANTE_DEMO = {
    "nome": "Ana Paula Silva",
    "email": "demo@farmarbaby.local",
    "telefone": "(11) 98765-1101",
    "data_nascimento": date(1999, 5, 14),
    "idade": 27,
    "semanas": 24,
    "risco": "Baixo",
    "peso_kg": 64.50,
    "pressao": "110/70 mmHg",
}

PROFISSIONAIS_DEMO = [
    {
        "nome": "Dra. Mariana Costa",
        "email": "mariana.costa@farmarbaby.local",
        "telefone": "(11) 3321-2002",
        "data_nascimento": date(1988, 2, 10),
        "especialidade": "Obstetrícia",
        "registro": "CRM-SP 145820",
    },
    {
        "nome": "Dr. Rafael Almeida",
        "email": "rafael.almeida@farmarbaby.local",
        "telefone": "(11) 3321-3003",
        "data_nascimento": date(1985, 8, 22),
        "especialidade": "Ginecologia e Obstetrícia",
        "registro": "CRM-SP 198432",
    },
    {
        "nome": "Enf. Camila Rocha",
        "email": "camila.rocha@farmarbaby.local",
        "telefone": "(11) 3321-1001",
        "data_nascimento": date(1992, 11, 5),
        "especialidade": "Enfermagem Obstétrica",
        "registro": "COREN-SP 441290",
    },
]

# Outras gestantes (mesmas do farmar_baby_demo.sql), com um volume
# menor de registros, para o painel do profissional não ficar vazio.
OUTRAS_GESTANTES = [
    {
        "nome": "Beatriz Santos", "email": "beatriz.santos@farmarbaby.local",
        "telefone": "(11) 98765-1102", "data_nascimento": date(1995, 3, 2),
        "idade": 31, "semanas": 32, "risco": "Médio", "peso_kg": 72.30,
        "pressao": "130/85 mmHg",
    },
    {
        "nome": "Camila Oliveira", "email": "camila.oliveira@farmarbaby.local",
        "telefone": "(11) 98765-1103", "data_nascimento": date(2002, 7, 20),
        "idade": 24, "semanas": 16, "risco": "Baixo", "peso_kg": 59.80,
        "pressao": "115/75 mmHg",
    },
    {
        "nome": "Daniela Souza", "email": "daniela.souza@farmarbaby.local",
        "telefone": "(11) 98765-1104", "data_nascimento": date(1991, 1, 10),
        "idade": 35, "semanas": 36, "risco": "Alto", "peso_kg": 78.40,
        "pressao": "140/90 mmHg",
    },
    {
        "nome": "Eduarda Pereira", "email": "eduarda.pereira@farmarbaby.local",
        "telefone": "(11) 98765-1105", "data_nascimento": date(1997, 9, 5),
        "idade": 29, "semanas": 20, "risco": "Baixo", "peso_kg": 63.00,
        "pressao": "110/70 mmHg",
    },
]

SINTOMAS = [
    ("Náuseas", "Comum"),
    ("Cansaço", "Comum"),
    ("Dor nas costas", "Comum"),
    ("Insônia", "Comum"),
    ("Azia", "Comum"),
    ("Inchaço", "Comum"),
    ("Ansiedade", "Emocional"),
]

# Mais gestantes demo (pedido do colega): o painel do profissional
# mostrava só 5 pacientes. Com estas 83, o total chega a 88
# (Ana + 4 nomeadas + 83 novas), todas vinculadas à Dra. Mariana
# Costa por consulta. Semanas espalhadas de 8 a 38 (1º, 2º e 3º
# trimestres) e riscos variados; e-mails demoNN@farmarbaby.local,
# senha demo123 (a mesma das outras). Nomes brasileiros fictícios,
# só para demonstração — nenhum dado real.
NOMES_GESTANTES_NOVAS = [
    "Alice Ferreira", "Amanda Ribeiro", "Ana Clara Souza",
    "Bárbara Lima", "Beatriz Carvalho", "Bianca Almeida",
    "Bruna Rocha", "Camila Ferreira", "Carla Mendes",
    "Carolina Alves", "Cecília Barbosa", "Clara Nunes",
    "Débora Castro", "Elisa Monteiro", "Fabiana Teixeira",
    "Fernanda Rocha", "Gabriela Pinto", "Helena Duarte",
    "Isabela Martins", "Jéssica Vieira", "Juliana Cardoso",
    "Karina Lopes", "Larissa Gomes", "Letícia Araújo",
    "Luana Freitas", "Luciana Ramos", "Manuela Correia",
    "Marcela Vieira", "Marina Duarte", "Natália Cunha",
    "Patrícia Sales", "Paula Rodrigues", "Priscila Torres",
    "Rafaela Xavier", "Renata Barros", "Roberta Farias",
    "Sabrina Moura", "Sara Fonseca", "Sofia Mendes",
    "Tatiana Braga", "Thaís Nogueira", "Vanessa Moreira",
    "Vera Lúcia Santos", "Vitória Melo", "Yasmin Peixoto",
    "Aline Cardoso", "Andréa Pires", "Caroline Silva",
    "Daiane Oliveira", "Eduarda Ramos", "Elenice Ferreira",
    "Fabíola Santos", "Giovana Lima", "Ingrid Lopes",
    "Jaqueline Mendes", "Kelly Cristina Rocha", "Laís Fernanda Costa",
    "Lorena Almeida", "Luísa Fernandes", "Márcia Regina Souza",
    "Michele Aparecida Lima", "Mônica Santos", "Nádia Ferreira",
    "Paloma Ribeiro", "Raquel Alves", "Rosana Silva",
    "Sandra Regina Costa", "Suelen Aparecida Mendes",
    "Taís Regina Almeida", "Valéria Cristina Souza", "Viviane Lopes",
    "Ana Beatriz Cardoso", "Ana Júlia Ferreira", "Maria Clara Ribeiro",
    "Maria Eduarda Lima", "Maria Fernanda Alves", "Maria Helena Costa",
    "Maria Luíza Souza", "Maria Vitória Almeida", "Ana Laura Mendes",
    "Ana Luíza Gomes", "Júlia Beatriz Ramos", "Laura Beatriz Silva",
]


def _gestantes_novas():
    """83 gestantes demo a partir dos nomes acima.

    Semanas 8 a 38 (espalhadas nos 3 trimestres), risco variado
    (metade Baixo, resto Médio/Alto) e dados coerentes com a idade.
    """
    gestantes = []
    for i, nome in enumerate(NOMES_GESTANTES_NOVAS):
        ano_nasc = 1988 + (i % 18)
        gestantes.append({
            "nome": nome,
            "email": f"demo{i + 1:02d}@farmarbaby.local",
            "telefone": f"(11) 98765-{1200 + i}",
            "data_nascimento": date(ano_nasc, 1 + (i % 12),
                                     1 + (i % 28)),
            "idade": 2026 - ano_nasc,
            "semanas": 8 + (i * 7) % 31,
            "risco": ("Baixo", "Baixo", "Médio", "Alto")[i % 4],
            "peso_kg": round(58.0 + (i % 20) * 0.9, 1),
            "pressao": ("110/70 mmHg", "115/75 mmHg", "120/80 mmHg",
                        "130/85 mmHg")[i % 4],
        })
    return gestantes


GESTANTES_NOVAS = _gestantes_novas()

# Pares de sintomas por registro do diário (14 registros, índices em
# SINTOMAS). A distribuição é desigual de propósito, para o gráfico e
# a recomendação mostrarem um ranking de verdade — e não um empate:
# Náuseas 9, Dor nas costas 6, Cansaço 5, Inchaço 4, Ansiedade 2,
# Insônia 1, Azia 1 (28 menções). É só a distribuição das ocorrências,
# nenhum valor clínico foi inventado. O mesmo padrão é espelhado nos
# dados fixos de demonstração de recomendacoes.py (_registros_demo).
# Vale para as 5 gestantes nomeadas (Ana + 4), que usam os 14 pares.
PARES_SINTOMAS_DIARIO = [
    (0, 2), (0, 1), (0, 5), (0, 2), (0, 1), (0, 6), (0, 2),
    (0, 5), (0, 1), (2, 5), (1, 6), (2, 3), (1, 4), (2, 5),
]


def _pares_diario_volume(indice, quantidade=8):
    """Pares de sintomas do diário das 83 gestantes do volume.

    Os 8 primeiros pares de PARES_SINTOMAS_DIARIO incluem Náuseas em
    TODOS os registros, então todas as 88 gestantes tinham Náuseas —
    e, pior, todos os 5 sintomas do volume apareciam em 100% das
    gestantes, sem contraste nenhum para a profissional. Aqui cada
    gestante tem só alguns sintomas (determinístico, pelo índice):
    Náuseas em ~70% delas, Dor nas costas ~40%, Cansaço ~30%,
    Inchaço ~40%, Ansiedade ~25%, Insônia ~15%, Azia ~12%. Dentro
    dos registros, o 1º sintoma do pool (Náuseas, quando presente)
    aparece em mais da metade, para continuar claramente no topo.
    Com as 5 nomeadas (que têm todos os sintomas), o padrão da base
    fica: Náuseas 64 de 88 (73%), Cansaço 55 (62%), Dor nas costas
    50 (57%), Inchaço 39 (44%), Ansiedade 25 (28%), Insônia 14
    (16%), Azia 12 (14%) — e varia por trimestre (Náuseas em 65%
    no 1º, 71% no 2º e 80% no 3º, na data do seed).
    """
    sintomas = []
    if indice % 10 < 7:
        sintomas.append(0)  # Náuseas
    if (indice + 3) % 10 < 4:
        sintomas.append(2)  # Dor nas costas
    if indice % 7 < 2:
        sintomas.append(1)  # Cansaço
    if indice % 5 < 2:
        sintomas.append(5)  # Inchaço
    if indice % 4 < 1:
        sintomas.append(6)  # Ansiedade
    if indice % 7 < 1:
        sintomas.append(3)  # Insônia
    if indice % 8 < 1:
        sintomas.append(4)  # Azia
    ordem = [0, 2, 1, 5, 6, 3, 4]
    pool = [s for s in ordem if s in sintomas]
    if len(pool) < 2:
        for reserva in (2, 1):
            if reserva not in pool:
                pool.append(reserva)
    # O 1º sintoma do pool aparece em mais da metade dos registros.
    padrao = [(0, 1), (0, 2), (0, 1), (0, 3),
              (1, 2), (0, 2), (0, 1), (0, 3)]
    pares = []
    for a, b in padrao[:quantidade]:
        a %= len(pool)
        b %= len(pool)
        if a == b:
            b = (b + 1) % len(pool)
        pares.append((pool[a], pool[b]))
    return pares

DIAS_SEMANA_PT = [
    "segunda", "terça", "quarta", "quinta", "sexta", "sabado", "domingo",
]

# Chave primária de cada tabela (para o --limpar ler o manifesto).
PK_POR_TABELA = {
    "usuarios": "id_usuario",
    "dados_gestacao": "id_dados_gestacao",
    "sinais_vitais": "id_sinais_vitais",
    "diario_gestacional": "id_diario",
    "registro_sintomas": None,
    "sintomas": "id_sintoma",
    "tarefas_gestante": "id_tarefa",
    "orientacoes_profissionais": "id_orientacao",
    "exames_laboratoriais": "id_exame_laboratorial",
    "medicoes_prenatais": "id_medicao_prenatal",
    "acompanhamentos_fetais": "id_acompanhamento_fetal",
    "consultas": "id_consultas",
    "locais": "id_local",
    "locais_atendimento": "id_local",
    "profissionais": "id_profissional",
    "gestantes": "id_gestante",
    "alertas": "id_alerta",
    "alertas_clinicos": "id_alertas_clinicos",
    "conteudos_educativos": "id_conteudo",
    "conteudos_educativos_demo": "id_conteudo",
    "recursos_organizacoes_demo": "id_recurso",
    "pacientes_pos_parto_demo": "id_mae",
    "bebes_demo": "id_bebe",
    "alertas_neonatais_demo": "id_alerta",
}

# Subconsulta dos usuários demo (por e-mail): a varredura por vínculo
# do --limpar usa ela em vez da lista do manifesto, porque o manifesto
# só tem o que ESTA versão do seed registrou — usuários demo criados
# por uma versão anterior continuam demo pelo e-mail. Linhas de
# gestantes REAIS nunca entram aqui, mesmo quando o profissional
# demo atendeu elas: nesses casos o usuário demo fica para trás com
# um aviso, em vez de apagar dado real.
SQL_USUARIOS_DEMO = (
    "SELECT id_usuario FROM usuarios "
    "WHERE LOWER(email) LIKE '%@farmarbaby.local'"
)

# Ordem de exclusão do --limpar (filhos antes dos pais), usada pelo
# passo do manifesto. Antes dela, o limpar faz uma varredura por
# vínculo (ver limpar): apaga os filhos que apontam para pais demo
# mesmo quando não estão no manifesto — sem isso, orientações
# criadas no app e feedbacks de conteúdos demo travam a exclusão
# dos pais com erro 1451.
ORDEM_LIMPEZA = [
    "registro_sintomas",
    "alertas_neonatais_demo",
    "bebes_demo",
    "pacientes_pos_parto_demo",
    "acompanhamentos_fetais",
    "exames_laboratoriais",
    "medicoes_prenatais",
    "sinais_vitais",
    "diario_gestacional",
    "tarefas_gestante",
    "orientacoes_profissionais",
    "consultas",
    "dados_gestacao",
    "alertas_clinicos",
    "alertas",
    "gestantes",
    "conteudos_educativos_demo",
    "recursos_organizacoes_demo",
    "conteudos_educativos",
    "sintomas",
    "profissionais",
    "locais_atendimento",
    "locais",
    "usuarios",
]


def _gerar_hash(senha, salt=None):
    """Mesmo formato de banco._gerar_hash: salt_hex:pbkdf2_hex."""
    if salt is None:
        salt = os.urandom(16)
    resultado = hashlib.pbkdf2_hmac(
        "sha256", senha.encode("utf-8"), salt, 100_000
    )
    return salt.hex() + ":" + resultado.hex()


def _enum_valores(tipo_coluna):
    """Extrai os valores de um COLUMN_TYPE ENUM('a','b',...)."""
    if not tipo_coluna or not tipo_coluna.strip().lower().startswith("enum("):
        return []
    dentro = tipo_coluna.strip()[5:-1]
    valores = []
    for parte in dentro.split(","):
        parte = parte.strip().strip("'")
        if parte:
            valores.append(parte)
    return valores


class Seed:
    def __init__(self, dry_run=False):
        self.dry_run = dry_run
        self.conn = None
        self.tabelas = set()
        self.colunas = {}
        self.contagem = {}  # tabela -> {"inserido": n, "existente": n}
        self.avisos = []
        self.lote_id = None
        self.hoje = date.today()
        self._proximo_id_falso = -1

    def _id_falso(self):
        """ID negativo só para o dry-run (nunca é gravado)."""
        self._proximo_id_falso -= 1
        return self._proximo_id_falso

    # ---------------------------------------------------------- infra
    def contar(self, tabela, inserido=True):
        entrada = self.contagem.setdefault(
            tabela, {"inserido": 0, "existente": 0}
        )
        entrada["inserido" if inserido else "existente"] += 1

    def avisar(self, mensagem):
        self.avisos.append(mensagem)
        print(f"  [aviso] {mensagem}")

    def conectar(self):
        if DatabaseConnection is None:
            print(
                "ERRO: não encontrei config_database.py. Rode este script "
                "dentro da pasta do projeto Farmar_Baby_IA, na branch "
                "telas-novas:\n"
                "    python popular_banco_demo.py"
            )
            sys.exit(1)
        try:
            self.conn = DatabaseConnection.get_connection()
        except (DatabaseConnectionError, Exception) as erro:
            print(
                "ERRO: não consegui conectar ao MySQL com o .env do "
                f"projeto: {erro}"
            )
            print(
                "Confira DB_HOST, DB_USER, DB_NAME, DB_PASSWORD e DB_PORT "
                "no arquivo .env na raiz do projeto."
            )
            sys.exit(1)

    def fetchone(self, sql, params=()):
        cursor = self.conn.execute(sql, params)
        try:
            return cursor.fetchone()
        finally:
            cursor.close()

    def fetchall(self, sql, params=()):
        cursor = self.conn.execute(sql, params)
        try:
            return cursor.fetchall()
        finally:
            cursor.close()

    def inserir(self, sql, params=()):
        """Executa um INSERT e retorna o lastrowid.

        No dry-run nada é gravado e retorna um ID falso negativo, só
        para as checagens de existência seguintes funcionarem.
        """
        if self.dry_run:
            return self._id_falso()
        cursor = self.conn.execute(sql, params)
        try:
            return cursor.lastrowid
        finally:
            cursor.close()

    def introspectar(self):
        linhas = self.fetchall(
            "SELECT table_name FROM information_schema.tables "
            "WHERE table_schema = DATABASE() AND table_type = 'BASE TABLE'"
        )
        self.tabelas = {linha[0] for linha in linhas}
        for tabela in sorted(self.tabelas):
            linhas = self.fetchall(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_schema = DATABASE() AND table_name = ?",
                (tabela,),
            )
            self.colunas[tabela] = {linha[0] for linha in linhas}

    def tem(self, tabela, *cols):
        if tabela not in self.tabelas:
            return False
        return all(col in self.colunas.get(tabela, set()) for col in cols)

    def registrar_manifesto(self, tabela, chave):
        """Registra a chave criada no manifesto do lote (se existir)."""
        if self.dry_run or not self.lote_id:
            return
        if "demo_lote_registros" not in self.tabelas:
            return
        try:
            self.inserir(
                "INSERT IGNORE INTO demo_lote_registros "
                "(id_lote_demo, tipo_registro, chave_primaria) "
                "VALUES (?, ?, ?)",
                (self.lote_id, tabela, str(chave)),
            )
        except Exception as erro:  # manifesto é rastreio, não trava o seed
            self.avisar(
                f"não consegui registrar {tabela}:{chave} no manifesto: {erro}"
            )

    def garantir_lote(self):
        """Reutiliza o lote ativo deste script ou cria um novo."""
        if "demo_lotes" not in self.tabelas:
            self.avisar(
                "tabela demo_lotes não existe — o seed continua sem "
                "lote/manifesto (rode migrations/demo_isolation.py para "
                "ter rastreio e --limpar)."
            )
            return
        linha = self.fetchone(
            "SELECT id_lote_demo FROM demo_lotes "
            "WHERE generator_version = ? "
            "AND status IN ('planned', 'generating', 'active') "
            "ORDER BY created_at DESC LIMIT 1",
            (GENERATOR_VERSION,),
        )
        if linha:
            self.lote_id = linha[0]
            print(f"Lote demo reutilizado: {self.lote_id}")
            return
        self.lote_id = str(uuid.uuid4())
        self.inserir(
            "INSERT INTO demo_lotes "
            "(id_lote_demo, status, generator_version, seed) "
            "VALUES (?, 'active', ?, ?)",
            (self.lote_id, GENERATOR_VERSION, 20261210),
        )
        print(f"Lote demo criado: {self.lote_id}")

    # ------------------------------------------------------- usuários
    def garantir_usuario(self, dados, tipo):
        """Cria ou reutiliza um usuário; retorna o id_usuario."""
        linha = self.fetchone(
            "SELECT id_usuario, origem_registro FROM usuarios "
            "WHERE LOWER(email) = ? LIMIT 1",
            (dados["email"].lower(),),
        )
        if linha:
            if linha[1] == "demo":
                self.avisar(
                    f"o usuário {dados['email']} já existe com origem "
                    "'demo' — ele NÃO consegue entrar no app nem ver os "
                    "dados (o login só aceita 'legado'/'real'). Apague-o "
                    "ou troque a origem dele para 'legado' antes de rodar "
                    "o seed de novo."
                )
            self.contar("usuarios", inserido=False)
            return linha[0]
        cols = ["nome_completo", "email", "telefone", "data_nascimento",
                "senha_hast", "tipo", "origem_registro"]
        vals = [dados["nome"], dados["email"].lower(), dados["telefone"],
                dados["data_nascimento"], _gerar_hash(SENHA_DEMO), tipo,
                "legado"]
        if "lote_demo_id" in self.colunas.get("usuarios", set()):
            cols.append("lote_demo_id")
            vals.append(None)
        novo_id = self.inserir(
            f"INSERT INTO usuarios ({', '.join(cols)}) "
            f"VALUES ({', '.join('?' for _ in cols)})",
            tuple(vals),
        )
        self.contar("usuarios", inserido=True)
        if novo_id:
            self.registrar_manifesto("usuarios", novo_id)
        return novo_id

    def garantir_gestacao(self, usuario_id, semanas):
        """Cria a gestação (dados_gestacao) se a tabela existir."""
        if "dados_gestacao" not in self.tabelas:
            self.avisar(
                "tabela dados_gestacao não existe — medições, exames e "
                "acompanhamento fetal serão gravados sem vínculo de "
                "gestação (dados_gestacao_id_dados_gestacao NULL)."
            )
            return None
        if not self.tem("dados_gestacao", "usuarios_id_usuario"):
            self.avisar(
                "dados_gestacao sem a coluna usuarios_id_usuario — "
                "não sei vincular a gestação; pulando."
            )
            return None
        linha = self.fetchone(
            "SELECT id_dados_gestacao FROM dados_gestacao "
            "WHERE usuarios_id_usuario = ? ORDER BY id_dados_gestacao "
            "DESC LIMIT 1",
            (usuario_id,),
        )
        if linha:
            self.contar("dados_gestacao", inserido=False)
            return linha[0]
        dpp = self.hoje + timedelta(days=(40 - semanas) * 7)
        concepcao = dpp - timedelta(days=280)
        cols = ["usuarios_id_usuario"]
        vals = [usuario_id]
        opcionais = {
            "data_provavel_parto": dpp,
            "data_provavel_concepcao": concepcao,
            "tipo_sanguineo": "O+",
        }
        for col, valor in opcionais.items():
            if col in self.colunas["dados_gestacao"]:
                cols.append(col)
                vals.append(valor)
        novo_id = self.inserir(
            f"INSERT INTO dados_gestacao ({', '.join(cols)}) "
            f"VALUES ({', '.join('?' for _ in cols)})",
            tuple(vals),
        )
        self.contar("dados_gestacao", inserido=True)
        if novo_id:
            self.registrar_manifesto("dados_gestacao", novo_id)
        return novo_id

    # ------------------------------------------------- sinais vitais
    def popular_sinais_vitais(self, usuario_id, semanas, quantidade):
        if not self.tem("sinais_vitais", "usuarios_id_usuario",
                        "data_hora", "bpm"):
            self.avisar(
                "tabela sinais_vitais ausente ou sem colunas esperadas — "
                "os cards de FC/SpO2/temperatura do Monitoramento vão "
                "continuar vazios."
            )
            return
        cols_base = ["usuarios_id_usuario", "data_hora", "dia_semana",
                     "bpm", "pa_sistolica", "pa_diastolica", "spo2",
                     "temperatura", "origem"]
        for i in range(quantidade):
            dias_atras = (quantidade - 1 - i) * 5
            data = self.hoje - timedelta(days=dias_atras)
            data_hora = datetime.combine(data, time(9, 0))
            existe = self.fetchone(
                "SELECT id_sinais_vitais FROM sinais_vitais "
                "WHERE usuarios_id_usuario = ? AND data_hora = ? LIMIT 1",
                (usuario_id, data_hora),
            )
            if existe:
                self.contar("sinais_vitais", inserido=False)
                continue
            bpm = 70 + (i % 5) * 2
            sis = 110 + (i % 4) * 2
            dia = sis - 40
            novo_id = self.inserir(
                "INSERT INTO sinais_vitais "
                "(usuarios_id_usuario, data_hora, dia_semana, bpm, "
                "pa_sistolica, pa_diastolica, spo2, temperatura, origem) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Manual')",
                (usuario_id, data_hora, DIAS_SEMANA_PT[data.weekday()],
                 bpm, sis, dia, 97 + (i % 3), 36.4 + (i % 5) * 0.1),
            )
            self.contar("sinais_vitais", inserido=True)
            if novo_id:
                self.registrar_manifesto("sinais_vitais", novo_id)

    # ------------------------------------------- sintomas e diário
    def popular_sintomas(self):
        if "sintomas" not in self.tabelas:
            self.avisar("tabela sintomas não existe — diário sem catálogo.")
            return {}
        mapa = {}
        for nome, categoria in SINTOMAS:
            linha = self.fetchone(
                "SELECT id_sintoma FROM sintomas WHERE nome = ? LIMIT 1",
                (nome,),
            )
            if linha:
                mapa[nome] = linha[0]
                self.contar("sintomas", inserido=False)
                continue
            novo_id = self.inserir(
                "INSERT INTO sintomas (nome, categoria) VALUES (?, ?)",
                (nome, categoria),
            )
            self.contar("sintomas", inserido=True)
            if novo_id:
                mapa[nome] = novo_id
                self.registrar_manifesto("sintomas", novo_id)
        return mapa

    def popular_diario(self, usuario_id, gestante_id, semanas,
                       mapa_sintomas, quantidade=14, indice_volume=None):
        """Diário no formato que existir: migration (id_usuario) ou demo.

        ``quantidade`` é o número de registros do diário (padrão 14,
        como a Ana); as gestantes novas do volume de 88 usam 8, com
        pares variados por gestante (ver _pares_diario_volume) — o
        ranking continua com Náuseas no topo, mas nem todas têm todos
        os sintomas. ``indice_volume`` é o índice da gestante no
        volume (0 a 82); sem ele, valem os pares de
        PARES_SINTOMAS_DIARIO (as 5 nomeadas).
        """
        if self.tem("diario_gestacional", "id_usuario", "data_registro",
                    "horas_sono"):
            self._popular_diario_migration(
                usuario_id, semanas, mapa_sintomas, quantidade,
                indice_volume,
            )
        elif self.tem("diario_gestacional", "id_gestante", "data_registro"):
            self._popular_diario_demo(gestante_id, semanas, quantidade)
        else:
            self.avisar(
                "diario_gestacional não existe ou não tem as colunas "
                "esperadas em nenhum dos dois formatos — 'Minha Evolução' "
                "e o Diário vão continuar vazios."
            )

    def _popular_diario_migration(self, usuario_id, semanas,
                                  mapa_sintomas, quantidade=14,
                                  indice_volume=None):
        humores = ["Bem", "Tranquila", "Cansada", "Ansiosa"]
        disposicoes = ["Disposta", "Animada", "Cansada"]
        nomes_sintomas = [nome for nome, _ in SINTOMAS]
        if indice_volume is None:
            pares = PARES_SINTOMAS_DIARIO[:quantidade]
        else:
            pares = _pares_diario_volume(indice_volume, quantidade)
        for i, par in enumerate(pares):
            dias_atras = (len(pares) - 1 - i) * 4
            data = self.hoje - timedelta(days=dias_atras)
            semana = max(1, semanas - dias_atras // 7)
            data_registro = datetime.combine(data, time(20, 0))
            existe = self.fetchone(
                "SELECT id_diario FROM diario_gestacional "
                "WHERE id_usuario = ? AND DATE(data_registro) = ? LIMIT 1",
                (usuario_id, data),
            )
            if existe:
                self.contar("diario_gestacional", inserido=False)
                continue
            horas_sono = 6.0 + (i % 6) * 0.5
            alerta = (i == 9)  # um registro com alerta crítico, de exemplo
            obs = (
                "Dor de cabeça leve à tarde; orientada a medir a pressão "
                "e avisar a equipe se voltar."
                if alerta else
                "Dia tranquilo, caminhada leve pela manhã."
            )
            novo_id = self.inserir(
                "INSERT INTO diario_gestacional "
                "(id_usuario, data_registro, semana_gestacional, "
                "horas_sono, humor, disposicao, observacoes, "
                "alerta_critico_acionado) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (usuario_id, data_registro, semana, horas_sono,
                 humores[i % len(humores)], disposicoes[i % len(disposicoes)],
                 obs, alerta),
            )
            self.contar("diario_gestacional", inserido=True)
            if novo_id:
                self.registrar_manifesto("diario_gestacional", novo_id)
                # Pares com ranking (ver PARES_SINTOMAS_DIARIO): Náuseas
                # no topo, demais em ordem decrescente — nunca um empate.
                escolhidos = [
                    nomes_sintomas[indice]
                    for indice in par
                ]
                for nome in escolhidos:
                    sid = mapa_sintomas.get(nome)
                    if sid is None:
                        continue
                    self.inserir(
                        "INSERT IGNORE INTO registro_sintomas "
                        "(id_diario, id_sintoma) VALUES (?, ?)",
                        (novo_id, sid),
                    )
                    self.registrar_manifesto(
                        "registro_sintomas", f"{novo_id}:{sid}"
                    )
                    self.contar("registro_sintomas", inserido=True)

    def _popular_diario_demo(self, gestante_id, semanas, quantidade=14):
        if gestante_id is None:
            return
        for i in range(quantidade):
            dias_atras = (quantidade - 1 - i) * 4
            data = self.hoje - timedelta(days=dias_atras)
            existe = self.fetchone(
                "SELECT id_registro FROM diario_gestacional "
                "WHERE id_gestante = ? AND data_registro = ? LIMIT 1",
                (gestante_id, data),
            )
            if existe:
                self.contar("diario_gestacional", inserido=False)
                continue
            novo_id = self.inserir(
                "INSERT INTO diario_gestacional "
                "(id_gestante, data_registro, humor, sintomas, peso_kg, "
                "pressao_arterial, anotacoes) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (gestante_id, data, "Bem" if i % 2 == 0 else "Cansada",
                 "Náuseas, Cansaço", 62.0 + i * 0.2, "110/70 mmHg",
                 "Registro de demonstração."),
            )
            self.contar("diario_gestacional", inserido=True)
            if novo_id:
                self.registrar_manifesto("diario_gestacional", novo_id)

    # -------------------------------------------------------- tarefas
    def popular_tarefas(self, usuario_id):
        if not self.tem("tarefas_gestante", "id_usuario", "descricao"):
            self.avisar("tabela tarefas_gestante ausente — Checklist vazio.")
            return
        tarefas = [
            ("Fazer exame de sangue (hemograma)", 10, True),
            ("Tomar vacina dTpa", 15, False),
            ("Agendar ultrassonografia morfológica", 22, False),
            ("Levar caderneta da gestante na consulta", -5, True),
            ("Separar documentos para o plano de parto", 30, False),
            ("Comprar suplemento de ferro indicado", 3, True),
        ]
        for descricao, dias, concluida in tarefas:
            existe = self.fetchone(
                "SELECT id_tarefa FROM tarefas_gestante "
                "WHERE id_usuario = ? AND descricao = ? LIMIT 1",
                (usuario_id, descricao),
            )
            if existe:
                self.contar("tarefas_gestante", inserido=False)
                continue
            prazo = self.hoje + timedelta(days=dias)
            novo_id = self.inserir(
                "INSERT INTO tarefas_gestante "
                "(id_usuario, descricao, prazo, concluida) "
                "VALUES (?, ?, ?, ?)",
                (usuario_id, descricao, prazo, concluida),
            )
            self.contar("tarefas_gestante", inserido=True)
            if novo_id:
                self.registrar_manifesto("tarefas_gestante", novo_id)

    # --------------------------------------- locais, consultas, vínculo
    def popular_locais(self):
        locais_reais = {}
        if self.tem("locais", "endereco", "bairro", "municipio", "cidade"):
            for endereco, bairro, municipio, cidade in [
                ("Av. Brasil, 450", "Centro", "São Paulo", "São Paulo"),
                ("Rua das Flores, 120", "Jardim", "São Paulo", "São Paulo"),
                ("Av. Paulista, 980", "Bela Vista", "São Paulo", "São Paulo"),
            ]:
                linha = self.fetchone(
                    "SELECT id_local FROM locais WHERE endereco = ? LIMIT 1",
                    (endereco,),
                )
                if linha:
                    locais_reais[endereco] = linha[0]
                    self.contar("locais", inserido=False)
                    continue
                novo_id = self.inserir(
                    "INSERT INTO locais (endereco, bairro, municipio, "
                    "cidade) VALUES (?, ?, ?, ?)",
                    (endereco, bairro, municipio, cidade),
                )
                self.contar("locais", inserido=True)
                if novo_id:
                    locais_reais[endereco] = novo_id
                    self.registrar_manifesto("locais", novo_id)
        locais_demo = {}
        if self.tem("locais_atendimento", "nome", "tipo", "endereco",
                    "telefone"):
            for nome, tipo, endereco, telefone in [
                ("UBS Central Materno-Infantil", "UBS",
                 "Av. Brasil, 450 - Centro", "(11) 3321-1001"),
                ("Hospital Maternidade Vida", "Maternidade",
                 "Rua das Flores, 120 - Jardim", "(11) 3321-2002"),
                ("Clínica Cuidar Gestante", "Clínica",
                 "Av. Paulista, 980 - Bela Vista", "(11) 3321-3003"),
                ("UBS Vila Esperança", "UBS",
                 "Rua da Paz, 88 - Vila Esperança", "(11) 3321-4004"),
            ]:
                linha = self.fetchone(
                    "SELECT id_local FROM locais_atendimento "
                    "WHERE nome = ? LIMIT 1",
                    (nome,),
                )
                if linha:
                    locais_demo[nome] = linha[0]
                    self.contar("locais_atendimento", inserido=False)
                    continue
                novo_id = self.inserir(
                    "INSERT INTO locais_atendimento "
                    "(nome, tipo, endereco, telefone) VALUES (?, ?, ?, ?)",
                    (nome, tipo, endereco, telefone),
                )
                self.contar("locais_atendimento", inserido=True)
                if novo_id:
                    locais_demo[nome] = novo_id
                    self.registrar_manifesto("locais_atendimento", novo_id)
        if not locais_reais and not locais_demo:
            self.avisar(
                "nem locais nem locais_atendimento existem — consultas "
                "sem local e painel do profissional sem endereço."
            )
        return locais_reais, locais_demo

    def popular_profissionais_demo(self, locais_demo):
        ids = {}
        if not self.tem("profissionais", "nome", "especialidade",
                        "registro_profissional"):
            return ids
        locais = list(locais_demo.values())
        for i, prof in enumerate(PROFISSIONAIS_DEMO):
            linha = self.fetchone(
                "SELECT id_profissional FROM profissionais "
                "WHERE nome = ? LIMIT 1",
                (prof["nome"],),
            )
            if linha:
                ids[prof["nome"]] = linha[0]
                self.contar("profissionais", inserido=False)
                continue
            id_local = locais[i % len(locais)] if locais else None
            cols = ["nome", "especialidade", "registro_profissional"]
            vals = [prof["nome"], prof["especialidade"], prof["registro"]]
            if id_local is not None and "id_local" in self.colunas["profissionais"]:
                cols.append("id_local")
                vals.append(id_local)
            novo_id = self.inserir(
                f"INSERT INTO profissionais ({', '.join(cols)}) "
                f"VALUES ({', '.join('?' for _ in cols)})",
                tuple(vals),
            )
            self.contar("profissionais", inserido=True)
            if novo_id:
                ids[prof["nome"]] = novo_id
                self.registrar_manifesto("profissionais", novo_id)
        return ids

    def _situacoes_consulta(self):
        """Valores permitidos de consultas.situacao, se for ENUM."""
        linha = self.fetchone(
            "SELECT COLUMN_TYPE FROM information_schema.columns "
            "WHERE table_schema = DATABASE() AND table_name = 'consultas' "
            "AND column_name = 'situacao'"
        )
        return _enum_valores(linha[0]) if linha else []

    def popular_consultas(self, usuario_id, profissional_id, gestacao_id,
                          locais_reais, consulta_hoje=False):
        if "consultas" not in self.tabelas:
            self.avisar("tabela consultas não existe.")
            return
        cols = self.colunas["consultas"]
        if {"usuarios_id_gestante", "usuarios_id_profissional",
                "locais_id_local", "data_consulta", "horario",
                "situacao"} <= cols:
            self._popular_consultas_app(
                usuario_id, profissional_id, gestacao_id, locais_reais,
                consulta_hoje=consulta_hoje,
            )
        elif {"id_gestante", "id_profissional", "id_local",
              "data_consulta", "horario", "status"} <= cols:
            self.avisar(
                "consultas está no formato do demo.sql (id_gestante, "
                "status) — o app lê o formato usuarios_id_gestante/"
                "situacao, então essas consultas aparecem nas views de "
                "indicadores, mas não no painel do profissional."
            )
        else:
            self.avisar(
                "consultas existe mas sem as colunas esperadas em nenhum "
                "dos dois formatos — pulando."
            )

    def _popular_consultas_app(self, usuario_id, profissional_id,
                               gestacao_id, locais_reais,
                               consulta_hoje=False):
        """3 consultas por gestante: uma passada e duas futuras.

        Com `consulta_hoje`, a primeira consulta cai no dia em que o
        seed roda (data relativa, nunca fixa), para a tela de
        Pacientes mostrar consultas hoje. A tela só conta consultas
        com situação "agendado" e data de hoje, por isso a consulta
        de hoje é sempre "agendada". Sem o flag, as datas são -7,
        +2 e +9 dias, como antes.
        """
        situacoes = self._situacoes_consulta()
        futura = "agendado" if "agendado" in situacoes else (
            situacoes[0] if situacoes else "agendado")
        passada = "concluido" if "concluido" in situacoes else futura
        locais = list(locais_reais.values())
        if not locais:
            self.avisar(
                "sem local em 'locais' — não dá para criar consultas no "
                "formato do app (locais_id_local é obrigatório)."
            )
            return
        primeira = ((0, "09:00:00", futura) if consulta_hoje
                    else (-7, "09:00:00", passada))
        for dias, horario, situacao in [
            primeira,
            (2, "10:30:00", futura),
            (9, "14:00:00", futura),
        ]:
            data = self.hoje + timedelta(days=dias)
            existe = self.fetchone(
                "SELECT id_consultas FROM consultas "
                "WHERE usuarios_id_gestante = ? "
                "AND usuarios_id_profissional = ? "
                "AND data_consulta = ? AND horario = ? LIMIT 1",
                (usuario_id, profissional_id, data, horario),
            )
            if existe:
                self.contar("consultas", inserido=False)
                continue
            cols = ["data_consulta", "horario", "situacao",
                    "usuarios_id_gestante", "usuarios_id_profissional",
                    "locais_id_local"]
            vals = [data, horario, situacao, usuario_id, profissional_id,
                    locais[0]]
            if ("dados_gestacao_id_dados_gestacao" in self.colunas["consultas"]
                    and gestacao_id is not None):
                cols.append("dados_gestacao_id_dados_gestacao")
                vals.append(gestacao_id)
            novo_id = self.inserir(
                f"INSERT INTO consultas ({', '.join(cols)}) "
                f"VALUES ({', '.join('?' for _ in cols)})",
                tuple(vals),
            )
            self.contar("consultas", inserido=True)
            if novo_id:
                self.registrar_manifesto("consultas", novo_id)

    def popular_consultas_demo(self, gestante_id, profissional_id,
                               local_id):
        """Consultas no formato demo.sql (tabela gestantes)."""
        if gestante_id is None or "consultas" not in self.tabelas:
            return
        if not {"id_gestante", "id_profissional", "id_local",
                "data_consulta", "horario", "status"} <= self.colunas["consultas"]:
            return
        for dias, horario, tipo, status in [
            (0, "09:00:00", "Pré-natal de Rotina", "Confirmada"),
            (2, "14:00:00", "Consulta de Enfermagem Obstétrica", "Agendada"),
            (5, "15:30:00", "Ultrassonografia Morfológica", "Agendada"),
        ]:
            data = self.hoje + timedelta(days=dias)
            existe = self.fetchone(
                "SELECT id_consulta FROM consultas WHERE id_gestante = ? "
                "AND data_consulta = ? AND horario = ? LIMIT 1",
                (gestante_id, data, horario),
            )
            if existe:
                self.contar("consultas", inserido=False)
                continue
            novo_id = self.inserir(
                "INSERT INTO consultas "
                "(id_gestante, id_profissional, id_local, data_consulta, "
                "horario, tipo_consulta, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (gestante_id, profissional_id, local_id, data, horario,
                 tipo, status),
            )
            self.contar("consultas", inserido=True)
            if novo_id:
                self.registrar_manifesto("consultas", novo_id)

    def popular_orientacoes(self, usuario_id, profissional_id):
        if not self.tem("orientacoes_profissionais", "id_gestante",
                        "id_profissional", "texto"):
            self.avisar(
                "tabela orientacoes_profissionais ausente — sem orientações."
            )
            return
        for texto in [
            "Manter caminhada leve e hidratação ao longo do dia. "
            "Confirmar a prática de exercícios com o pré-natalista.",
            "Aferir a pressão arterial duas vezes por semana e anotar "
            "os valores para mostrar na próxima consulta.",
            "Repouso relativo e retorno antecipado se houver dor de "
            "cabeça forte, visão turva ou inchaço repentino.",
        ]:
            existe = self.fetchone(
                "SELECT id_orientacao FROM orientacoes_profissionais "
                "WHERE id_gestante = ? AND texto = ? LIMIT 1",
                (usuario_id, texto),
            )
            if existe:
                self.contar("orientacoes_profissionais", inserido=False)
                continue
            novo_id = self.inserir(
                "INSERT INTO orientacoes_profissionais "
                "(id_gestante, id_profissional, texto) VALUES (?, ?, ?)",
                (usuario_id, profissional_id, texto),
            )
            self.contar("orientacoes_profissionais", inserido=True)
            if novo_id:
                self.registrar_manifesto("orientacoes_profissionais", novo_id)

    # ------------------------------------------- exames, medições, fetal
    def popular_exames(self, usuario_id, gestacao_id):
        if not self.tem("exames_laboratoriais", "usuarios_id_usuario",
                        "tipo_exame", "solicitado_em", "status"):
            self.avisar("tabela exames_laboratoriais ausente — sem exames.")
            return
        exames = [
            ("Hemograma completo", -40, -39, "Hemoglobina 12,1 g/dL",
             12.1, "g/dL", "12,0 a 16,0", "resultado_disponivel"),
            ("Glicemia de jejum", -40, -39, "88 mg/dL",
             88, "mg/dL", "70 a 99", "resultado_disponivel"),
            ("Exame de urina (EAS)", -40, -39, "Sem alterações",
             None, None, None, "resultado_disponivel"),
            ("TSH", -25, -24, "2,1 mUI/L",
             2.1, "mUI/L", "0,4 a 4,0", "resultado_disponivel"),
            ("Sorologia hepatite B", -25, -24, "Não reagente",
             None, None, None, "resultado_disponivel"),
            ("Ultrassonografia morfológica", 5, None, None,
             None, None, None, "solicitado"),
        ]
        for (tipo, d_sol, d_col, res_texto, res_num, unidade,
             referencia, status) in exames:
            solicitado = self.hoje + timedelta(days=d_sol)
            coletado = (self.hoje + timedelta(days=d_col)
                        if d_col is not None else None)
            existe = self.fetchone(
                "SELECT id_exame_laboratorial FROM exames_laboratoriais "
                "WHERE usuarios_id_usuario = ? AND tipo_exame = ? "
                "AND solicitado_em = ? LIMIT 1",
                (usuario_id, tipo, solicitado),
            )
            if existe:
                self.contar("exames_laboratoriais", inserido=False)
                continue
            cols = ["usuarios_id_usuario", "tipo_exame", "solicitado_em",
                    "coletado_em", "resultado_textual", "resultado_numerico",
                    "unidade", "referencia", "status"]
            vals = [usuario_id, tipo, solicitado, coletado, res_texto,
                    res_num, unidade, referencia, status]
            if ("dados_gestacao_id_dados_gestacao"
                    in self.colunas["exames_laboratoriais"]
                    and gestacao_id is not None):
                cols.insert(1, "dados_gestacao_id_dados_gestacao")
                vals.insert(1, gestacao_id)
            novo_id = self.inserir(
                f"INSERT INTO exames_laboratoriais ({', '.join(cols)}) "
                f"VALUES ({', '.join('?' for _ in cols)})",
                tuple(vals),
            )
            self.contar("exames_laboratoriais", inserido=True)
            if novo_id:
                self.registrar_manifesto("exames_laboratoriais", novo_id)

    def popular_medicoes(self, usuario_id, gestacao_id, semanas, quantidade):
        if not self.tem("medicoes_prenatais", "usuarios_id_usuario",
                        "registrado_em"):
            self.avisar(
                "tabela medicoes_prenatais ausente — gráficos de pressão "
                "e peso vão continuar vazios."
            )
            return
        for i in range(quantidade):
            dias_atras = (quantidade - 1 - i) * 5
            data = self.hoje - timedelta(days=dias_atras)
            semana = max(1, semanas - dias_atras // 7)
            registrado = datetime.combine(data, time(9, 30))
            origem = hashlib.md5(
                f"seed-medicao-{usuario_id}-{data.isoformat()}".encode()
            ).hexdigest()
            if self.tem("medicoes_prenatais", "id_origem_local"):
                existe = self.fetchone(
                    "SELECT id_medicao_prenatal FROM medicoes_prenatais "
                    "WHERE usuarios_id_usuario = ? AND id_origem_local = ? "
                    "LIMIT 1",
                    (usuario_id, origem),
                )
            else:
                existe = self.fetchone(
                    "SELECT id_medicao_prenatal FROM medicoes_prenatais "
                    "WHERE usuarios_id_usuario = ? AND registrado_em = ? "
                    "LIMIT 1",
                    (usuario_id, registrado),
                )
            if existe:
                self.contar("medicoes_prenatais", inserido=False)
                continue
            peso = round(60.0 + i * 0.4, 2)
            sis = 110 + (i % 4) * 2
            cols = ["usuarios_id_usuario", "registrado_em",
                    "semana_gestacional", "peso_kg", "pressao_sistolica",
                    "pressao_diastolica"]
            vals = [usuario_id, registrado, semana, peso, sis, sis - 40]
            if ("dados_gestacao_id_dados_gestacao"
                    in self.colunas["medicoes_prenatais"]
                    and gestacao_id is not None):
                cols.append("dados_gestacao_id_dados_gestacao")
                vals.append(gestacao_id)
            if "id_origem_local" in self.colunas["medicoes_prenatais"]:
                cols.append("id_origem_local")
                vals.append(origem)
            novo_id = self.inserir(
                f"INSERT INTO medicoes_prenatais ({', '.join(cols)}) "
                f"VALUES ({', '.join('?' for _ in cols)})",
                tuple(vals),
            )
            self.contar("medicoes_prenatais", inserido=True)
            if novo_id:
                self.registrar_manifesto("medicoes_prenatais", novo_id)

    def popular_fetal(self, gestacao_id, semanas, quantidade):
        if gestacao_id is None:
            self.avisar(
                "sem gestação (dados_gestacao) — acompanhamento fetal "
                "não pode ser criado (a tabela exige gestação)."
            )
            return
        if not self.tem("acompanhamentos_fetais",
                        "dados_gestacao_id_dados_gestacao", "registrado_em"):
            self.avisar(
                "tabela acompanhamentos_fetais ausente — sem dados fetais."
            )
            return
        for i in range(quantidade):
            dias_atras = (quantidade - 1 - i) * 7
            data = self.hoje - timedelta(days=dias_atras)
            semana = max(1, semanas - dias_atras // 7)
            registrado = datetime.combine(data, time(10, 0))
            existe = self.fetchone(
                "SELECT id_acompanhamento_fetal FROM acompanhamentos_fetais "
                "WHERE dados_gestacao_id_dados_gestacao = ? "
                "AND registrado_em = ? LIMIT 1",
                (gestacao_id, registrado),
            )
            if existe:
                self.contar("acompanhamentos_fetais", inserido=False)
                continue
            peso_g = round(150 * (1.35 ** i), 2)
            novo_id = self.inserir(
                "INSERT INTO acompanhamentos_fetais "
                "(dados_gestacao_id_dados_gestacao, indice_feto, "
                "registrado_em, bpm_fetal, peso_estimado_g, "
                "comprimento_estimado_cm, percentil_estimado, observacoes) "
                "VALUES (?, 1, ?, ?, ?, ?, ?, ?)",
                (gestacao_id, registrado, 140 + (i % 4) * 2, peso_g,
                 round(20 + i * 2.5, 2), 50 + i,
                 "Acompanhamento de rotina (demonstração)."),
            )
            self.contar("acompanhamentos_fetais", inserido=True)
            if novo_id:
                self.registrar_manifesto("acompanhamentos_fetais", novo_id)

    # --------------------------------------- tabelas demo (demo.sql)
    def popular_gestantes_demo(self):
        """Tabela gestantes do demo.sql (usada pelas views de indicadores)."""
        if "gestantes" not in self.tabelas:
            # O banco do app nem sempre tem as tabelas do demo.sql: cria
            # a tabela demo (só dados fictícios) para o gráfico de risco
            # dos Indicadores ter de onde ler. Se a criação falhar, o
            # seed continua sem ela — só o risco fica sem dados.
            if self.dry_run:
                self.avisar(
                    "tabela gestantes (demo.sql) não existe — seria "
                    "criada com as 88 gestantes."
                )
                return {}
            try:
                cursor = self.conn.execute(
                    "CREATE TABLE IF NOT EXISTS gestantes ("
                    "id_gestante INT AUTO_INCREMENT PRIMARY KEY, "
                    "nome VARCHAR(255) NOT NULL, idade INT, "
                    "telefone VARCHAR(30), semanas_gestacao INT, "
                    "risco VARCHAR(20), pressao_arterial VARCHAR(20), "
                    "peso_kg DECIMAL(5,2), observacoes TEXT, "
                    "id_profissional_responsavel INT NULL"
                    ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4"
                )
                cursor.close()
                self.tabelas.add("gestantes")
                self.colunas["gestantes"] = {
                    "id_gestante", "nome", "idade", "telefone",
                    "semanas_gestacao", "risco", "pressao_arterial",
                    "peso_kg", "observacoes",
                    "id_profissional_responsavel",
                }
            except Exception as erro:  # noqa: BLE001 - sem a tabela, segue
                self.avisar(
                    "não consegui criar a tabela gestantes (demo.sql): "
                    f"{erro} — o gráfico de risco vai ficar sem dados."
                )
                return {}
        if not self.tem("gestantes", "nome", "idade", "semanas_gestacao",
                        "risco"):
            self.avisar(
                "tabela gestantes (demo.sql) não existe — as views "
                "v_indicadores_prenatal_demo e v_orientacoes_"
                "personalizadas_demo vão continuar vazias."
            )
            return {}
        ids = {}
        prof_ids = {}
        if "profissionais" in self.tabelas:
            for linha in self.fetchall(
                "SELECT id_profissional, nome FROM profissionais"
            ):
                prof_ids[linha[1]] = linha[0]
        todas = [GESTANTE_DEMO] + OUTRAS_GESTANTES + GESTANTES_NOVAS
        for idx, g in enumerate(todas):
            linha = self.fetchone(
                "SELECT id_gestante FROM gestantes WHERE nome = ? LIMIT 1",
                (g["nome"],),
            )
            if linha:
                ids[g["nome"]] = linha[0]
                self.contar("gestantes", inserido=False)
                continue
            obs = (f"[DEMO-PRE-SEED-{idx + 1:03d}] "
                   "Pré-natal em dia, sem intercorrências.")
            prof = prof_ids.get("Dra. Mariana Costa")
            cols = ["nome", "idade", "telefone", "semanas_gestacao",
                    "risco", "pressao_arterial", "peso_kg", "observacoes"]
            vals = [g["nome"], g["idade"], g["telefone"], g["semanas"],
                    g["risco"], g["pressao"], g["peso_kg"], obs]
            if prof is not None and "id_profissional_responsavel" in self.colunas["gestantes"]:
                cols.append("id_profissional_responsavel")
                vals.append(prof)
            novo_id = self.inserir(
                f"INSERT INTO gestantes ({', '.join(cols)}) "
                f"VALUES ({', '.join('?' for _ in cols)})",
                tuple(vals),
            )
            self.contar("gestantes", inserido=True)
            if novo_id:
                ids[g["nome"]] = novo_id
                self.registrar_manifesto("gestantes", novo_id)
        return ids

    def popular_alertas_demo(self, gestantes_ids):
        if not self.tem("alertas", "id_gestante", "titulo", "descricao",
                        "prioridade"):
            return
        for nome, titulo, descricao, prioridade in [
            ("Daniela Souza", "Pressão arterial elevada",
             "Medição de 140/90 mmHg registrada no acompanhamento.",
             "Alta"),
            ("Beatriz Santos", "Monitoramento de pressão",
             "Pressão limítrofe (130/85 mmHg) — acompanhar evolução.",
             "Média"),
            ("Eduarda Pereira", "Exame morfológico próximo",
             "Confirmar preparo e horário da ultrassonografia.", "Baixa"),
        ]:
            gid = gestantes_ids.get(nome)
            if gid is None:
                continue
            existe = self.fetchone(
                "SELECT id_alerta FROM alertas WHERE id_gestante = ? "
                "AND titulo = ? LIMIT 1",
                (gid, titulo),
            )
            if existe:
                self.contar("alertas", inserido=False)
                continue
            novo_id = self.inserir(
                "INSERT INTO alertas (id_gestante, titulo, descricao, "
                "prioridade, criado_em, resolvido) "
                "VALUES (?, ?, ?, ?, ?, 0)",
                (gid, titulo, descricao, prioridade, self.hoje),
            )
            self.contar("alertas", inserido=True)
            if novo_id:
                self.registrar_manifesto("alertas", novo_id)

    def popular_alertas_clinicos(self, usuario_id, alertas=None):
        """Alertas clínicos (tabela alertas_clinicos) de uma gestante.

        Sem `alertas`, cria os dois da Ana Paula Silva (pressão alta
        e exame pendente). Para as demais, o volume passa 1 alerta
        por gestante, com tipo e gravidade variados, para a tela de
        Pacientes mostrar mais de uma paciente em alerta.
        """
        if not self.tem("alertas_clinicos", "id_gestante", "tipo_alerta",
                        "descricao"):
            return
        cols = self.colunas["alertas_clinicos"]
        if alertas is None:
            alertas = [
                ("pressao_alta",
                 "Pressão arterial elevada em acompanhamento.", "alta"),
                ("exame_pendente", "Exame morfológico próximo.", "baixa"),
            ]
        for tipo, descricao, gravidade in alertas:
            existe = self.fetchone(
                "SELECT id_alertas_clinicos FROM alertas_clinicos "
                "WHERE id_gestante = ? AND tipo_alerta = ? LIMIT 1",
                (usuario_id, tipo),
            )
            if existe:
                self.contar("alertas_clinicos", inserido=False)
                continue
            c = ["id_gestante", "tipo_alerta", "descricao"]
            v = [usuario_id, tipo, descricao]
            if "gravidade" in cols:
                c.append("gravidade")
                v.append(gravidade)
            if "data_hora" in cols:
                c.append("data_hora")
                v.append(datetime.combine(self.hoje, time(9, 0)))
            if "resolvido" in cols:
                c.append("resolvido")
                v.append("nao")
            novo_id = self.inserir(
                f"INSERT INTO alertas_clinicos ({', '.join(c)}) "
                f"VALUES ({', '.join('?' for _ in c)})",
                tuple(v),
            )
            self.contar("alertas_clinicos", inserido=True)
            if novo_id:
                self.registrar_manifesto("alertas_clinicos", novo_id)

    def popular_conteudos(self):
        if self.tem("conteudos_educativos", "titulo", "resumo"):
            for trimestre, titulo, resumo, fonte in [
                (1, "Primeiros cuidados na gestação",
                 "O que esperar nas primeiras semanas e quando procurar "
                 "a equipe de pré-natal.", "Ministério da Saúde"),
                (2, "Alimentação na gestação",
                 "Prioridades alimentares, hidratação e o que evitar.",
                 "Ministério da Saúde"),
                (2, "Exercícios na gestação",
                 "Caminhada leve, hidroginástica e alongamentos, com "
                 "avaliação do pré-natalista.", "Ministério da Saúde"),
                (3, "Preparando o parto",
                 "Sinais de trabalho de parto e itens para a maternidade.",
                 "Ministério da Saúde"),
                (3, "Amamentação: primeiros dias",
                 "Pega correta, frequência das mamadas e sinais de alerta.",
                 "Ministério da Saúde"),
            ]:
                existe = self.fetchone(
                    "SELECT id_conteudo FROM conteudos_educativos "
                    "WHERE titulo = ? LIMIT 1",
                    (titulo,),
                )
                if existe:
                    self.contar("conteudos_educativos", inserido=False)
                    continue
                novo_id = self.inserir(
                    "INSERT INTO conteudos_educativos "
                    "(titulo, resumo, trimestre_alvo, fonte) "
                    "VALUES (?, ?, ?, ?)",
                    (titulo, resumo, trimestre, fonte),
                )
                self.contar("conteudos_educativos", inserido=True)
                if novo_id:
                    self.registrar_manifesto("conteudos_educativos", novo_id)
        else:
            self.avisar(
                "tabela conteudos_educativos ausente — sem conteúdos."
            )
        if self.tem("conteudos_educativos_demo", "codigo_conteudo",
                    "publico", "titulo", "orientacao", "fonte"):
            for codigo, publico, tri, risco, dmin, dmax, titulo, orientacao, fonte in [
                ("DEMO-CONT-GEST-2-BAIXO", "Gestação", 2, "Baixo", None, None,
                 "Alimentação no 2º trimestre",
                 "Priorize ferro e cálcio e mantenha a hidratação.",
                 "Ministério da Saúde"),
                ("DEMO-CONT-GEST-2-MEDIO", "Gestação", 2, "Médio", None, None,
                 "Pressão sob controle no 2º trimestre",
                 "Aferir a pressão duas vezes por semana e anotar.",
                 "Ministério da Saúde"),
                ("DEMO-CONT-GEST-3-ALTO", "Gestação", 3, "Alto", None, None,
                 "Sinais de alerta no 3º trimestre",
                 "Procure atendimento se houver dor de cabeça forte, "
                 "visão turva ou inchaço repentino.",
                 "Ministério da Saúde"),
                ("DEMO-CONT-POS-0007", "Pós-parto", None, None, 0, 7,
                 "Primeira semana pós-parto",
                 "Descanso, hidratação e apoio para amamentar.",
                 "Ministério da Saúde"),
                ("DEMO-CONT-BEBE-0007", "Bebê", None, None, 0, 7,
                 "Cuidados com o recém-nascido",
                 "Troca de fraldas, banho e sinais de alerta.",
                 "Ministério da Saúde"),
            ]:
                existe = self.fetchone(
                    "SELECT id_conteudo FROM conteudos_educativos_demo "
                    "WHERE codigo_conteudo = ? LIMIT 1",
                    (codigo,),
                )
                if existe:
                    self.contar("conteudos_educativos_demo", inserido=False)
                    continue
                novo_id = self.inserir(
                    "INSERT INTO conteudos_educativos_demo "
                    "(codigo_conteudo, publico, trimestre_alvo, risco_alvo, "
                    "dias_min, dias_max, titulo, orientacao, fonte) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (codigo, publico, tri, risco, dmin, dmax, titulo,
                     orientacao, fonte),
                )
                self.contar("conteudos_educativos_demo", inserido=True)
                if novo_id:
                    self.registrar_manifesto(
                        "conteudos_educativos_demo", novo_id
                    )
        if self.tem("recursos_organizacoes_demo", "codigo_recurso",
                    "organizacao", "publico", "finalidade", "contato",
                    "fonte"):
            for codigo, org, publico, finalidade, contato, fonte in [
                ("REDE-UBS-SEED", "UBS Central Materno-Infantil", "Gestação",
                 "Atendimento pré-natal de rotina.",
                 "Av. Brasil, 450 - Centro — (11) 3321-1001",
                 "Secretaria Municipal de Saúde"),
                ("REDE-SAMU-SEED", "SAMU 192", "Todos",
                 "Atendimento móvel de urgência.",
                 "Telefone 192; usar em emergência.",
                 "Ministério da Saúde — SAMU 192"),
                ("REDE-CRAS-SEED", "CRAS do município", "Todos",
                 "Serviços socioassistenciais e apoio a famílias.",
                 "Consultar endereço na Secretaria Municipal de "
                 "Assistência Social.",
                 "Ministério do Desenvolvimento e Assistência Social"),
            ]:
                existe = self.fetchone(
                    "SELECT id_recurso FROM recursos_organizacoes_demo "
                    "WHERE codigo_recurso = ? LIMIT 1",
                    (codigo,),
                )
                if existe:
                    self.contar("recursos_organizacoes_demo", inserido=False)
                    continue
                novo_id = self.inserir(
                    "INSERT INTO recursos_organizacoes_demo "
                    "(codigo_recurso, organizacao, publico, finalidade, "
                    "contato, fonte) VALUES (?, ?, ?, ?, ?, ?)",
                    (codigo, org, publico, finalidade, contato, fonte),
                )
                self.contar("recursos_organizacoes_demo", inserido=True)
                if novo_id:
                    self.registrar_manifesto(
                        "recursos_organizacoes_demo", novo_id
                    )

    def popular_pos_parto(self):
        if not self.tem("pacientes_pos_parto_demo", "codigo_demo", "nome",
                        "data_parto"):
            self.avisar(
                "tabela pacientes_pos_parto_demo ausente — sem pós-parto."
            )
            return
        maes = {}
        for codigo, nome, idade, dias_parto, risco in [
            ("DEMO-MAE-SEED-01", "Fernanda Lima", 28, 20, "Baixo"),
            ("DEMO-MAE-SEED-02", "Juliana Alves", 33, 45, "Médio"),
        ]:
            linha = self.fetchone(
                "SELECT id_mae FROM pacientes_pos_parto_demo "
                "WHERE codigo_demo = ? LIMIT 1",
                (codigo,),
            )
            if linha:
                maes[codigo] = linha[0]
                self.contar("pacientes_pos_parto_demo", inserido=False)
                continue
            novo_id = self.inserir(
                "INSERT INTO pacientes_pos_parto_demo "
                "(codigo_demo, nome, idade, telefone, data_parto, "
                "risco_acompanhamento, observacoes) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (codigo, nome, idade, "(11) 98765-1200",
                 self.hoje - timedelta(days=dias_parto), risco,
                 "Acompanhamento pós-parto de demonstração."),
            )
            self.contar("pacientes_pos_parto_demo", inserido=True)
            if novo_id:
                maes[codigo] = novo_id
                self.registrar_manifesto("pacientes_pos_parto_demo", novo_id)
        if not self.tem("bebes_demo", "codigo_demo", "id_mae",
                        "data_nascimento"):
            return
        bebes = {}
        for codigo, mae_codigo, nome_ref, sexo, peso, semanas_nasc, alim in [
            ("DEMO-BEBE-SEED-01", "DEMO-MAE-SEED-01", "Bebê de Fernanda",
             "Feminino", 3.20, 39, "Aleitamento materno exclusivo"),
            ("DEMO-BEBE-SEED-02", "DEMO-MAE-SEED-02", "Bebê de Juliana",
             "Masculino", 3.55, 38, "Aleitamento materno exclusivo"),
        ]:
            mae_id = maes.get(mae_codigo)
            if mae_id is None:
                continue
            linha = self.fetchone(
                "SELECT id_bebe FROM bebes_demo WHERE codigo_demo = ? "
                "LIMIT 1",
                (codigo,),
            )
            if linha:
                bebes[codigo] = linha[0]
                self.contar("bebes_demo", inserido=False)
                continue
            dias = 20 if codigo.endswith("01") else 45
            novo_id = self.inserir(
                "INSERT INTO bebes_demo "
                "(codigo_demo, id_mae, nome_referencia, data_nascimento, "
                "sexo, peso_nascimento_kg, semanas_gestacao_nascimento, "
                "alimentacao_declarada) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (codigo, mae_id, nome_ref,
                 self.hoje - timedelta(days=dias), sexo, peso,
                 semanas_nasc, alim),
            )
            self.contar("bebes_demo", inserido=True)
            if novo_id:
                bebes[codigo] = novo_id
                self.registrar_manifesto("bebes_demo", novo_id)
        if self.tem("alertas_neonatais_demo", "codigo_demo", "id_bebe",
                    "titulo", "descricao", "prioridade"):
            for codigo, bebe_codigo, titulo, descricao, prioridade, resolvido in [
                ("DEMO-ALERTA-NEO-SEED-01", "DEMO-BEBE-SEED-01",
                 "Icterícia leve", "Acompanhar coloração da pele.",
                 "Baixa", 0),
                ("DEMO-ALERTA-NEO-SEED-02", "DEMO-BEBE-SEED-02",
                 "Consulta de retorno", "Retorno pediátrico agendado.",
                 "Baixa", 1),
            ]:
                bebe_id = bebes.get(bebe_codigo)
                if bebe_id is None:
                    continue
                existe = self.fetchone(
                    "SELECT id_alerta FROM alertas_neonatais_demo "
                    "WHERE codigo_demo = ? LIMIT 1",
                    (codigo,),
                )
                if existe:
                    self.contar("alertas_neonatais_demo", inserido=False)
                    continue
                novo_id = self.inserir(
                    "INSERT INTO alertas_neonatais_demo "
                    "(codigo_demo, id_bebe, titulo, descricao, prioridade, "
                    "criado_em, resolvido) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (codigo, bebe_id, titulo, descricao, prioridade,
                     self.hoje, resolvido),
                )
                self.contar("alertas_neonatais_demo", inserido=True)
                if novo_id:
                    self.registrar_manifesto(
                        "alertas_neonatais_demo", novo_id
                    )

    # ------------------------------------------------------ orquestração
    def popular(self):
        self.conectar()
        try:
            self.introspectar()
            if "usuarios" not in self.tabelas:
                print(
                    "ERRO: tabela usuarios não existe neste banco. Rode "
                    "primeiro as migrations do projeto (ou o cadastro, que "
                    "cria a tabela) e tente de novo."
                )
                sys.exit(2)
            self.garantir_lote()

            mapa_sintomas = self.popular_sintomas()

            # Profissionais primeiro: as consultas e orientações dependem
            # do vínculo gestante <-> profissional.
            prof_ids = {}
            for prof in PROFISSIONAIS_DEMO:
                prof_ids[prof["nome"]] = self.garantir_usuario(
                    prof, "profissional"
                )
            mariana_id = prof_ids["Dra. Mariana Costa"]

            locais_reais, locais_demo = self.popular_locais()
            self.popular_profissionais_demo(locais_demo)

            # Tabela gestantes do demo.sql, antes do diário: no formato
            # demo do diário, os registros usam o id_gestante daqui.
            gestantes_ids = self.popular_gestantes_demo()

            # Gestante demo principal + gestação + dados clínicos.
            ana_id = self.garantir_usuario(GESTANTE_DEMO, "gestante")
            ana_gestacao = self.garantir_gestacao(
                ana_id, GESTANTE_DEMO["semanas"]
            )
            self.popular_sinais_vitais(
                ana_id, GESTANTE_DEMO["semanas"], 12
            )
            self.popular_diario(
                ana_id, gestantes_ids.get("Ana Paula Silva"),
                GESTANTE_DEMO["semanas"], mapa_sintomas
            )
            self.popular_tarefas(ana_id)
            self.popular_consultas(
                ana_id, mariana_id, ana_gestacao, locais_reais
            )
            self.popular_orientacoes(ana_id, mariana_id)
            self.popular_exames(ana_id, ana_gestacao)
            self.popular_medicoes(
                ana_id, ana_gestacao, GESTANTE_DEMO["semanas"], 12
            )
            self.popular_fetal(
                ana_gestacao, GESTANTE_DEMO["semanas"], 7
            )
            self.popular_alertas_clinicos(ana_id)

            # Outras gestantes: volume menor, para o painel profissional.
            for g in OUTRAS_GESTANTES:
                uid = self.garantir_usuario(g, "gestante")
                gestacao = self.garantir_gestacao(uid, g["semanas"])
                self.popular_sinais_vitais(uid, g["semanas"], 3)
                self.popular_diario(
                    uid, gestantes_ids.get(g["nome"]),
                    g["semanas"], mapa_sintomas
                )
                self.popular_tarefas(uid)
                self.popular_consultas(
                    uid, mariana_id, gestacao, locais_reais
                )
                self.popular_orientacoes(uid, mariana_id)
                self.popular_exames(uid, gestacao)
                self.popular_medicoes(uid, gestacao, g["semanas"], 4)
                self.popular_fetal(gestacao, g["semanas"], 3)

            # Volume maior (pedido do colega): mais 83 gestantes demo,
            # para o Painel Coletivo e os Indicadores mostrarem 88 no
            # total. Diário curto (8 registros) para o seed continuar
            # rápido; o resto segue o mesmo volume das outras 4. Todas
            # vinculadas à Dra. Mariana por consulta (vínculo criado
            # em popular_consultas, como nas demais).
            for indice, g in enumerate(GESTANTES_NOVAS):
                uid = self.garantir_usuario(g, "gestante")
                gestacao = self.garantir_gestacao(uid, g["semanas"])
                self.popular_sinais_vitais(uid, g["semanas"], 3)
                self.popular_diario(
                    uid, gestantes_ids.get(g["nome"]),
                    g["semanas"], mapa_sintomas, quantidade=8,
                    indice_volume=indice,
                )
                self.popular_tarefas(uid)
                self.popular_consultas(
                    uid, mariana_id, gestacao, locais_reais,
                    consulta_hoje=(indice < 12),
                )
                # Alertas clínicos variados: 5 gestantes do volume
                # ganham 1 alerta cada (a Ana já tem os dela), para a
                # tela de Pacientes mostrar 6 em alerta, com Alta,
                # Média e Baixa. Os índices são fixos, para o seed
                # continuar determinístico.
                alertas_volume = {
                    0: [("pressao_alta",
                         "Pressão arterial elevada em acompanhamento.",
                         "alta")],
                    10: [("exame_pendente",
                          "Exame de sangue pendente de resultado.",
                          "media")],
                    20: [("pressao_alta",
                          "Pressão limítrofe (130/85 mmHg) — acompanhar "
                          "evolução.", "media")],
                    30: [("exame_pendente",
                          "Exame morfológico próximo.", "baixa")],
                    40: [("pressao_alta",
                          "Pressão arterial elevada em acompanhamento.",
                          "alta")],
                }
                if indice in alertas_volume:
                    self.popular_alertas_clinicos(
                        uid, alertas_volume[indice]
                    )
                self.popular_orientacoes(uid, mariana_id)
                self.popular_exames(uid, gestacao)
                self.popular_medicoes(uid, gestacao, g["semanas"], 4)
                self.popular_fetal(gestacao, g["semanas"], 3)

            # Tabelas do demo.sql (views de indicadores dependem delas).
            self.popular_alertas_demo(gestantes_ids)
            if "consultas" in self.tabelas and self.tem(
                "consultas", "id_gestante", "id_profissional", "id_local",
                "data_consulta", "horario", "status"
            ):
                prof_demo = self.fetchall(
                    "SELECT id_profissional FROM profissionais "
                    "ORDER BY id_profissional LIMIT 1"
                )
                locais_demo_ids = list(
                    self.fetchall(
                        "SELECT id_local FROM locais_atendimento "
                        "ORDER BY id_local LIMIT 1"
                    )
                )
                for nome, gid in gestantes_ids.items():
                    self.popular_consultas_demo(
                        gid,
                        prof_demo[0][0] if prof_demo else None,
                        locais_demo_ids[0][0] if locais_demo_ids else None,
                    )
            self.popular_conteudos()
            self.popular_pos_parto()

            if not self.dry_run:
                self.conn.commit()
            self.resumo()
        finally:
            if self.conn is not None:
                self.conn.close()

    def resumo(self):
        print()
        print("=" * 64)
        print("RESUMO DO SEED (dry-run)" if self.dry_run
              else "RESUMO DO SEED — dados fictícios de demonstração")
        print("=" * 64)
        if self.lote_id:
            print(f"Lote demo: {self.lote_id}")
        total_novo = 0
        for tabela in sorted(self.contagem):
            c = self.contagem[tabela]
            total_novo += c["inserido"]
            print(f"  {tabela}: {c['inserido']} inseridos, "
                  f"{c['existente']} já existiam")
        print(f"  TOTAL inserido nesta execução: {total_novo}")
        print()
        print("Login demo (só demonstração — senha demo123):")
        print("  Gestante:     demo@farmarbaby.local")
        print("  Profissional: mariana.costa@farmarbaby.local")
        print()
        print("Depois de rodar, entre no app com a gestante demo e veja:")
        print("  - Minha Evolução: gráfico de sono e de sintomas")
        print("  - Diário Gestacional: 14 registros com sono/humor/sintomas")
        print("  - Checklist e Orientações: tarefas e orientações")
        print("  - Monitoramento: sinais vitais (FC, pressão, SpO2, temp.)")
        print("  - Caderneta / Consultas: consultas agendadas")
        print("  - Profissional: pacientes, consultas e alertas")
        print()
        print("ATENÇÃO: as telas novas de telas_novas.py mostram dados")
        print("demo fixos no código e ainda não leem o banco — popular o")
        print("banco enche as telas JÁ EXISTENTES, não as novas, com duas")
        print("exceções: Orientações Personalizadas (recomendação e lista")
        print("de orientações leem o banco) e Indicadores e Análises")
        print("(trimestre, risco, consultas e alertas leem o banco).")
        if self.avisos:
            print()
            print(f"Avisos ({len(self.avisos)}):")
            for aviso in self.avisos:
                print(f"  - {aviso}")
        print("=" * 64)

    # ------------------------------------------------------------ limpar
    def _apagar(self, tabela, condicao, params, rotulo, simular, previa):
        """Apaga linhas de uma tabela (ou só as conta, em simulação).

        `condicao` é o trecho SQL depois de WHERE (sem a palavra
        WHERE), com placeholders "?". Em simulação executa
        SELECT COUNT(*) com a mesma condição e anota (rotulo, qtd)
        em `previa`; fora dela executa o DELETE e retorna quantas
        linhas foram apagadas. Erro numa tabela vira aviso e o
        --limpar continua nas demais — nunca morre no primeiro erro.
        """
        if tabela not in self.tabelas:
            return 0
        try:
            if simular:
                linha = self.fetchone(
                    f"SELECT COUNT(*) FROM `{tabela}` WHERE {condicao}",
                    params,
                )
                qtd = int(linha[0]) if linha else 0
                if qtd:
                    previa.append((rotulo, qtd))
                return qtd
            cursor = self.conn.execute(
                f"DELETE FROM `{tabela}` WHERE {condicao}", params
            )
            qtd = cursor.rowcount or 0
            cursor.close()
            return qtd
        except Exception as erro:
            self.avisar(
                f"não consegui apagar {rotulo}: {erro} "
                "(os demais registros continuam sendo apagados)"
            )
            return 0

    def _previa_por_tabela(self, passos):
        """Em simulação, conta por tabela o que os passos apagariam.

        Junta as condições de todos os passos da mesma tabela com OR,
        para uma linha não ser contada duas vezes quando aparece no
        manifesto e na varredura por vínculo. Retorna (por_tabela,
        total), onde por_tabela é {tabela: qtd}.
        """
        agrupado = {}
        for tabela, condicao, params, _rotulo in passos:
            agrupado.setdefault(tabela, []).append((condicao, params))
        por_tabela = {}
        total = 0
        for tabela, conds in agrupado.items():
            if tabela not in self.tabelas:
                continue
            where = " OR ".join(f"({c})" for c, _ in conds)
            params = tuple(p for _, ps in conds for p in ps)
            try:
                linha = self.fetchone(
                    f"SELECT COUNT(*) FROM `{tabela}` WHERE {where}",
                    params,
                )
                qtd = int(linha[0]) if linha else 0
            except Exception as erro:
                self.avisar(
                    f"não consegui contar {tabela} na simulação: {erro}"
                )
                qtd = 0
            if qtd:
                por_tabela[tabela] = qtd
                total += qtd
        return por_tabela, total

    def limpar(self, confirmar, simular=False):
        self.conectar()
        try:
            self.introspectar()
            if "demo_lotes" not in self.tabelas:
                print("ERRO: tabela demo_lotes não existe — não há lote "
                      "para limpar.")
                sys.exit(2)
            lotes = self.fetchall(
                "SELECT id_lote_demo, status FROM demo_lotes "
                "WHERE generator_version = ? "
                "AND status IN ('planned', 'generating', 'active')",
                (GENERATOR_VERSION,),
            )
            if not lotes:
                print("Nenhum lote ativo deste seed para limpar.")
                return
            if simular:
                print("Lotes na SIMULAÇÃO (nada será apagado):")
            else:
                print("Lotes que serão limpos:")
            for lote_id, status in lotes:
                print(f"  {lote_id} ({status})")
            if simular:
                print("SIMULAÇÃO — nenhum DELETE/UPDATE será executado.")
            elif not confirmar:
                resposta = input(
                    "Apagar SOMENTE os registros desses lotes? "
                    "Digite SIM para confirmar: "
                ).strip()
                if resposta != "SIM":
                    print("Limpeza cancelada.")
                    return
            total_apagado = 0
            previa = []
            for lote_id, _status in lotes:
                linhas = self.fetchall(
                    "SELECT tipo_registro, chave_primaria "
                    "FROM demo_lote_registros WHERE id_lote_demo = ?",
                    (lote_id,),
                )
                por_tabela = {}
                for tipo, chave in linhas:
                    por_tabela.setdefault(tipo, []).append(chave)

                def _chaves(tabela):
                    return [str(c) for c in por_tabela.get(tabela, [])]

                def _ph(valores):
                    return ", ".join("?" for _ in valores)

                usuarios = _chaves("usuarios")
                gestantes = _chaves("gestantes")
                conteudos = _chaves("conteudos_educativos")
                diarios = _chaves("diario_gestacional")
                gestacoes = _chaves("dados_gestacao")
                bebes = _chaves("bebes_demo")
                maes = _chaves("pacientes_pos_parto_demo")

                # -- PASSO 1: filhos por vínculo (não só pelo manifesto).
                # O manifesto só tem o que ESTA versão do seed registrou
                # quando criou a linha. Orientações criadas no app pela
                # profissional demo, feedbacks de conteúdos demo e
                # registros de uma versão anterior do seed não estão
                # nele — e travam a exclusão dos pais (erro 1451). A
                # varredura apaga só o que aponta para pais demo. Para
                # os filhos de usuários, o vínculo é o e-mail demo
                # (SQL_USUARIOS_DEMO), não a lista do manifesto — e só
                # pelo lado da GESTANTE: orientação/consulta de uma
                # gestante real atendida pela profissional demo é dado
                # real e fica; nesse caso o usuário demo fica para trás
                # com um aviso, em vez de apagar dado real.
                passos = []
                tem_usuarios = "usuarios" in self.tabelas
                if diarios and self.tem("registro_sintomas", "id_diario"):
                    passos.append((
                        "registro_sintomas",
                        f"id_diario IN ({_ph(diarios)})",
                        tuple(int(x) for x in diarios),
                        "registro_sintomas (do manifesto)",
                    ))
                if (tem_usuarios
                        and self.tem("registro_sintomas", "id_diario")
                        and self.tem("diario_gestacional", "id_diario",
                                      "id_usuario")):
                    passos.append((
                        "registro_sintomas",
                        "id_diario IN (SELECT id_diario FROM "
                        "diario_gestacional WHERE id_usuario IN "
                        f"({SQL_USUARIOS_DEMO}))",
                        (),
                        "registro_sintomas (diários de usuários demo)",
                    ))
                if (gestantes and self.tem("registro_sintomas", "id_diario")
                        and self.tem("diario_gestacional", "id_diario",
                                      "id_gestante")):
                    passos.append((
                        "registro_sintomas",
                        "id_diario IN (SELECT id_diario FROM "
                        "diario_gestacional WHERE id_gestante IN "
                        f"({_ph(gestantes)}))",
                        tuple(gestantes),
                        "registro_sintomas (diários de gestantes demo)",
                    ))
                if (conteudos
                        and self.tem("feedback_conteudos", "id_conteudo")):
                    passos.append((
                        "feedback_conteudos",
                        f"id_conteudo IN ({_ph(conteudos)})",
                        tuple(conteudos),
                        "feedback_conteudos (de conteúdos demo)",
                    ))
                if tem_usuarios and self.tem(
                        "orientacoes_profissionais", "id_gestante"):
                    passos.append((
                        "orientacoes_profissionais",
                        "id_gestante IN "
                        f"({SQL_USUARIOS_DEMO})",
                        (),
                        "orientacoes_profissionais (de gestantes demo)",
                    ))
                if bebes and self.tem("alertas_neonatais_demo", "id_bebe"):
                    passos.append((
                        "alertas_neonatais_demo",
                        f"id_bebe IN ({_ph(bebes)})",
                        tuple(bebes),
                        "alertas_neonatais_demo (de bebês demo)",
                    ))
                if maes and self.tem("bebes_demo", "id_mae"):
                    passos.append((
                        "bebes_demo",
                        f"id_mae IN ({_ph(maes)})",
                        tuple(maes),
                        "bebes_demo (de mães demo)",
                    ))
                if gestantes and self.tem("alertas", "id_gestante"):
                    passos.append((
                        "alertas",
                        f"id_gestante IN ({_ph(gestantes)})",
                        tuple(gestantes),
                        "alertas (de gestantes demo)",
                    ))
                if tem_usuarios and self.tem("consultas",
                                             "usuarios_id_gestante"):
                    passos.append((
                        "consultas",
                        "usuarios_id_gestante IN "
                        f"({SQL_USUARIOS_DEMO})",
                        (),
                        "consultas (de gestantes demo)",
                    ))
                if gestantes and self.tem("consultas", "id_gestante"):
                    passos.append((
                        "consultas",
                        f"id_gestante IN ({_ph(gestantes)})",
                        tuple(gestantes),
                        "consultas (de gestantes demo)",
                    ))
                if gestacoes and self.tem(
                        "acompanhamentos_fetais",
                        "dados_gestacao_id_dados_gestacao"):
                    passos.append((
                        "acompanhamentos_fetais",
                        "dados_gestacao_id_dados_gestacao IN "
                        f"({_ph(gestacoes)})",
                        tuple(gestacoes),
                        "acompanhamentos_fetais (de gestações demo)",
                    ))
                for tabela, coluna in (
                        ("exames_laboratoriais", "usuarios_id_usuario"),
                        ("medicoes_prenatais", "usuarios_id_usuario"),
                        ("sinais_vitais", "usuarios_id_usuario")):
                    if tem_usuarios and self.tem(tabela, coluna):
                        passos.append((
                            tabela,
                            f"{coluna} IN ({SQL_USUARIOS_DEMO})",
                            (),
                            f"{tabela} (de usuários demo)",
                        ))
                for tabela in ("exames_laboratoriais",
                               "medicoes_prenatais"):
                    if gestacoes and self.tem(
                            tabela, "dados_gestacao_id_dados_gestacao"):
                        passos.append((
                            tabela,
                            "dados_gestacao_id_dados_gestacao IN "
                            f"({_ph(gestacoes)})",
                            tuple(gestacoes),
                            f"{tabela} (de gestações demo)",
                        ))
                if tem_usuarios and self.tem("diario_gestacional",
                                             "id_usuario"):
                    passos.append((
                        "diario_gestacional",
                        f"id_usuario IN ({SQL_USUARIOS_DEMO})",
                        (),
                        "diario_gestacional (de usuários demo)",
                    ))
                if gestantes and self.tem("diario_gestacional",
                                          "id_gestante"):
                    passos.append((
                        "diario_gestacional",
                        f"id_gestante IN ({_ph(gestantes)})",
                        tuple(gestantes),
                        "diario_gestacional (de gestantes demo)",
                    ))
                if tem_usuarios and self.tem("tarefas_gestante",
                                             "id_usuario"):
                    passos.append((
                        "tarefas_gestante",
                        f"id_usuario IN ({SQL_USUARIOS_DEMO})",
                        (),
                        "tarefas_gestante (de usuários demo)",
                    ))
                if tem_usuarios and self.tem("alertas_clinicos",
                                             "id_gestante"):
                    passos.append((
                        "alertas_clinicos",
                        f"id_gestante IN ({SQL_USUARIOS_DEMO})",
                        (),
                        "alertas_clinicos (de usuários demo)",
                    ))
                if tem_usuarios and self.tem("dados_gestacao",
                                             "usuarios_id_usuario"):
                    passos.append((
                        "dados_gestacao",
                        f"usuarios_id_usuario IN ({SQL_USUARIOS_DEMO})",
                        (),
                        "dados_gestacao (de usuários demo)",
                    ))

                # -- PASSO 2: o resto do manifesto, por chave primária
                # (filhos antes dos pais). É a rede de segurança para
                # linhas que a varredura por vínculo não alcança
                # (tabelas sem chave para o pai demo, como sintomas,
                # locais e conteúdos).
                for tabela in ORDEM_LIMPEZA:
                    if tabela in ("registro_sintomas", "usuarios"):
                        continue
                    chaves = por_tabela.get(tabela, [])
                    if not chaves or tabela not in self.tabelas:
                        continue
                    pk = PK_POR_TABELA.get(tabela)
                    if pk is None or pk not in self.colunas.get(
                            tabela, set()):
                        self.avisar(
                            f"não consegui apagar {tabela}: chave "
                            f"primária {pk!r} não existe na tabela "
                            "(os demais registros continuam sendo "
                            "apagados)"
                        )
                        continue
                    # diario no formato demo.sql usa id_registro como PK.
                    if (tabela == "diario_gestacional"
                            and "id_diario" not in self.colunas[tabela]):
                        pk = "id_registro"
                    if tabela == "consultas" and pk not in self.colunas[tabela]:
                        pk = "id_consulta"
                    passos.append((
                        tabela,
                        f"`{pk}` IN ({_ph(chaves)})",
                        tuple(chaves),
                        f"{tabela} (do manifesto)",
                    ))

                # -- PASSO 3: usuários demo por último (FKs já removidas).
                for chave in por_tabela.get("usuarios", []):
                    passos.append((
                        "usuarios",
                        "id_usuario = ? "
                        "AND LOWER(email) LIKE '%@farmarbaby.local'",
                        (chave,),
                        "usuarios (demo)",
                    ))

                if simular:
                    por_tabela_previa, total_lote = \
                        self._previa_por_tabela(passos)
                    for tabela in sorted(por_tabela_previa):
                        previa.append((tabela, por_tabela_previa[tabela]))
                    total_apagado += total_lote
                    if "demo_lote_registros" in self.tabelas:
                        qtd = self._apagar(
                            "demo_lote_registros",
                            "id_lote_demo = ?", (lote_id,),
                            "demo_lote_registros (manifesto do lote)",
                            True, previa,
                        )
                        total_apagado += qtd
                    print(f"  Lote {lote_id}: o manifesto seria apagado e "
                          "o lote marcado como 'cleaned'.")
                    continue

                for tabela, condicao, params, rotulo in passos:
                    total_apagado += self._apagar(
                        tabela, condicao, params, rotulo, False, previa
                    )
                # Manifesto e lote por último (só apaga o rastreio; se
                # falhar, avisa e segue — os dados já foram apagados).
                total_apagado += self._apagar(
                    "demo_lote_registros",
                    "id_lote_demo = ?", (lote_id,),
                    "demo_lote_registros (manifesto do lote)",
                    False, previa,
                )
                try:
                    self.conn.execute(
                        "UPDATE demo_lotes SET status = 'cleaned', "
                        "completed_at = NOW() WHERE id_lote_demo = ?",
                        (lote_id,),
                    ).close()
                except Exception as erro:
                    self.avisar(
                        f"não consegui marcar o lote {lote_id} como "
                        f"'cleaned': {erro}"
                    )
            self.conn.commit()
            if simular:
                print("SIMULAÇÃO — seriam apagados "
                      f"{total_apagado} registros (só do lote demo "
                      "deste seed):")
                for tabela, qtd in sorted(previa):
                    print(f"  {tabela}: {qtd}")
                print("Nada foi apagado. Para apagar de verdade, rode "
                      "sem --sim (ele pergunta SIM) ou com --force.")
            else:
                print(f"Limpeza concluída: {total_apagado} registros "
                      "apagados (só do lote demo deste seed).")
        finally:
            if self.conn is not None:
                self.conn.close()


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Popula o banco do Farmar Baby com dados fictícios "
                    "de demonstração (idempotente; não apaga dados reais)."
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="só mostra o que seria feito, sem gravar nada",
    )
    parser.add_argument(
        "--limpar", action="store_true",
        help="apaga SOMENTE os registros criados por este seed "
             "(manifesto do lote demo)",
    )
    parser.add_argument(
        "--sim", action="store_true",
        help="com --limpar, SIMULAÇÃO: só mostra o que seria apagado, "
             "sem apagar nada",
    )
    parser.add_argument(
        "--force", action="store_true",
        help="com --limpar, confirma sem perguntar",
    )
    args = parser.parse_args(argv)
    seed = Seed(dry_run=args.dry_run)
    if args.limpar:
        seed.limpar(confirmar=args.force,
                    simular=args.sim or args.dry_run)
    else:
        seed.popular()
    return 0


if __name__ == "__main__":
    sys.exit(main())
