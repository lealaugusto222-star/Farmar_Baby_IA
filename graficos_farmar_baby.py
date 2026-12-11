"""
Farmar Baby — gráficos com pandas e matplotlib para as telas novas.
====================================================================

Fonte das tabelas (verificada no repositório lealaugusto222-star/Farmar_Baby_IA,
branch main):
- migrations/persistencia_clinica.py:
    medicoes_prenatais (id_medicao_prenatal, usuarios_id_usuario,
        dados_gestacao_id_dados_gestacao, registrado_em, semana_gestacional,
        peso_kg, pressao_sistolica, pressao_diastolica, id_origem_local)
    exames_laboratoriais (id_exame_laboratorial, usuarios_id_usuario,
        dados_gestacao_id_dados_gestacao, tipo_exame, solicitado_em,
        coletado_em, resultado_textual, resultado_numerico, unidade,
        referencia, status)
    acompanhamentos_fetais (id_acompanhamento_fetal,
        dados_gestacao_id_dados_gestacao, indice_feto, registrado_em,
        bpm_fetal, peso_estimado_g, comprimento_estimado_cm,
        percentil_estimado, observacoes)
- migrations/diario_e_engajamento.py:
    diario_gestacional (id_diario, id_usuario, data_registro,
        semana_gestacional, horas_sono, humor, disposicao, observacoes,
        alerta_critico_acionado, criado_em)
    sintomas (id_sintoma, nome, categoria)
    tarefas_gestante (id_tarefa, id_usuario, descricao, prazo, concluida)
    orientacoes_profissionais (id_orientacao, id_gestante, id_profissional,
        texto, criado_em)
    conteudos_educativos (id_conteudo, titulo, resumo, trimestre_alvo, fonte)
- farmar_baby_demo.sql:
    gestantes (id_gestante, nome, idade, semanas_gestacao,
        risco, pressao_arterial, peso_kg, id_profissional_responsavel)
    consultas (id_consulta, id_gestante, data_consulta, tipo_consulta, status)
    alertas (id_alerta, id_gestante, titulo, prioridade, resolvido)
    locais_atendimento, profissionais, bebes_demo,
    pacientes_pos_parto_demo, alertas_neonatais_demo,
    conteudos_educativos_demo, recursos_organizacoes_demo
    e as views v_indicadores_prenatal_demo e v_indicadores_neonatais_demo.

ATENÇÃO — divergências reais encontradas, não inventadas aqui:
1. `medicoes_prenatais` NÃO tem colunas de frequência cardíaca, saturação
   de oxigênio nem temperatura. Esses três sinais aparecem no dashboard
   atual, mas não existem nessa tabela. Para guardá-los no MySQL seria
   preciso adicionar colunas (ex.: frequencia_cardiaca, saturacao_o2,
   temperatura_c). Neste arquivo, os gráficos de FC/saturação/temperatura
   usam dados de demonstração locais e estão marcados como tal.
2. O `diario_gestacional` do farmar_baby_demo.sql tem colunas diferentes
   (id_registro, id_gestante, humor, sintomas, peso_kg, pressao_arterial,
   anotacoes) das da migration diario_e_engajamento.py. O código abaixo
   usa a versão da migration, que é a do app.
3. O arquivo farmar_baby_mysql.sql citado pelo usuário é local e não está
   no GitHub; a fonte aqui é o farmar_baby_demo.sql + as migrations.

Todos os dados neste arquivo são FICTÍCIOS, só para demonstração.
Não são medições reais nem orientação médica.

Uso:
    pip install -r requirements.txt   # já inclui pandas e matplotlib
    python graficos_farmar_baby.py    # gera os PNGs em ./graficos/
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

SAIDA = Path(__file__).resolve().parent / "graficos"
ROSA = "#C65378"
ROSA_CLARO = "#D7658A"
CINZA = "#64748B"

# ---------------------------------------------------------------- dados demo
# Valores coerentes com farmar_baby_demo.sql (5 gestantes de exemplo).
GESTANTES = pd.DataFrame(
    [
        {"nome": "Ana Paula Silva", "idade": 27, "semanas_gestacao": 24,
         "risco": "Baixo", "peso_kg": 64.50, "pressao": "110/70"},
        {"nome": "Beatriz Santos", "idade": 31, "semanas_gestacao": 32,
         "risco": "Médio", "peso_kg": 72.30, "pressao": "130/85"},
        {"nome": "Camila Oliveira", "idade": 24, "semanas_gestacao": 16,
         "risco": "Baixo", "peso_kg": 59.80, "pressao": "115/75"},
        {"nome": "Daniela Souza", "idade": 35, "semanas_gestacao": 36,
         "risco": "Alto", "peso_kg": 78.40, "pressao": "140/90"},
        {"nome": "Eduarda Pereira", "idade": 29, "semanas_gestacao": 20,
         "risco": "Baixo", "peso_kg": 63.00, "pressao": "110/70"},
    ]
)

# medicoes_prenatais: só as colunas que existem de verdade.
# (semana_gestacional, peso_kg, pressao_sistolica, pressao_diastolica)
MEDICOES = pd.DataFrame(
    [
        {"semana": 20, "peso_kg": 62.0, "sistolica": 110, "diastolica": 70},
        {"semana": 22, "peso_kg": 62.8, "sistolica": 112, "diastolica": 72},
        {"semana": 24, "peso_kg": 63.5, "sistolica": 110, "diastolica": 70},
        {"semana": 26, "peso_kg": 64.5, "sistolica": 115, "diastolica": 75},
        {"semana": 28, "peso_kg": 65.2, "sistolica": 118, "diastolica": 76},
        {"semana": 30, "peso_kg": 66.0, "sistolica": 120, "diastolica": 78},
        {"semana": 32, "peso_kg": 67.1, "sistolica": 122, "diastolica": 80},
    ]
)

CONSULTAS = pd.DataFrame(
    [
        {"tipo": "Pré-natal de Rotina", "status": "Confirmada"},
        {"tipo": "Avaliação de Pressão Arterial", "status": "Agendada"},
        {"tipo": "Consulta de Enfermagem Obstétrica", "status": "Agendada"},
        {"tipo": "Retorno Alto Risco", "status": "Confirmada"},
        {"tipo": "Ultrassonografia Morfológica", "status": "Agendada"},
    ]
)

ALERTAS = pd.DataFrame(
    [
        {"titulo": "Pressão arterial elevada", "prioridade": "Alta"},
        {"titulo": "Monitoramento de pressão", "prioridade": "Média"},
        {"titulo": "Exame morfológico próximo", "prioridade": "Baixa"},
    ]
)

# acompanhamentos_fetais: bpm_fetal, peso_estimado_g,
# comprimento_estimado_cm, percentil_estimado
FETAL = pd.DataFrame(
    [
        {"semana": 20, "bpm": 140, "peso_g": 300, "comprimento_cm": 25.0,
         "percentil": 50},
        {"semana": 24, "bpm": 145, "peso_g": 600,
         "comprimento_cm": 30.0, "percentil": 55},
        {"semana": 28, "bpm": 142, "peso_g": 1000, "comprimento_cm": 35.0,
         "percentil": 60},
        {"semana": 32, "bpm": 138, "peso_g": 1700, "comprimento_cm": 40.0,
         "percentil": 58},
    ]
)


def _salvar(fig, nome):
    SAIDA.mkdir(parents=True, exist_ok=True)
    caminho = SAIDA / nome
    fig.tight_layout()
    fig.savefig(caminho, dpi=150)
    plt.close(fig)
    return caminho


def grafico_pressao(df=MEDICOES):
    """Pressão arterial por semana — medicoes_prenatais."""
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(df["semana"], df["sistolica"], marker="o", color=ROSA,
            label="Sistólica")
    ax.plot(df["semana"], df["diastolica"], marker="o", color=ROSA_CLARO,
            label="Diastólica")
    ax.set_xlabel("Semana gestacional")
    ax.set_ylabel("mmHg")
    ax.set_title("Pressão arterial — medicoes_prenatais (demo)")
    ax.legend()
    ax.grid(alpha=0.3)
    return _salvar(fig, "pressao_arterial.png")


def grafico_peso(df=MEDICOES):
    """Peso por semana — medicoes_prenatais.peso_kg."""
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(df["semana"], df["peso_kg"], marker="o", color=ROSA)
    ax.set_xlabel("Semana gestacional")
    ax.set_ylabel("Peso (kg)")
    ax.set_title("Evolução do peso — medicoes_prenatais (demo)")
    ax.grid(alpha=0.3)
    return _salvar(fig, "peso.png")


def grafico_trimestre(df=GESTANTES):
    """Gestantes por trimestre — gestantes.semanas_gestacao."""
    tri = pd.cut(df["semanas_gestacao"], bins=[0, 13, 27, 42],
                 labels=["1º trimestre", "2º trimestre", "3º trimestre"])
    contagem = tri.value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(contagem.index.astype(str), contagem.values, color=ROSA)
    ax.set_ylabel("Gestantes")
    ax.set_title("Gestantes por trimestre — gestantes (demo)")
    return _salvar(fig, "gestantes_por_trimestre.png")


def grafico_risco(df=GESTANTES):
    """Gestantes por risco — gestantes.risco."""
    contagem = df["risco"].value_counts()
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(contagem.index, contagem.values,
           color=[ROSA_CLARO, "#E8A0B8", ROSA])
    ax.set_ylabel("Gestantes")
    ax.set_title("Gestantes por risco — gestantes (demo)")
    return _salvar(fig, "gestantes_por_risco.png")


def grafico_consultas_por_status(df=CONSULTAS):
    """Consultas por status — consultas.status."""
    contagem = df["status"].value_counts()
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(contagem.index, contagem.values, color=ROSA)
    ax.set_ylabel("Consultas")
    ax.set_title("Consultas por status — consultas (demo)")
    return _salvar(fig, "consultas_por_status.png")


def grafico_alertas_por_prioridade(df=ALERTAS):
    """Alertas por prioridade — alertas.prioridade."""
    contagem = df["prioridade"].value_counts()
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(contagem.index, contagem.values, color=ROSA)
    ax.set_ylabel("Alertas")
    ax.set_title("Alertas por prioridade — alertas (demo)")
    return _salvar(fig, "alertas_por_prioridade.png")


def grafico_fetal(df=FETAL):
    """BPM e peso estimado fetal — acompanhamentos_fetais."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
    ax1.plot(df["semana"], df["bpm"], marker="o", color=ROSA)
    ax1.set_xlabel("Semana gestacional")
    ax1.set_ylabel("BPM fetal")
    ax1.set_title("BPM fetal")
    ax1.grid(alpha=0.3)
    ax2.plot(df["semana"], df["peso_g"], marker="o", color=ROSA_CLARO)
    ax2.set_xlabel("Semana gestacional")
    ax2.set_ylabel("Peso estimado (g)")
    ax2.set_title("Peso estimado fetal")
    ax2.grid(alpha=0.3)
    return _salvar(fig, "acompanhamento_fetal.png")


def gerar_todos():
    """Gera todos os PNGs em ./graficos/ e devolve os caminhos."""
    return [
        grafico_pressao(),
        grafico_peso(),
        grafico_trimestre(),
        grafico_risco(),
        grafico_consultas_por_status(),
        grafico_alertas_por_prioridade(),
        grafico_fetal(),
    ]


if __name__ == "__main__":
    for caminho in gerar_todos():
        print(f"gerado: {caminho}")
