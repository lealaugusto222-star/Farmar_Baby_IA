"""Farmar Baby — Telas novas (branch telas-novas).

Módulo novo, no padrão CustomTkinter do projeto (theme.py /
ui_components.py): cada tela nova mostra a fonte no banco, dados
fictícios de demonstração quando o MySQL não está disponível e o
aviso de que o conteúdo não é orientação médica. Na versao-foco
(só para a apresentação) as telas não levam o selo "NOVA" nem o
aviso amarelo de demonstração.

Fonte das tabelas (verificada na main: farmar_baby_demo.sql +
migrations/persistencia_clinica.py e diario_e_engajamento.py):
- Diario Gestacional: diario_gestacional (versão da migration
  diario_e_engajamento.py) + sintomas + registro_sintomas
- Tarefas e Checklist: tarefas_gestante
- Orientações Personalizadas: orientacoes_profissionais +
  view v_orientacoes_personalizadas_demo
- Exames Laboratoriais: exames_laboratoriais
- Acompanhamento Fetal: acompanhamentos_fetais
- Medições Pré-natais: medicoes_prenatais
- Pós-parto e Bebês: pacientes_pos_parto_demo, bebes_demo,
  alertas_neonatais_demo
- Conteúdos Educativos e Recursos: conteudos_educativos (+demo),
  recursos_organizacoes_demo
- Indicadores e Análises: mesma base do Painel Coletivo (gestantes
  vinculadas à profissional logada: usuarios + dados_gestacao +
  consultas com vínculo + alertas); o risco vem da tabela
  gestantes do demo.sql quando ela existe (o seed grava as 88 lá).
- Locais e Profissionais: locais_atendimento, profissionais

Divergências que este módulo NÃO esconde:
1. medicoes_prenatais NÃO tem frequência cardíaca, saturação de
   oxigênio nem temperatura. Os valores desses três sinais nesta tela
   são apenas demonstração e estão marcados como tal; para guardá-los
   no MySQL seria preciso adicionar colunas à tabela.
2. O diario_gestacional do farmar_baby_demo.sql tem colunas
   diferentes das da migration diario_e_engajamento.py; aqui vale a
   versão da migration, que é a do app.
3. O arquivo farmar_baby_mysql.sql é local e não está no GitHub.

Os gráficos usam pandas + matplotlib (já em requirements.txt) com
FigureCanvasTkAgg, com fallback para texto/tabela quando o TkAgg
não estiver disponível. O arquivo graficos_farmar_baby.py, copiado
nesta branch, gera os mesmos gráficos como PNGs (python
graficos_farmar_baby.py) — ele usa o backend Agg e por isso NÃO é
importado por este módulo.
"""

import customtkinter as ctk
import pandas as pd
from datetime import date, datetime

import theme
from analise_gestacional import (
    CINZA_APOIO,
    LARGURA_LINHA,
    ROSA,
    ROSA_CLARO,
    TAMANHO_MARCADOR,
    _ticks_inteiros,
    criar_figura_padrao,
    legenda_padrao,
    padronizar_eixo,
)
from recomendacoes import (
    _id_usuario,
    buscar_recomendacao,
    recomendacao_principal,
    texto_orientacao_curta,
)
from ui_components import definir_quadro_ativo

try:
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
except Exception:  # matplotlib sem TkAgg: telas seguem com texto/tabela
    FigureCanvasTkAgg = None

# Aviso de demonstração (não é mais exibido nas telas da versao-foco,
# só para a apresentação; os avisos de segurança — "não é diagnóstico
# nem prescrição" e AVISO_MEDICO — continuam nas telas).
AVISO_DEMO = (
    "Dados fictícios de demonstração. Não são medições reais "
    "nem orientação médica."
)
AVISO_MEDICO = (
    "Em dúvida clínica, procure a equipe de pré-natal; "
    "em urgência, procure atendimento imediatamente."
)


def _parse_data(valor):
    """Data (date) a partir de datetime, date ou texto ISO; None se inválida."""
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    if valor is None:
        return None
    try:
        return datetime.strptime(str(valor)[:10], "%Y-%m-%d").date()
    except ValueError:
        return None


def _semanas_gestacao(paciente):
    """Semana gestacional da paciente, ou None.

    Mesma regra do Painel Coletivo (dashboard_profissional):
    primeiro pela data provável de concepção (semanas desde a
    concepção); sem ela, pela data provável do parto (40 semanas
    menos o tempo restante). Sem nenhuma das duas, não há como
    derivar — e nada é inventado no lugar.
    """
    hoje = date.today()
    concepcao = _parse_data(paciente.get("data_provavel_concepcao"))
    if concepcao is not None:
        semanas = (hoje - concepcao).days // 7
        if 1 <= semanas <= 42:
            return semanas
    dpp = _parse_data(paciente.get("data_provavel_parto"))
    if dpp is not None:
        semanas = 40 - (dpp - hoje).days // 7
        if 1 <= semanas <= 42:
            return semanas
    return None

# ------------------------------------------------------------- dados demo
# Mesmos valores fictícios de graficos_farmar_baby.py (5 gestantes).
DEMO_GESTANTES = pd.DataFrame(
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
DEMO_MEDICOES = pd.DataFrame(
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
DEMO_FETAL = pd.DataFrame(
    [
        {"semana": 20, "bpm": 140, "peso_g": 300, "comprimento_cm": 25.0,
         "percentil": 50},
        {"semana": 24, "bpm": 145, "peso_g": 600, "comprimento_cm": 30.0,
         "percentil": 55},
        {"semana": 28, "bpm": 142, "peso_g": 1000, "comprimento_cm": 35.0,
         "percentil": 60},
        {"semana": 32, "bpm": 138, "peso_g": 1700, "comprimento_cm": 40.0,
         "percentil": 58},
    ]
)
DEMO_CONSULTAS = pd.DataFrame(
    [
        {"tipo": "Pré-natal de Rotina", "status": "Concluída"},
        {"tipo": "Avaliação de Pressão Arterial", "status": "Agendada"},
        {"tipo": "Consulta de Enfermagem Obstétrica", "status": "Agendada"},
        {"tipo": "Retorno Alto Risco", "status": "Concluída"},
        {"tipo": "Ultrassonografia Morfológica", "status": "Agendada"},
    ]
)
DEMO_ALERTAS = pd.DataFrame(
    [
        {"titulo": "Pressão arterial elevada", "prioridade": "Alta"},
        {"titulo": "Monitoramento de pressão", "prioridade": "Média"},
        {"titulo": "Exame morfológico próximo", "prioridade": "Baixa"},
    ]
)
SINTOMAS_CATALOGO = [
    "Náuseas", "Cansaço", "Dor nas costas", "Insônia",
    "Azia", "Inchaço", "Ansiedade",
]


# ------------------------------------------------------------------ base
class _BaseTelaNova:
    """Utilidades comuns às telas novas (título, fonte, aviso, cards)."""

    TITULO = "Tela nova"
    SUBTITULO = ""
    FONTE = ""
    # Frase curta e simples sobre a fonte, sem nome de tabela/coluna.
    # Quando definida, ela substitui a linha técnica "Fonte no banco:
    # <tabela> (<colunas>)". Todas as telas novas usam a frase simples;
    # FONTE fica só como registro interno, sem aparecer na tela.
    FONTE_SIMPLES = ""

    def __init__(self, painel, usuario=None, perfil="gestante"):
        self.painel = painel
        self.usuario = usuario
        self.perfil = perfil if perfil in ("gestante", "profissional") else "gestante"
        self.montar()

    def montar(self):
        raise NotImplementedError

    # -- componentes ------------------------------------------------
    def titulo(self):
        ctk.CTkLabel(
            self.painel, text=self.TITULO,
            font=("Segoe UI", 30, "bold"), text_color=theme.TEXTO,
            anchor="w",
        ).pack(fill="x", padx=28, pady=(20, 0))
        if self.SUBTITULO:
            ctk.CTkLabel(
                self.painel, text=self.SUBTITULO,
                font=("Segoe UI", 16), text_color=theme.TEXTO_SUTIL,
                anchor="w", wraplength=680, justify="left",
            ).pack(fill="x", padx=28, pady=(4, 0))

    def fonte(self):
        texto_fonte = self.FONTE_SIMPLES or f"Fonte no banco: {self.FONTE}"
        ctk.CTkLabel(
            self.painel,
            text=texto_fonte,
            font=("Segoe UI", 16), text_color=theme.TEXTO_SUTIL,
            anchor="w", wraplength=680, justify="left",
        ).pack(fill="x", padx=28, pady=(14, 4))
        ctk.CTkLabel(
            self.painel, text=AVISO_MEDICO,
            font=("Segoe UI", 14), text_color=theme.TEXTO_SUTIL,
            anchor="w", wraplength=680, justify="left",
        ).pack(fill="x", padx=28, pady=(0, 18))

    def card(self, titulo=None):
        quadro = ctk.CTkFrame(
            self.painel, fg_color=theme.SUPERFICIE,
            border_color=theme.BORDA, border_width=1,
            corner_radius=theme.RAIO_CARD,
        )
        quadro.pack(fill="x", padx=28, pady=6)
        if titulo:
            ctk.CTkLabel(
                quadro, text=titulo, font=("Segoe UI", 19, "bold"),
                text_color=theme.TEXTO, anchor="w",
            ).pack(fill="x", padx=16, pady=(12, 4))
        return quadro

    def linha(self, quadro, texto, negrito=False, tamanho=16):
        ctk.CTkLabel(
            quadro, text=texto,
            font=("Segoe UI", tamanho, "bold" if negrito else "normal"),
            text_color=theme.TEXTO, anchor="w",
            wraplength=620, justify="left",
        ).pack(fill="x", padx=16, pady=2)

    def grafico(self, quadro, figura, texto_fallback):
        """Embute a figura com FigureCanvasTkAgg, ou texto se indisponível.

        A figura é ajustada para a largura real do card, para não ser
        cortada na direita em janelas mais estreitas ou com escala de
        exibição do Windows maior que 100%.
        """
        if FigureCanvasTkAgg is None or figura is None:
            ctk.CTkLabel(
                quadro, text=texto_fallback,
                font=("Segoe UI", 16), text_color=theme.TEXTO_SUTIL,
                anchor="w", wraplength=620, justify="left",
            ).pack(fill="x", padx=16, pady=(4, 12))
            return
        try:
            for eixo in figura.get_axes():
                padronizar_eixo(eixo)
            canvas = FigureCanvasTkAgg(figura, master=quadro)
            canvas.draw()
            widget = canvas.get_tk_widget()
            widget.pack(fill="both", expand=True, padx=8, pady=8)
            self._ajustar_largura_grafico(quadro, figura, canvas)
        except Exception:
            ctk.CTkLabel(
                quadro, text=texto_fallback,
                font=("Segoe UI", 16), text_color=theme.TEXTO_SUTIL,
                anchor="w", wraplength=620, justify="left",
            ).pack(fill="x", padx=16, pady=(4, 12))

    @staticmethod
    def _ajustar_largura_grafico(quadro, figura, canvas):
        """Encolhe a figura se ela for mais larga que o card.

        Só encolhe, nunca amplia; só age quando a diferença passa de
        5 px, para não entrar em ciclo com o <Configure> do canvas.
        O ajuste é reagendado no <Configure> do card, então vale
        também quando a janela é redimensionada.
        """
        estado = {"agendado": False, "largura_layout": -1}

        def ajustar():
            estado["agendado"] = False
            try:
                if not quadro.winfo_exists():
                    return
                quadro.update_idletasks()
                disponivel = quadro.winfo_width() - 16  # padx do canvas
                if disponivel <= 1:
                    return
                largura_px = figura.get_size_inches()[0] * figura.dpi
                if largura_px - disponivel > 5:
                    altura_pol = figura.get_size_inches()[1]
                    figura.set_size_inches(disponivel / figura.dpi,
                                           altura_pol)
                # O canvas do TkAgg também redimensiona a figura sozinho
                # quando o widget muda de tamanho, sem refazer o layout
                # — e aí os rótulos longos (ex.: "Dor nas costas") passam
                # da borda em janela de 1024 px. Por isso o layout é
                # refeito sempre que a largura da figura mudou desde o
                # último layout, e não só quando este ajuste encolhe.
                largura_atual = figura.get_size_inches()[0] * figura.dpi
                if abs(largura_atual - estado["largura_layout"]) > 5:
                    try:
                        if figura._suptitle is not None:
                            figura.tight_layout(rect=[0, 0, 1, 0.93])
                        else:
                            figura.tight_layout()
                    except Exception:
                        pass
                    estado["largura_layout"] = largura_atual
                    canvas.draw_idle()
                elif largura_px - disponivel > 5:
                    canvas.draw_idle()
            except Exception:
                pass

        def agendar(_evento=None):
            if not estado["agendado"]:
                estado["agendado"] = True
                try:
                    quadro.after_idle(ajustar)
                except Exception:
                    # Quadro já destruído (troca de tela): nada a ajustar.
                    estado["agendado"] = False

        quadro.bind("<Configure>", agendar, add="+")
        agendar()

    @staticmethod
    def figura(titulo, altura=None):
        # Tamanho e título padrão do app (ver analise_gestacional).
        return criar_figura_padrao(titulo, altura=altura)

    @staticmethod
    def rotulos_barras(eixo, valores):
        """Escreve o valor no topo de cada barra (mesmo estilo em tudo)."""
        for i, valor in enumerate(valores):
            eixo.text(i, valor + 0.05, str(int(valor)), ha="center",
                      va="bottom", fontsize=13)

    @staticmethod
    def _serie_completa(serie, categorias):
        """Série com todas as categorias, na ordem dada, zero onde falta.

        Sem isso, uma categoria zerada some do gráfico e uma só
        categoria vira um bloco único ocupando o gráfico inteiro.
        """
        return serie.reindex(categorias, fill_value=0)

    @staticmethod
    def _folga_topo(eixo, valores):
        """Folga no eixo y para o rótulo da maior barra não cortar."""
        topo = max(valores) if len(valores) else 0
        eixo.set_ylim(0, topo * 1.15 if topo else 1)


# ------------------------------------------------------- 1. Diário
class TelaDiarioGestacional(_BaseTelaNova):
    TITULO = "Diário Gestacional"
    SUBTITULO = "Registros por data: semana gestacional, sono, humor, disposição, sintomas e alerta crítico."
    FONTE = ("diario_gestacional (data_registro, semana_gestacional, "
             "horas_sono, humor, disposicao, observacoes, "
             "alerta_critico_acionado) + sintomas (nome, categoria) + "
             "registro_sintomas (id_diario, id_sintoma). "
             "Versão da migration diario_e_engajamento.py.")
    FONTE_SIMPLES = "Registros do diário da gestante, com sintomas e sono por semana."

    def montar(self):
        self.titulo()
        catalogo = self.card("Catálogo de sintomas")
        self.linha(catalogo, " • ".join(SINTOMAS_CATALOGO))
        registros = [
            ("12/11/2026", "24ª semana", "7,5 h de sono", "Bem",
             "Disposta", "Náuseas, Cansaço", "Sem alerta crítico"),
            ("10/11/2026", "24ª semana", "6,0 h de sono", "Ansiosa",
             "Cansada", "Insônia, Ansiedade", "Sem alerta crítico"),
            ("08/11/2026", "23ª semana", "8,0 h de sono", "Bem",
             "Disposta", "Dor nas costas", "Sem alerta crítico"),
        ]
        for data, semana, sono, humor, disp, sintomas, alerta in registros:
            card = self.card(f"{data} — {semana}")
            self.linha(card, f"Sono: {sono}  •  Humor: {humor}  •  Disposição: {disp}")
            self.linha(card, f"Sintomas: {sintomas}")
            self.linha(card, alerta)
            self.linha(card, "Observações: registro de demonstração.")
        self.fonte()


# ------------------------------------------------------ 2. Tarefas
class TelaTarefasChecklist(_BaseTelaNova):
    TITULO = "Tarefas e Checklist"
    SUBTITULO = "Tarefas da gestante, com prazo e conclusão."
    FONTE = "tarefas_gestante (descricao, prazo, concluida)."
    FONTE_SIMPLES = "Tarefas e checklist da gestante."

    def montar(self):
        self.titulo()
        tarefas = [
            ("Fazer exame de sangue (hemograma)", "20/11/2026", True),
            ("Tomar vacina dTpa", "25/11/2026", False),
            ("Agendar ultrassonografia morfológica", "02/12/2026", False),
            ("Levar caderneta da gestante na consulta", "15/11/2026", True),
            ("Separar documentos para o plano de parto", "10/12/2026", False),
        ]
        card = self.card("Checklist — por gestante")
        for descricao, prazo, concluida in tarefas:
            marca = "✓ Concluída" if concluida else "○ Pendente"
            self.linha(card, f"{marca}  •  {descricao}  •  Prazo: {prazo}")
        self.linha(card, "Marcar uma tarefa como concluída atualiza "
                         "o seu checklist.")
        self.fonte()


# -------------------------------------------------- 3. Orientações
def _formatar_data_hora(valor):
    """Data/hora da orientação para a tela ("11/12/2026 às 19:10").

    O banco devolve datetime; o fallback aceita texto ISO. Sem valor,
    diz isso em vez de inventar uma data.
    """
    if isinstance(valor, datetime):
        return valor.strftime("%d/%m/%Y às %H:%M")
    if valor is None:
        return "Data não informada"
    try:
        return datetime.fromisoformat(str(valor)).strftime(
            "%d/%m/%Y às %H:%M"
        )
    except ValueError:
        return str(valor)


# Orientações de demonstração (mesmas do seed): só quando o banco não
# responde ou a gestante ainda não tem orientação nenhuma.
ORIENTACOES_DEMO = [
    ("2º trimestre • Risco Baixo",
     "Manter caminhada leve e hidratação ao longo do dia. "
     "Confirmar a prática de exercícios com o pré-natalista.",
     "10/11/2026"),
    ("2º trimestre • Risco Médio",
     "Aferir a pressão arterial duas vezes por semana e anotar "
     "os valores para mostrar na próxima consulta.",
     "08/11/2026"),
    ("3º trimestre • Risco Alto",
     "Repouso relativo e retorno antecipado se houver dor de "
     "cabeça forte, visão turva ou inchaço repentino.",
     "05/11/2026"),
]


class TelaOrientacoesPersonalizadas(_BaseTelaNova):
    TITULO = "Orientações Personalizadas"
    SUBTITULO = "Orientações do profissional, por trimestre e risco."
    FONTE = ("orientacoes_profissionais (texto, criado_em) + view "
             "v_orientacoes_personalizadas_demo (trimestre/risco).")
    FONTE_SIMPLES = "Orientações enviadas pelo profissional."

    def montar(self):
        self.titulo()
        if self.perfil == "profissional":
            # Selo curto para ninguém confundir com a tela da gestante
            # na apresentação: quem olha é o profissional, e os dados
            # são das pacientes vinculadas a ele.
            ctk.CTkLabel(
                self.painel,
                text="Visão do profissional — dados das suas pacientes vinculadas",
                font=("Segoe UI", 15, "bold"),
                text_color="#C65378",
                anchor="w",
            ).pack(fill="x", padx=28, pady=(8, 0))
        self._cartao_recomendacao()
        for publico, texto, criado in self._orientacoes():
            card = self.card(publico)
            self.linha(card, texto)
            self.linha(card, f"Criada em: {criado}")
        self.fonte()

    def _orientacoes(self):
        """Orientações da gestante: banco primeiro, demonstração se não der.

        Antes esta lista era fixa (3 orientações de demonstração), por
        isso a orientação enviada pela profissional no modal Detalhes
        nunca aparecia aqui, mesmo salva no banco. Agora a tela lê
        orientacoes_profissionais da gestante logada; sem banco, sem
        login real ou sem orientação nenhuma, cai para a demonstração.
        Só a gestante lê o banco aqui: a lista do profissional é por
        paciente, e o lugar de ver e enviar é o modal Detalhes.
        """
        if self.perfil == "gestante":
            usuario_id = _id_usuario(self.usuario)
            if usuario_id is not None:
                try:
                    from repositorio_engajamento import RepositorioEngajamento

                    linhas = RepositorioEngajamento().listar_orientacoes_gestante(
                        usuario_id
                    )
                except Exception:
                    linhas = []
                if linhas:
                    return [
                        (
                            linha.get("profissional") or "Profissional",
                            linha.get("texto") or "",
                            _formatar_data_hora(linha.get("criado_em")),
                        )
                        for linha in linhas
                    ]
        return list(ORIENTACOES_DEMO)

    def _cartao_recomendacao(self):
        """Recomendação do diferencial do projeto: dados -> orientação.

        O padrão tem que saltar aos olhos na apresentação: número
        grande com a porcentagem do sintoma mais frequente, a
        explicação do que ele significa LOGO AO LADO do número (em
        linguagem simples, para a paciente não se assustar: é um
        padrão dos registros, não um alerta), a linha "Padrão da
        base" com os números e um gráfico de barras com a frequência
        dos sintomas no período. Texto enxuto, em frases curtas.
        Nunca prescreve medicação nem dá diagnóstico; sem registros
        suficientes, diz isso em vez de inventar. Ver recomendacoes.py.
        """
        agregado, fonte = buscar_recomendacao(self.usuario, self.perfil)
        # No perfil profissional o cartão fala com o profissional, não
        # com a gestante: "nos dados das suas pacientes" e a orientação
        # final é para ele avaliar nas consultas. A tela da gestante
        # continua com "nos seus dados" e "Converse com seu
        # profissional de saúde.".
        titulo_cartao = (
            "Recomendações baseadas nos dados das suas pacientes"
            if self.perfil == "profissional"
            else "Recomendações baseadas nos seus dados"
        )
        card = self.card(titulo_cartao)
        if fonte == "banco":
            origem = (
                "os registros das gestantes vinculadas a você"
                if self.perfil == "profissional"
                else "seus registros do diário"
            )
        else:
            origem = "dados de demonstração"
        self.linha(card, f"Fonte: {origem}.", negrito=True)
        topo = recomendacao_principal(agregado)
        if topo is None:
            self.linha(
                card,
                "Sem registros suficientes para recomendar. Registre o "
                "diário por alguns dias que a recomendação aparece aqui.",
            )
            return
        numero, legenda, padrao = self._destaque_padrao(agregado, topo)
        explicacao = self._explicacao_padrao(agregado, topo)
        quadro = ctk.CTkFrame(card, fg_color="transparent")
        quadro.pack(fill="x", padx=16, pady=(8, 4))
        quadro.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(
            quadro, text=numero, font=("Segoe UI", 52, "bold"),
            text_color="#C65378", anchor="w",
        ).grid(row=0, column=0, sticky="nw", padx=(0, 16))
        ctk.CTkLabel(
            quadro, text=explicacao, font=("Segoe UI", 15),
            text_color=theme.TEXTO, anchor="nw", wraplength=430,
            justify="left",
        ).grid(row=0, column=1, sticky="nsew", pady=(12, 0))
        ctk.CTkLabel(
            quadro, text=legenda, font=("Segoe UI", 19, "bold"),
            text_color=theme.TEXTO, anchor="w", wraplength=620,
            justify="left",
        ).grid(row=1, column=0, columnspan=2, sticky="ew", pady=(2, 0))
        self.linha(card, padrao, negrito=True)
        if self.perfil == "profissional":
            self.linha(
                card,
                "Avalie orientar as gestantes com esse sintoma nas "
                "próximas consultas.",
            )
        else:
            self.linha(card, "Converse com seu profissional de saúde.")
        self.linha(
            card,
            "Sugestão geral a partir dos registros, não é diagnóstico "
            "nem prescrição de remédio.",
        )
        self._grafico_sintomas(agregado)

    def _explicacao_padrao(self, agregado, topo):
        """Explicação simples e tranquilizadora ao lado do número grande.

        A paciente olha o % e já entende o que ele significa, sem se
        assustar: é um padrão dos registros, não um alerta. Gestante:
        "você sentiu". Profissional: "apareceu" nas gestantes
        vinculadas. Sem jargão, sem número inventado.
        """
        nome = topo["nome"]
        curta = texto_orientacao_curta(nome)
        if self.perfil == "profissional":
            gestantes = topo.get("gestantes")
            total_gest = agregado.get("total_gestantes")
            if gestantes is not None and total_gest:
                return (
                    f"Em {gestantes} de {total_gest} gestantes "
                    f"vinculadas apareceu {nome.lower()}. {curta} "
                    f"Isso é um padrão da base, não um alerta."
                )
        total = agregado.get("total_registros", 0)
        return (
            f"Em {topo['total']} de {total} registros você sentiu "
            f"{nome.lower()}. {curta} Isso é um padrão dos seus "
            f"registros, não um alerta."
        )

    def _destaque_padrao(self, agregado, topo):
        """Número grande, legenda e linha "Padrão da base" do cartão.

        Retorna (numero, legenda, padrao). Gestante: % dos registros
        dela com o sintoma. Profissional: % das gestantes vinculadas
        com o sintoma, com o detalhamento por trimestre quando há
        dado; sem contagem por gestante (demonstração), usa % dos
        registros. Nunca inventa número: sem base, o campo some.
        """
        nome = topo["nome"]
        if self.perfil == "profissional":
            gestantes = topo.get("gestantes")
            pct_gest = topo.get("percentual_gestantes")
            total_gest = agregado.get("total_gestantes")
            if gestantes is not None and pct_gest is not None and total_gest:
                numero = f"{pct_gest}%"
                legenda = f"das gestantes vinculadas — {nome}"
                padrao = (
                    f"Padrão da base: {nome} em {gestantes} de "
                    f"{total_gest} gestantes ({pct_gest}%)."
                )
                partes_tri = []
                for item in topo.get("por_trimestre") or []:
                    if item.get("percentual") is None:
                        continue
                    partes_tri.append(
                        f"{item['trimestre']}º trimestre: "
                        f"{item['gestantes']} de "
                        f"{item['total_gestantes']} "
                        f"({item['percentual']}%)"
                    )
                if partes_tri:
                    padrao += " " + "; ".join(partes_tri) + "."
                return numero, legenda, padrao
        total = agregado.get("total_registros", 0)
        pct = topo.get("percentual")
        if pct is None:
            pct = round(100 * topo["total"] / total) if total else None
        numero = f"{pct}%" if pct is not None else f"{topo['total']}"
        legenda = f"dos registros — {nome}"
        padrao = (
            f"Padrão da base: {nome} em {topo['total']} de {total} "
            f"registros"
        )
        if pct is not None:
            padrao += f" ({pct}%)"
        semanas = topo.get("semanas") or []
        if len(semanas) > 1:
            padrao += f", nas semanas {semanas[0]} a {semanas[-1]}"
        elif len(semanas) == 1:
            padrao += f", na semana {semanas[0]}"
        padrao += "."
        return numero, legenda, padrao

    def _grafico_sintomas(self, agregado):
        """Barras com a frequência dos sintomas no período.

        Até 5 sintomas, com total e % no fim de cada barra. Gestante:
        % dos registros com o sintoma. Profissional: % das gestantes
        vinculadas com o sintoma (ou % das menções, sem contagem por
        gestante). Sem matplotlib, cai para lista em texto.
        """
        entradas = (agregado.get("por_sintoma") or [])[:5]
        if not entradas:
            return
        card = self.card("Sintomas no período")
        if self.perfil == "profissional":
            rotulos = []
            for entrada in entradas:
                pct = entrada.get("percentual_gestantes")
                if pct is not None:
                    rotulos.append(f"{entrada['total']} • {pct}%")
                else:
                    pct_reg = entrada.get("percentual")
                    rotulos.append(
                        f"{entrada['total']} • {pct_reg}%"
                        if pct_reg is not None
                        else f"{entrada['total']}"
                    )
            eixo_x = "Menções ao sintoma"
            fallback = "; ".join(
                f"{e['nome']}: {r}"
                for e, r in zip(entradas, rotulos)
            ) + "."
        else:
            rotulos = [
                f"{e['total']} • {e['percentual']}%"
                if e.get("percentual") is not None
                else f"{e['total']}"
                for e in entradas
            ]
            eixo_x = "Registros com o sintoma"
            fallback = "; ".join(
                f"{e['nome']}: {r}"
                for e, r in zip(entradas, rotulos)
            ) + "."
        if FigureCanvasTkAgg is None:
            self.linha(card, fallback)
            return
        fig = self.figura(None)
        ax = fig.subplots()
        nomes = [e["nome"] for e in entradas][::-1]
        valores = [e["total"] for e in entradas][::-1]
        rotulos_inv = rotulos[::-1]
        ax.barh(nomes, valores, color=ROSA)
        for i, (valor, rotulo) in enumerate(zip(valores, rotulos_inv)):
            ax.text(valor + 0.15, i, rotulo, va="center", fontsize=14)
        ax.set_xlabel(eixo_x)
        # Folga maior (1.6) para o rótulo "2127 • 100%" caber, e ticks
        # inteiros dentro do limite: o 3000 do eixo x cortava à direita.
        limite_x = max(valores) * 1.6 if valores else 1
        ax.set_xlim(0, limite_x)
        ax.set_xticks(_ticks_inteiros(limite_x))
        ax.grid(axis="x", alpha=0.3)
        fig.tight_layout(rect=[0, 0, 1, 1])
        self.grafico(card, fig, fallback)


# -------------------------------------------------------- 4. Exames
class TelaExamesLaboratoriais(_BaseTelaNova):
    TITULO = "Exames Laboratoriais"
    SUBTITULO = "Exames solicitados, coletados e resultados."
    FONTE = ("exames_laboratoriais (tipo_exame, solicitado_em, "
             "coletado_em, resultado_textual, resultado_numerico, "
             "unidade, referencia, status).")
    FONTE_SIMPLES = "Exames laboratoriais da gestante."

    def montar(self):
        self.titulo()
        exames = [
            ("Hemograma completo", "02/11/2026", "03/11/2026",
             "Hemoglobina 12,1 g/dL", "g/dL", "12,0 a 16,0", "Concluído"),
            ("Glicemia de jejum", "02/11/2026", "03/11/2026",
             "88 mg/dL", "mg/dL", "70 a 99", "Concluído"),
            ("Ultrassonografia morfológica", "05/11/2026", "—",
             "Aguardando realização", "—", "—", "Agendado"),
            ("Exame de urina (EAS)", "02/11/2026", "03/11/2026",
             "Sem alterações", "—", "—", "Concluído"),
        ]
        for tipo, sol, col, res, unid, ref, status in exames:
            card = self.card(f"{tipo} — {status}")
            self.linha(card, f"Solicitado em: {sol}  •  Coletado em: {col}")
            self.linha(card, f"Resultado: {res} ({unid})  •  Referência: {ref}")
        self.linha(self.card("Atenção"),
                   "A interpretação dos resultados depende da avaliação "
                   "profissional. Converse com sua equipe de pré-natal.")
        self.fonte()


# --------------------------------------------------------- 5. Fetal
class TelaAcompanhamentoFetal(_BaseTelaNova):
    TITULO = "Acompanhamento Fetal"
    SUBTITULO = "Batimento, peso estimado, comprimento e percentil por semana."
    FONTE = ("acompanhamentos_fetais (registrado_em, bpm_fetal, "
             "peso_estimado_g, comprimento_estimado_cm, "
             "percentil_estimado, observacoes).")
    FONTE_SIMPLES = "Acompanhamento do bebê, com batimento e peso estimado."

    def montar(self):
        self.titulo()
        card = self.card("BPM fetal e peso estimado")
        # Sem título na figura: o card já tem o mesmo título.
        fig = self.figura(None)
        ax1, ax2 = fig.subplots(1, 2)
        ax1.plot(DEMO_FETAL["semana"], DEMO_FETAL["bpm"], marker="o",
                 color=ROSA, linewidth=LARGURA_LINHA,
                 markersize=TAMANHO_MARCADOR)
        ax1.set_xlabel("Semana gestacional"); ax1.set_ylabel("BPM fetal")
        ax1.set_title("BPM fetal"); ax1.grid(alpha=0.3)
        ax2.plot(DEMO_FETAL["semana"], DEMO_FETAL["peso_g"], marker="o",
                 color=ROSA_CLARO, linewidth=LARGURA_LINHA,
                 markersize=TAMANHO_MARCADOR)
        ax2.set_xlabel("Semana gestacional"); ax2.set_ylabel("Peso estimado (g)")
        ax2.set_title("Peso estimado fetal"); ax2.grid(alpha=0.3)
        # Semanas inteiras dentro dos dados: os ticks automáticos
        # (22.5, 27.5 e 35.0) cortavam na borda.
        for eixo in (ax1, ax2):
            eixo.set_xticks([20, 24, 28, 32])
            eixo.set_xlim(18, 34)
        fig.tight_layout(rect=[0, 0, 1, 1])
        self.grafico(card, fig,
                     "BPM fetal: 140, 145, 142 e 138 (semanas 20, 24, 28 e 32). "
                     "Peso estimado: 300 g, 600 g, 1000 g e 1700 g.")
        for _, linha in DEMO_FETAL.iterrows():
            card = self.card(f"Semana {int(linha['semana'])}")
            self.linha(card, f"BPM fetal: {int(linha['bpm'])}  •  Peso estimado: "
                             f"{int(linha['peso_g'])} g  •  Comprimento: "
                             f"{linha['comprimento_cm']} cm  •  Percentil: "
                             f"{int(linha['percentil'])}")
        self.fonte()


# ------------------------------------------------------ 6. Medições
class TelaMedicoesPrenatais(_BaseTelaNova):
    TITULO = "Medições Pré-natais"
    SUBTITULO = "Pressão arterial e peso ao longo da gestação."
    FONTE = ("medicoes_prenatais (registrado_em, semana_gestacional, "
             "peso_kg, pressao_sistolica, pressao_diastolica).")
    FONTE_SIMPLES = "Medidas pré-natais registradas no banco."

    def montar(self):
        self.titulo()
        card = self.card("Pressão arterial")
        # Sem título na figura: o card já tem o mesmo título.
        fig = self.figura(None)
        ax = fig.subplots()
        ax.plot(DEMO_MEDICOES["semana"], DEMO_MEDICOES["sistolica"],
                marker="o", color=ROSA, label="Sistólica",
                linewidth=LARGURA_LINHA, markersize=TAMANHO_MARCADOR)
        ax.plot(DEMO_MEDICOES["semana"], DEMO_MEDICOES["diastolica"],
                marker="o", color=CINZA_APOIO, label="Diastólica",
                linewidth=LARGURA_LINHA, markersize=TAMANHO_MARCADOR)
        ax.set_xlabel("Semana gestacional"); ax.set_ylabel("mmHg")
        legenda_padrao(ax); ax.grid(alpha=0.3)
        # Semanas inteiras dentro dos dados: os ticks automáticos 18 e
        # 34 cortavam nas bordas. Limites "redondos" no y com folga:
        # o tick 130 ficava acima do topo do eixo e cortava.
        ax.set_xticks([20, 22, 24, 26, 28, 30, 32])
        ax.set_xlim(18, 34)
        ax.set_ylim(60, 135)
        ax.set_yticks(list(range(60, 131, 10)))
        fig.tight_layout(rect=[0, 0, 1, 1])
        self.grafico(card, fig,
                     "Pressão sistólica: 110 a 122 mmHg; diastólica: 70 a "
                     "80 mmHg (semanas 20 a 32).")
        card = self.card("Evolução do peso")
        # Figura mais alta que o padrão: o gráfico ficava achatado e
        # com muito espaço vazio na tela.
        fig = self.figura(None, altura=5.2)
        ax = fig.subplots()
        ax.plot(DEMO_MEDICOES["semana"], DEMO_MEDICOES["peso_kg"],
                marker="o", color=ROSA, linewidth=LARGURA_LINHA,
                markersize=TAMANHO_MARCADOR)
        ax.set_xlabel("Semana gestacional"); ax.set_ylabel("Peso (kg)")
        ax.grid(alpha=0.3)
        ax.set_xticks([20, 22, 24, 26, 28, 30, 32])
        ax.set_xlim(18, 34)
        # Limites "redondos" no y com folga: o tick 68 ficava acima
        # do topo do eixo e cortava.
        ax.set_ylim(60, 72)
        ax.set_yticks(list(range(60, 71, 2)))
        fig.tight_layout(rect=[0, 0, 1, 1])
        self.grafico(card, fig,
                     "Peso: 62,0 kg (semana 20) a 67,1 kg (semana 32).")
        card = self.card("Sinais vitais — só demonstração")
        self.linha(card, "Frequência cardíaca, saturação e temperatura "
                         "não ficam guardadas na tabela de medições — os "
                         "valores abaixo são só demonstração: FC 72 bpm, "
                         "SpO₂ 99%, temperatura 36,5 °C.", tamanho=18)
        self.linha(card, "Para guardar esses sinais de verdade, o banco "
                         "precisa ser ajustado.", tamanho=18)
        self.fonte()


# ------------------------------------------------ 7. Pós-parto e Bebês
class TelaPosPartoBebes(_BaseTelaNova):
    TITULO = "Pós-parto e Bebês"
    SUBTITULO = "Mães no pós-parto, bebês e alertas neonatais."
    FONTE = ("pacientes_pos_parto_demo, bebes_demo (data_nascimento, "
             "sexo, peso_nascimento_kg, semanas_gestacao_nascimento, "
             "alimentacao_declarada), alertas_neonatais_demo.")
    FONTE_SIMPLES = "Mães no pós-parto e bebês em acompanhamento."

    def montar(self):
        self.titulo()
        card = self.card("Mãe no pós-parto — demonstração")
        self.linha(card, "Ana Paula Silva — parto em 20/10/2026 — "
                         "acompanhamento de risco baixo.")
        card = self.card("Bebê")
        self.linha(card, "Nascimento: 20/10/2026  •  Sexo: feminino")
        self.linha(card, "Peso ao nascer: 3,2 kg  •  Semanas de gestação "
                         "ao nascer: 39")
        self.linha(card, "Alimentação declarada: aleitamento materno "
                         "exclusivo")
        self.linha(card, "Idade: calculada a partir de data_nascimento.")
        card = self.card("Alertas neonatais")
        self.linha(card, "Nenhum alerta neonatal ativo para este bebê "
                         "(demonstração).")
        self.linha(card, "Exemplo de alerta registrado: icterícia leve — "
                         "prioridade Baixa — resolvido.")
        self.fonte()


# -------------------------------------------- 8. Conteúdos e Recursos
class TelaConteudosRecursos(_BaseTelaNova):
    TITULO = "Conteúdos Educativos e Recursos"
    SUBTITULO = "Conteúdos por trimestre e organizações de apoio."
    FONTE = ("conteudos_educativos (titulo, resumo, trimestre_alvo, "
             "fonte) + conteudos_educativos_demo + "
             "recursos_organizacoes_demo.")
    FONTE_SIMPLES = "Conteúdos educativos e recursos de apoio."

    def montar(self):
        self.titulo()
        conteudos = [
            ("1º trimestre", "Primeiros cuidados na gestação",
             "O que esperar nas primeiras semanas e quando procurar "
             "a equipe de pré-natal."),
            ("2º trimestre", "Alimentação na gestação",
             "Prioridades alimentares, hidratação e o que evitar."),
            ("3º trimestre", "Preparando o parto",
             "Sinais de trabalho de parto e itens para a maternidade."),
        ]
        for trimestre, titulo, resumo in conteudos:
            card = self.card(f"{titulo} — {trimestre}")
            self.linha(card, resumo)
        card = self.card("Recursos e organizações")
        self.linha(card, "UBS Central — atendimento pré-natal — "
                         "(00) 0000-0000 (demonstração).")
        self.linha(card, "Centro de Apoio à Gestante — orientações e "
                         "grupos — (00) 0000-0000 (demonstração).")
        self.linha(card, "SAMU: 192  •  Disque Saúde: 136  •  Central de "
                         "Atendimento à Mulher: 180")
        self.fonte()


# -------------------------------------------- 9. Indicadores
class TelaIndicadoresAnalises(_BaseTelaNova):
    TITULO = "Indicadores e Análises"
    SUBTITULO = "Visão agregada: gestantes, consultas e alertas."
    FONTE = ("gestantes (semanas_gestacao, risco), consultas (status), "
             "alertas (prioridade) + views "
             "v_indicadores_prenatal_demo e v_indicadores_neonatais_demo.")
    FONTE_SIMPLES = "Dados das gestantes vinculadas a você, lidos do banco."

    def montar(self):
        self.titulo()
        dados = self._dados_indicadores()
        card = self.card("Gestantes por trimestre e por risco")
        # Sem título na figura: o card já tem o mesmo título.
        fig = self.figura(None)
        ax1, ax2 = fig.subplots(1, 2)
        if dados is not None:
            contagem = pd.Series(dados["trimestre"])
            contagem_risco = pd.Series(dados["risco"])
            fb1 = (
                "Por trimestre: "
                + "; ".join(f"{k}: {v}" for k, v in contagem.items())
                + ". Por risco: "
                + "; ".join(f"{k}: {v}" for k, v in contagem_risco.items())
                + "."
            )
        else:
            tri = pd.cut(DEMO_GESTANTES["semanas_gestacao"],
                         bins=[0, 13, 27, 42],
                         labels=["1º tri", "2º tri", "3º tri"])
            contagem = tri.value_counts().sort_index()
            contagem_risco = DEMO_GESTANTES["risco"].value_counts()
            fb1 = ("Por trimestre: 0 no 1º, 3 no 2º e 2 no 3º. "
                   "Por risco: Baixo 3, Médio 1, Alto 1.")
        ax1.bar(contagem.index.astype(str), contagem.values, color=ROSA)
        self.rotulos_barras(ax1, contagem.values)
        self._folga_topo(ax1, contagem.values)
        # Contagens inteiras com eixo y inteiro: o padrão mostrava
        # 0.5, 1.5 quando as contagens eram pequenas.
        ax1.set_yticks(_ticks_inteiros(ax1.get_ylim()[1]))
        ax1.set_ylabel("Gestantes"); ax1.set_title("Por trimestre")
        if dados is not None and sum(dados["risco"].values()) == 0:
            # Sem risco no banco: diz isso no gráfico em vez de
            # mostrar barras zeradas ou números inventados.
            ax2.text(0.5, 0.5, "Sem dados de risco\nno banco.",
                     ha="center", va="center", transform=ax2.transAxes,
                     fontsize=13)
            ax2.set_title("Por risco")
        else:
            ax2.bar(contagem_risco.index, contagem_risco.values,
                    color=ROSA_CLARO)
            self.rotulos_barras(ax2, contagem_risco.values)
            self._folga_topo(ax2, contagem_risco.values)
            ax2.set_yticks(_ticks_inteiros(ax2.get_ylim()[1]))
            ax2.set_ylabel("Gestantes"); ax2.set_title("Por risco")
        fig.tight_layout(rect=[0, 0, 1, 1])
        self.grafico(card, fig, fb1)
        card = self.card("Consultas por status e alertas por prioridade")
        fig = self.figura(None)
        ax1, ax2 = fig.subplots(1, 2)
        # Categorias fixas, inclusive com zero: os status que o banco
        # usa (agendado/concluido/cancelado, ver _dados_indicadores) e
        # as três prioridades de alerta. Sem isso, uma categoria zerada
        # some e uma só categoria vira um bloco único no gráfico.
        categorias_consultas = ["Agendada", "Concluída", "Cancelada"]
        if dados is not None and dados.get("consultas"):
            contagem = self._serie_completa(
                pd.Series(dados["consultas"]), categorias_consultas)
            fb_cons = "; ".join(f"{k}: {v}" for k, v in contagem.items())
        else:
            contagem = self._serie_completa(
                DEMO_CONSULTAS["status"].value_counts(),
                categorias_consultas)
            fb_cons = "Consultas: Agendada 3, Concluída 2, Cancelada 0."
        ax1.bar(contagem.index, contagem.values, color=ROSA, width=0.55)
        self.rotulos_barras(ax1, contagem.values)
        self._folga_topo(ax1, contagem.values)
        ax1.set_yticks(_ticks_inteiros(ax1.get_ylim()[1]))
        ax1.set_ylabel("Consultas"); ax1.set_title("Consultas por status")
        categorias_alertas = ["Alta", "Média", "Baixa"]
        if dados is not None and dados.get("alertas"):
            contagem = self._serie_completa(
                pd.Series(dados["alertas"]), categorias_alertas)
            fb_alert = "; ".join(f"{k}: {v}" for k, v in contagem.items())
        else:
            contagem = self._serie_completa(
                DEMO_ALERTAS["prioridade"].value_counts(),
                categorias_alertas)
            fb_alert = "Alertas: Alta 1, Média 1, Baixa 1."
        ax2.bar(contagem.index, contagem.values, color=ROSA_CLARO,
                width=0.55)
        self.rotulos_barras(ax2, contagem.values)
        self._folga_topo(ax2, contagem.values)
        ax2.set_yticks(_ticks_inteiros(ax2.get_ylim()[1]))
        ax2.set_ylabel("Alertas"); ax2.set_title("Alertas por prioridade")
        fig.tight_layout(rect=[0, 0, 1, 1])
        self.grafico(card, fig, fb_cons + " " + fb_alert)
        card = self.card("Resumo")
        if dados is not None:
            n_gest = dados['total_gestantes']
            self.linha(card, f"{n_gest} gestante"
                             f"{'s' if n_gest != 1 else ''} em "
                             "acompanhamento.", negrito=True, tamanho=18)
            if dados.get("alto_risco") is not None:
                self.linha(card, f"{dados['alto_risco']} em alto risco.",
                           tamanho=18)
            else:
                self.linha(card, "Risco não registrado no banco para "
                                 "essas pacientes.", tamanho=18)
            if dados.get("consultas_total"):
                n_cons = dados['consultas_total']
                self.linha(card, f"{n_cons} consulta"
                                 f"{'s' if n_cons != 1 else ''} "
                                 f"registrada{'s' if n_cons != 1 else ''}.",
                           tamanho=18)
            if dados.get("alertas_total"):
                n_al = dados['alertas_total']
                self.linha(card, f"{n_al} alerta"
                                 f"{'s' if n_al != 1 else ''} "
                                 f"registrado{'s' if n_al != 1 else ''}.",
                           tamanho=18)
            if dados.get("bebes") is not None:
                n_bebes = dados['bebes']
                n_neo = dados.get('alertas_neo_ativos') or 0
                if n_neo == 0:
                    neo_txt = "sem alertas neonatais ativos"
                elif n_neo == 1:
                    neo_txt = "1 alerta neonatal ativo"
                else:
                    neo_txt = f"{n_neo} alertas neonatais ativos"
                self.linha(card, f"{n_bebes} bebê"
                                 f"{'s' if n_bebes != 1 else ''} em "
                                 f"acompanhamento pós-parto, {neo_txt}.",
                           tamanho=18)
            else:
                self.linha(card, "1 bebê em acompanhamento pós-parto, "
                                 "sem alertas neonatais ativos.",
                           tamanho=18)
        else:
            self.linha(card, "5 gestantes em acompanhamento, "
                             "1 em alto risco.", tamanho=18)
            self.linha(card, "1 bebê em acompanhamento pós-parto, "
                             "sem alertas neonatais ativos.", tamanho=18)
        self.fonte()

    def _dados_indicadores(self):
        """Agregados do banco para a profissional, ou None (demonstração).

        Mesma base do Painel Coletivo: as gestantes vinculadas à
        profissional logada (usuarios + dados_gestacao + consultas
        com vínculo). Antes esta tela lia a tabela gestantes do
        demo.sql, que nem sempre existe no banco do app — e aí caía
        na demonstração fixa de 5 gestantes mesmo com 88 vinculadas.
        O trimestre deriva da concepção/parto, como no painel.
        O risco não existe nas tabelas do app: ele vem da tabela
        gestantes do demo.sql quando ela existe (o seed grava as 88
        lá, e a cria quando falta); sem ela, o gráfico de risco
        mostra que não há dados, em vez de números inventados.
        Consultas e alertas vêm das tabelas do app, só das pacientes
        vinculadas. Sem banco, sem login real ou sem paciente
        vinculada, volta a demonstração fixa de antes.
        """
        if self.perfil != "profissional":
            return None
        profissional_id = _id_usuario(self.usuario)
        if profissional_id is None:
            return None
        try:
            from repositorio_clinico import RepositorioClinico

            repo = RepositorioClinico()
            pacientes = repo.listar_pacientes_profissional(profissional_id)
        except Exception:
            return None
        if not pacientes:
            return None
        trimestre = {"1º tri": 0, "2º tri": 0, "3º tri": 0}
        for paciente in pacientes:
            semanas = _semanas_gestacao(paciente)
            if semanas is not None:
                chave = ("1º tri" if semanas <= 13
                         else "2º tri" if semanas <= 27 else "3º tri")
                trimestre[chave] += 1
        risco = {"Baixo": 0, "Médio": 0, "Alto": 0}
        nomes = {(p.get("nome") or "").strip().lower() for p in pacientes}
        try:
            linhas = repo.fetch_all(
                "SELECT nome, risco FROM gestantes "
                "WHERE observacoes LIKE '[DEMO-PRE-SEED-%'"
            )
            for linha in linhas or []:
                if (linha.get("nome") or "").strip().lower() in nomes:
                    rotulo = (linha.get("risco") or "").strip()
                    if rotulo in risco:
                        risco[rotulo] += 1
        except Exception:
            pass
        dados = {
            "trimestre": trimestre,
            "risco": risco,
            "total_gestantes": len(pacientes),
            "alto_risco": risco["Alto"] if sum(risco.values()) else None,
            "consultas": None,
            "alertas": None,
            "consultas_total": 0,
            "alertas_total": 0,
            "bebes": None,
            "alertas_neo_ativos": None,
        }
        try:
            consultas = repo.listar_consultas_profissional(profissional_id)
            contagem = {}
            for linha in consultas:
                rotulo = {"agendado": "Agendada",
                          "concluido": "Concluída",
                          "cancelado": "Cancelada"}.get(
                              (linha.get("situacao") or "").strip().lower(),
                              (linha.get("situacao") or "").strip())
                if rotulo:
                    contagem[rotulo] = contagem.get(rotulo, 0) + 1
            if contagem:
                dados["consultas"] = dict(
                    sorted(contagem.items(), key=lambda kv: -kv[1]))
                dados["consultas_total"] = sum(contagem.values())
        except Exception:
            pass
        try:
            alertas = repo.listar_alertas_profissional(profissional_id)
            contagem = {}
            for linha in alertas:
                rotulo = {"alta": "Alta", "media": "Média",
                          "baixa": "Baixa"}.get(
                              (linha.get("gravidade") or "").strip().lower())
                if rotulo:
                    contagem[rotulo] = contagem.get(rotulo, 0) + 1
            if contagem:
                dados["alertas"] = dict(
                    sorted(contagem.items(), key=lambda kv: -kv[1]))
                dados["alertas_total"] = sum(contagem.values())
        except Exception:
            pass
        try:
            linha = repo.fetch_one(
                "SELECT COUNT(*) AS total FROM bebes_demo")
            if linha:
                dados["bebes"] = int(linha["total"])
            linha = repo.fetch_one(
                "SELECT COUNT(*) AS total FROM alertas_neonatais_demo "
                "WHERE resolvido = 0")
            if linha:
                dados["alertas_neo_ativos"] = int(linha["total"])
        except Exception:
            pass
        return dados


# --------------------------------------- 10. Locais e Profissionais
class TelaLocaisProfissionais(_BaseTelaNova):
    TITULO = "Locais e Profissionais"
    SUBTITULO = "Locais de atendimento e profissionais responsáveis."
    FONTE = ("locais_atendimento (nome, tipo, endereco, telefone) + "
             "profissionais (nome, especialidade, "
             "registro_profissional).")
    FONTE_SIMPLES = "Locais de atendimento e profissionais."

    def montar(self):
        self.titulo()
        locais = [
            ("UBS Central", "Unidade Básica de Saúde",
             "Rua das Flores, 100 — Centro", "(00) 0000-0001"),
            ("Maternidade Municipal", "Maternidade",
             "Av. Central, 500 — Centro", "(00) 0000-0002"),
        ]
        for nome, tipo, endereco, telefone in locais:
            card = self.card(f"{nome} — {tipo}")
            self.linha(card, endereco)
            self.linha(card, f"Telefone: {telefone} (demonstração)")
        profissionais = [
            ("Dra. Mariana Costa", "Obstetrícia", "CRM 00000"),
            ("Dr. Rafael Almeida", "Obstetrícia", "CRM 00001"),
            ("Enf. Camila Rocha", "Enfermagem Obstétrica", "COREN 00000"),
        ]
        card = self.card("Profissionais responsáveis")
        for nome, esp, registro in profissionais:
            self.linha(card, f"{nome}  •  {esp}  •  {registro}")
        self.fonte()


# ------------------------------------------------------------- container
TELAS = (
    ("diario", "Diário Gestacional", "calendar", TelaDiarioGestacional),
    ("tarefas", "Tarefas e Checklist", "calendar-check", TelaTarefasChecklist),
    ("orientacoes", "Orientações", "comments", TelaOrientacoesPersonalizadas),
    ("exames", "Exames Laboratoriais", "book", TelaExamesLaboratoriais),
    ("fetal", "Acompanhamento Fetal", "heartbeat", TelaAcompanhamentoFetal),
    ("medicoes", "Medições Pré-natais", "eye", TelaMedicoesPrenatais),
    ("posparto", "Pós-parto e Bebês", "users", TelaPosPartoBebes),
    ("conteudos", "Conteúdos e Recursos", "book", TelaConteudosRecursos),
    ("indicadores", "Indicadores", "search", TelaIndicadoresAnalises),
    ("locais", "Locais e Profissionais", "home", TelaLocaisProfissionais),
)
# Distribuição das telas novas por perfil.
#
# Decisão (reclamação do usuário, 10/12): os dois perfis viam o mesmo
# container com as 10 telas, mudando só a tela inicial. Agora cada perfil
# vê SÓ as suas telas, cada uma com item próprio no menu do dashboard.
# - Gestante: o que ela acompanha da própria gestação.
# - Profissional: visão agregada/coletiva e acompanhamento de mães e
#   bebês. "Pós-parto e Bebês" fica só no profissional por enquanto: é
#   uma visão de acompanhamento de várias mães/bebês, não da gestação
#   atual da usuária; não foi incluído na gestante.
TELAS_POR_PERFIL = {
    "gestante": (
        "diario", "tarefas", "orientacoes", "exames", "fetal",
        "medicoes", "conteudos",
    ),
    "profissional": (
        "indicadores", "locais", "posparto", "exames", "fetal",
        "medicoes", "orientacoes",
    ),
}


def telas_do_perfil(perfil):
    """Chaves das telas novas permitidas para o perfil, na ordem do menu."""
    chaves = TELAS_POR_PERFIL.get(perfil or "gestante")
    if not chaves:
        chaves = TELAS_POR_PERFIL["gestante"]
    return chaves


_TELAS_POR_CHAVE = {chave: classe for chave, _, _, classe in TELAS}


def montar_tela_nova(painel, chave, usuario=None, perfil="gestante"):
    """Monta uma tela nova DENTRO do painel de conteúdo do dashboard.

    É o caminho de navegação das telas novas desde a integração dentro
    dos dashboards (10/12, a pedido do usuário): a tela abre no
    ``painel_conteudo`` do dashboard que já está na tela — o menu
    inteiro (itens originais + itens novos) fica parado no lugar e
    nada de janela separada só com as telas novas. O dashboard chama
    isto pelo ``mudar_aba("nova-<chave>")``; a chave é validada contra
    o perfil (uma chave do outro perfil cai na primeira tela permitida
    dele). Retorna a chave montada.

    A antiga classe ``TelaNovas`` (janela separada com Sidebar só das
    telas novas, que obrigava a apertar Sair para voltar aos itens
    originais) foi removida: ela era exatamente o comportamento que o
    usuário rejeitou ("separa a parte de baixo").
    """
    permitidas = telas_do_perfil(perfil)
    if chave not in permitidas:
        chave = permitidas[0]
    corpo = ctk.CTkScrollableFrame(
        painel, fg_color="transparent",
        scrollbar_button_color="#e6c4d1",
        scrollbar_button_hover_color="#d7658a",
    )
    corpo.pack(fill="both", expand=True, padx=6, pady=6)
    _TELAS_POR_CHAVE[chave](corpo, usuario, perfil=perfil)
    # Tela nova sempre começa no topo, de forma explícita: sem isso,
    # trocar de tela estando rolado para baixo parecia um "pulo"
    # para cima no meio da navegação.
    corpo.update_idletasks()
    corpo._parent_canvas.yview_moveto(0)
    # A roda do mouse rola esta página mesmo com o cursor parado fora
    # do conteúdo (ex.: no menu lateral): registra o quadro como
    # ativo para o fallback do handler global.
    definir_quadro_ativo(corpo)
    # No Windows a roda vai para o widget com foco; deixar o foco no
    # quadro de conteúdo faz o handler nativo do CustomTkinter rolar
    # também quando o cursor está sobre o conteúdo.
    try:
        corpo.focus_set()
    except Exception:
        pass
    return chave
