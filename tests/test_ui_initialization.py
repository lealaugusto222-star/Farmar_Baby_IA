from datetime import date, datetime, timedelta

import customtkinter as ctk

from cadastro import TelaCadastro
from config_database import DatabaseConnectionError
from dashboard import TelaDashboard
from dashboard_profissional import TelaDashboardProfissional
from config_database import DatabaseConnectionError
from login import TelaLogin
from main import App
from ui_components import IconEntry, PasswordField


class RepositorioGestanteSimulado:
    def __init__(self):
        self.medicoes = []
        self.diarios = []
        self.feedbacks = []
        self.tarefas = [{
            "id_tarefa": 14,
            "id_usuario": 7,
            "descricao": "Agendar consulta pré-natal",
            "prazo": None,
            "concluida": False,
        }]
        self.gestacao = {
            "id": 18,
            "data_provavel_parto": date(2027, 1, 31),
            "data_provavel_concepcao": date(2026, 5, 10),
            "tipo_sanguineo": "O+",
        }

    def obter_gestacao_usuario(self, usuario_id):
        assert usuario_id == 7
        return self.gestacao

    def listar_sinais_vitais_usuario(self, usuario_id):
        assert usuario_id == 7
        return list(self.medicoes)

    def listar_consultas_gestante(self, usuario_id):
        assert usuario_id == 7
        return []

    def listar_vacinas_gestante(self, usuario_id):
        assert usuario_id == 7
        return []

    def listar_registros_diario(self, usuario_id):
        assert usuario_id == 7
        return [
            {
                **diario,
                "id_diario": indice,
                "id_usuario": usuario_id,
                "sintomas": [
                    {"id": sintoma_id, "nome": "Náuseas", "categoria": "Comum"}
                    for sintoma_id in diario["sintomas"]
                ],
            }
            for indice, diario in enumerate(self.diarios, start=1)
        ]

    def listar_sintomas(self):
        return [{"id_sintoma": 1, "nome": "Náuseas", "categoria": "Comum"}]

    def listar_tarefas_gestante(self, usuario_id):
        assert usuario_id == 7
        return [tarefa.copy() for tarefa in self.tarefas]

    def listar_orientacoes_gestante(self, usuario_id):
        assert usuario_id == 7
        return []

    def listar_conteudos_educativos(self, trimestre=None):
        return [{
            "id_conteudo": 3,
            "titulo": "Cuidado no pré-natal",
            "resumo": "Material educativo.",
            "trimestre_alvo": trimestre,
            "fonte": None,
        }]

    def salvar_registro_diario(self, **valores):
        self.diarios.append(valores)
        return len(self.diarios)

    def alternar_tarefa_gestante(self, usuario_id, tarefa_id):
        assert usuario_id == 7
        tarefa = next(
            item for item in self.tarefas if item["id_tarefa"] == tarefa_id
        )
        tarefa["concluida"] = not tarefa["concluida"]
        return tarefa.copy()

    def registrar_feedback_conteudo(self, usuario_id, conteudo_id, util):
        self.feedbacks.append((usuario_id, conteudo_id, util))

    def registrar_sinais_vitais(self, **valores):
        self.medicoes.append({
            "id": len(self.medicoes) + 1,
            "data_hora": datetime.now(),
            "dia_semana": "segunda",
            "origem": "Manual",
            **valores,
        })


class RepositorioProfissionalSimulado:
    def __init__(self):
        self.consultas = [{
            "id": 11,
            "paciente_id": 7,
            "paciente": "Ana Souza",
            "data_consulta": date.today(),
            "horario": "09:00",
            "situacao": "agendado",
            "endereco": "Rua Central, 10",
            "bairro": "Centro",
            "municipio": "Recife",
            "cidade": "Recife",
            "observacoes": None,
        }]
        self.agendamentos = []
        self.orientacoes_enviadas = []
        self.paciente = {
            "id": 7,
            "nome": "Ana Souza",
            "email": "ana@example.com",
            "telefone": "11987654321",
            "data_nasc": date(1995, 5, 10),
            "gestacao_id": 18,
            "data_provavel_parto": date(2027, 1, 31),
            "data_provavel_concepcao": date(2026, 5, 10),
            "sinais_registrados_em": datetime.now(),
            "bpm": 78,
            "pa_sis": 120,
            "pa_dia": 80,
            "spo2": 98,
            "temp": 36.6,
            "proxima_consulta": date.today(),
        }
        self.local = {
            "id": 4,
            "endereco": "Rua Central, 10",
            "bairro": "Centro",
            "municipio": "Recife",
            "cidade": "Recife",
        }

    def listar_pacientes_profissional(self, profissional_id):
        assert profissional_id == 9
        return [self.paciente.copy()]

    def listar_consultas_profissional(self, profissional_id):
        assert profissional_id == 9
        return list(self.consultas)

    def listar_alertas_profissional(self, profissional_id):
        assert profissional_id == 9
        return []

    def obter_resumo_gestantes_profissional(self, profissional_id):
        assert profissional_id == 9
        return [{
            "id_usuario": 7,
            "nome": "Ana Souza",
            "trimestre": 2,
            "sintoma": "Náuseas",
            "frequencia": 2,
        }]

    def listar_orientacoes_gestante(self, gestante_id):
        assert gestante_id == 7
        return []

    def salvar_orientacao_profissional(self, gestante_id, profissional_id, texto):
        self.orientacoes_enviadas.append((gestante_id, profissional_id, texto))

    def listar_locais(self):
        return [self.local.copy()]

    def agendar_consulta(self, **valores):
        self.agendamentos.append(valores)
        return len(self.agendamentos) + 11

    def resolver_alerta_profissional(self, alerta_id, profissional_id):
        del alerta_id, profissional_id


def _textos_rotulados(widget):
    textos = []
    if isinstance(widget, ctk.CTkLabel):
        textos.append(widget.cget("text"))
    for filho in widget.winfo_children():
        textos.extend(_textos_rotulados(filho))
    return textos


def _widgets_de_tipo(widget, tipo):
    encontrados = [widget] if isinstance(widget, tipo) else []
    for filho in widget.winfo_children():
        encontrados.extend(_widgets_de_tipo(filho, tipo))
    return encontrados


def test_cadastro_screen_initializes_and_destroys():
    janela = App()
    janela.withdraw()

    try:
        janela.limpar_janela()
        tela_cadastro = TelaCadastro(janela)
        janela.update_idletasks()

        assert tela_cadastro.nome.entry.winfo_exists()
        assert tela_cadastro.email.entry.winfo_exists()
        assert tela_cadastro.senha.entry.winfo_exists()
        assert tela_cadastro.perfil_selecionado.get() == "gestante"
        assert not tela_cadastro.campo_autorizacao.grid_info()

        tela_cadastro.painel_principal.destroy()
        assert not tela_cadastro.painel_principal.winfo_exists()
    finally:
        for callback in janela.tk.call("after", "info"):
            janela.after_cancel(callback)
        janela.destroy()


def test_screens_and_ui_components_initialize_and_destroy(monkeypatch):
    janela = App()
    janela.geometry("1100x720")
    janela.withdraw()

    try:
        janela.limpar_janela()
        tela_login = TelaLogin(janela)
        componentes = ctk.CTkFrame(janela)
        campo_email = IconEntry(
            componentes,
            icon="envelope",
            placeholder_text="E-mail",
        )
        campo_senha = PasswordField(componentes)
        campo_email.pack()
        campo_senha.pack()

        binding_original = campo_email.entry._entry.bind("<FocusIn>")
        campo_email.bind("<FocusIn>", lambda event: None)
        binding_complementado = campo_email.entry._entry.bind("<FocusIn>")
        assert binding_original in binding_complementado

        binding_original_senha = campo_senha.entry._entry.bind("<FocusIn>")
        campo_senha.bind("<FocusIn>", lambda event: None)
        binding_complementado_senha = campo_senha.entry._entry.bind("<FocusIn>")
        assert binding_original_senha in binding_complementado_senha

        janela.update_idletasks()
        assert tela_login.usuario.entry.winfo_exists()
        assert tela_login.senha.entry.winfo_exists()
        assert campo_email.entry.winfo_exists()
        assert campo_senha.entry.winfo_exists()

        janela.after_cancel(tela_login._focus_after_id)
        tela_login.painel_principal.destroy()
        componentes.destroy()

        tela_cadastro = TelaCadastro(janela)
        janela.update_idletasks()

        assert tela_cadastro.nome.entry.winfo_exists()
        assert tela_cadastro.email.entry.winfo_exists()
        assert tela_cadastro.telefone.entry.winfo_exists()
        assert tela_cadastro.data_nasc.entry.winfo_exists()
        assert tela_cadastro.senha.entry.winfo_exists()
        assert tela_cadastro.conf_senha.entry.winfo_exists()
        assert tela_cadastro.perfil_selecionado.get() == "gestante"
        assert str(tela_cadastro.botao_perfil_profissional.cget("state")) == "normal"
        assert not tela_cadastro.campo_autorizacao.grid_info()

        tela_cadastro.selecionar_perfil("profissional")
        janela.update_idletasks()
        assert tela_cadastro.perfil_selecionado.get() == "profissional"
        assert tela_cadastro.codigo_autorizacao.entry.winfo_exists()
        assert tela_cadastro.campo_autorizacao.grid_info()

        tela_cadastro.selecionar_perfil("profissional")
        assert tela_cadastro.perfil_selecionado.get() == "profissional"
        tela_cadastro.selecionar_perfil("gestante")
        assert tela_cadastro.perfil_selecionado.get() == "gestante"
        assert not tela_cadastro.campo_autorizacao.grid_info()
        for campo in (
            tela_cadastro.nome,
            tela_cadastro.email,
            tela_cadastro.telefone,
            tela_cadastro.data_nasc,
            tela_cadastro.senha,
            tela_cadastro.conf_senha,
        ):
            assert campo.entry._entry.bind("<Return>")

        binding_original = tela_cadastro.data_nasc.entry._entry.bind(
            "<KeyRelease>"
        )
        tela_cadastro.data_nasc.bind("<KeyRelease>", lambda event: None)
        binding_complementado = tela_cadastro.data_nasc.entry._entry.bind(
            "<KeyRelease>"
        )
        assert binding_original in binding_complementado

        tela_cadastro.painel_principal.destroy()

        tela_gestante = TelaDashboard(
            janela,
            {"nome": "Ana Souza", "tipo": "gestante"},
        )
        janela.update_idletasks()
        textos_inicio = _textos_rotulados(tela_gestante.painel_conteudo)
        assert "Sem gestação cadastrada" in textos_inicio
        assert "Não informada" in textos_inicio
        assert "68,2" not in textos_inicio
        assert tela_gestante.sidebar.winfo_exists()
        assert tela_gestante.sidebar.buttons["inicio"].cget("text") == "Início"
        assert tela_gestante.sidebar.nome_label.cget("text") == "Ana Souza"
        assert tela_gestante.sidebar.perfil_label.cget("text") == "Gestante"
        assert tela_gestante.sidebar.cget("width") == 300
        assert "Histórico de pressão arterial" in textos_inicio
        assert any("Frequência cardíaca" in texto for texto in textos_inicio)
        assert any("Pressão arterial" in texto for texto in textos_inicio)
        assert any(
            widget.cget("text") == "Reprocessar dados"
            for widget in _widgets_de_tipo(
                tela_gestante.painel_conteudo,
                ctk.CTkButton,
            )
        )
        assert tela_gestante.painel_conteudo.winfo_children()
        assert tela_gestante.btn_sair.winfo_exists()
        assert tela_gestante.sidebar.winfo_children()
        tela_gestante.mudar_aba("caderneta")
        janela.update_idletasks()
        textos_caderneta = _textos_rotulados(tela_gestante.painel_conteudo)
        assert "CONTEÚDO EDUCATIVO GERAL" in textos_caderneta
        assert "31/01/2027" not in textos_caderneta
        assert "Dr. Roberto Silva - 22/10 às 14:00" not in textos_caderneta
        tela_gestante.abrir_item_caderneta(tela_gestante.CADERNETA[0])
        janela.update_idletasks()
        assert any(
            widget
            and widget.cget("text") == "← Voltar"
            for widget in _widgets_de_tipo(
                tela_gestante.painel_conteudo,
                ctk.CTkButton,
            )
        )
        tela_gestante.voltar_caderneta()
        janela.update_idletasks()
        tela_gestante.mudar_aba("diario")
        janela.update_idletasks()
        assert tela_gestante.campo_horas_sono.winfo_exists()
        assert tela_gestante.campo_observacoes_diario.winfo_exists()
        tela_gestante.mudar_aba("evolucao")
        janela.update_idletasks()
        assert any(
            "Insights" == texto
            for texto in _textos_rotulados(tela_gestante.painel_conteudo)
        )
        tela_gestante.mudar_aba("orientacoes")
        janela.update_idletasks()
        assert any(
            "Minhas tarefas" == texto
            for texto in _textos_rotulados(tela_gestante.painel_conteudo)
        )
        tela_gestante.mudar_aba("conteudos")
        janela.update_idletasks()
        assert any(
            "Nenhum conteúdo educativo está disponível no momento." == texto
            for texto in _textos_rotulados(tela_gestante.painel_conteudo)
        )
        tela_gestante.mudar_aba("ia")
        janela.update_idletasks()
        assert tela_gestante.caixa_chat.winfo_exists()
        assert tela_gestante.campo_texto.cget("height") == 46
        botao_envio = next(
            botao
            for botao in _widgets_de_tipo(
                tela_gestante.painel_conteudo,
                ctk.CTkButton,
            )
            if botao.cget("text") == "Enviar"
        )
        assert botao_envio.cget("height") == 46
        tela_gestante.enviar_mensagem("É normal sentir cólicas?")
        texto_chat = tela_gestante.caixa_chat.get("1.0", "end")
        assert "Você" in texto_chat
        assert "Assistente Farmar Baby" in texto_chat
        assert any(
            "não se conecta a um serviço externo de IA" in texto
            for texto in _textos_rotulados(
                tela_gestante.painel_conteudo
            )
        )
        tela_gestante.mudar_aba("monitoramento")
        janela.update_idletasks()
        textos_monitoramento = _textos_rotulados(
            tela_gestante.painel_conteudo
        )
        assert "Sem registro real" in textos_monitoramento
        assert "78 BPM" not in textos_monitoramento
        assert "36,6 °C" not in textos_monitoramento
        tela_gestante.container_geral.destroy()

        tela_profissional = TelaDashboardProfissional(
            janela,
            {"nome": "Dra. Beatriz Lima", "tipo": "profissional"},
        )
        janela.update_idletasks()
        assert tela_profissional.sidebar.winfo_exists()
        assert tela_profissional.btn_pacientes.cget("text") == "Pacientes"
        assert (
            tela_profissional.sidebar.nome_label.cget("text")
            == "Dra. Beatriz Lima"
        )
        assert tela_profissional.sidebar.perfil_label.cget("text") == "Profissional"
        assert tela_profissional.btn_sair.winfo_exists()
        assert tela_profissional.entrada_busca.entry.winfo_exists()
        assert tela_profissional.entrada_busca.entry._entry.bind(
            "<KeyRelease>"
        )
        tela_profissional.mudar_aba("alertas")
        janela.update_idletasks()
        tela_profissional.mudar_aba("agenda")
        janela.update_idletasks()
        tela_profissional.mudar_aba("pacientes")
        janela.update_idletasks()
        tela_profissional.mudar_aba("coletivo")
        janela.update_idletasks()
        assert any(
            "Total de gestantes vinculadas" == texto
            for texto in _textos_rotulados(tela_profissional.painel_conteudo)
        )
        assert any(
            "Ranking de sintomas registrados" == texto
            for texto in _textos_rotulados(tela_profissional.painel_conteudo)
        )
        tela_profissional.container_geral.destroy()
    finally:
        for callback in janela.tk.call("after", "info"):
            janela.after_cancel(callback)
        janela.destroy()


def test_interactive_dashboards_use_repository_and_destroy_windows(monkeypatch):
    repositorio_gestante = RepositorioGestanteSimulado()
    repositorio_profissional = RepositorioProfissionalSimulado()
    monkeypatch.setattr(
        "dashboard.RepositorioEngajamento",
        lambda: repositorio_gestante,
    )
    monkeypatch.setattr(
        "dashboard_profissional.RepositorioEngajamento",
        lambda: repositorio_profissional,
    )
    janela = App()
    janela.withdraw()
    try:
        janela.limpar_janela()
        tela_gestante = TelaDashboard(
            janela,
            {
                "nome": "Ana Souza",
                "id": 7,
                "email": "ana@example.com",
                "tipo": "gestante",
            },
        )
        textos_painel = _textos_rotulados(tela_gestante.painel_conteudo)
        assert "31/01/2027" in textos_painel
        assert "Sem sinais vitais registrados" in textos_painel

        tela_gestante.mudar_aba("monitoramento")
        janela.update_idletasks()
        textos_monitoramento = _textos_rotulados(
            tela_gestante.painel_conteudo
        )
        assert "—" in textos_monitoramento
        assert "78 BPM" not in textos_monitoramento
        formulario_medicao = tela_gestante.abrir_formulario_medicao()
        janela.update_idletasks()
        assert formulario_medicao.winfo_exists()
        for campo, valor in (
            ("bpm", "78"),
            ("pa_sistolica", "120"),
            ("pa_diastolica", "80"),
            ("spo2", "98"),
            ("temperatura", "36.6"),
        ):
            tela_gestante.campos_medicao[campo].insert(0, valor)
        botao_salvar = next(
            botao
            for botao in _widgets_de_tipo(
                formulario_medicao,
                ctk.CTkButton,
            )
            if botao.cget("text") == "Salvar registro"
        )
        botao_salvar.invoke()
        janela.update_idletasks()
        assert not formulario_medicao.winfo_exists()
        assert repositorio_gestante.medicoes[-1]["bpm"] == 78
        alertas_urgentes = []
        tela_gestante.abrir_alerta_critico = alertas_urgentes.append
        tela_gestante.mudar_aba("diario")
        tela_gestante.campo_observacoes_diario.insert(
            "1.0",
            "Estou com sangramento vaginal.",
        )
        tela_gestante.campos_sintomas[1][0].set(True)
        tela_gestante.salvar_registro_diario()
        assert repositorio_gestante.diarios[-1]["alerta_critico_acionado"]
        assert repositorio_gestante.diarios[-1]["sintomas"] == [1]
        assert alertas_urgentes
        assert "atendimento médico de urgência" in alertas_urgentes[0]
        tela_gestante.mudar_aba("evolucao")
        janela.update_idletasks()
        assert any(
            texto == "Insights"
            for texto in _textos_rotulados(tela_gestante.painel_conteudo)
        )
        tela_gestante.mudar_aba("orientacoes")
        janela.update_idletasks()
        tarefa = next(
            widget
            for widget in _widgets_de_tipo(
                tela_gestante.painel_conteudo,
                ctk.CTkCheckBox,
            )
            if widget.cget("text") == "Agendar consulta pré-natal"
        )
        tarefa.toggle()
        assert repositorio_gestante.tarefas[0]["concluida"]
        tela_gestante.mudar_aba("conteudos")
        janela.update_idletasks()
        feedback = next(
            widget
            for widget in _widgets_de_tipo(
                tela_gestante.painel_conteudo,
                ctk.CTkButton,
            )
            if widget.cget("text") == "Útil: Sim"
        )
        monkeypatch.setattr("dashboard.messagebox.showinfo", lambda *_args, **_kwargs: None)
        feedback.invoke()
        assert repositorio_gestante.feedbacks == [(7, 3, True)]
        tela_gestante.container_geral.destroy()

        tela_profissional = TelaDashboardProfissional(
            janela,
            {
                "nome": "Dra. Beatriz Lima",
                "id": 9,
                "email": "dra@example.com",
                "tipo": "profissional",
            },
        )
        janela.update_idletasks()
        paciente = tela_profissional.PACIENTES[0]
        detalhes = tela_profissional.abrir_detalhes_paciente(paciente)
        janela.update_idletasks()
        assert detalhes.winfo_exists()
        assert tela_profissional.campo_orientacao_paciente.winfo_exists()
        tela_profissional.campo_orientacao_paciente.insert(
            "1.0",
            "Mantenha os retornos do pré-natal.",
        )
        botao_orientacao = next(
            botao
            for botao in _widgets_de_tipo(detalhes, ctk.CTkButton)
            if botao.cget("text") == "Enviar orientação"
        )
        botao_orientacao.invoke()
        assert repositorio_profissional.orientacoes_enviadas == [
            (7, 9, "Mantenha os retornos do pré-natal.")
        ]
        detalhes.destroy()

        tela_profissional.mudar_aba("coletivo")
        janela.update_idletasks()
        textos_coletivos = _textos_rotulados(tela_profissional.painel_conteudo)
        assert "Total de gestantes vinculadas" in textos_coletivos
        assert "Ranking de sintomas registrados" in textos_coletivos

        tela_profissional.mudar_aba("agenda")
        janela.update_idletasks()
        assert tela_profissional.campo_data_consulta.winfo_exists()
        assert tela_profissional.campo_horario_consulta.winfo_exists()
        assert tela_profissional.seletor_local.winfo_exists()
        assert tela_profissional.campo_data_consulta._entry.bind(
            "<KeyRelease>"
        )
        assert tela_profissional.campo_horario_consulta._entry.bind(
            "<KeyRelease>"
        )
        opcao_paciente = next(iter(tela_profissional.opcoes_paciente))
        tela_profissional.paciente_consulta.set(opcao_paciente)
        opcao_local = next(iter(tela_profissional.opcoes_local))
        tela_profissional.local_consulta.set(opcao_local)
        data_consulta = date.today() + timedelta(days=7)
        tela_profissional.campo_data_consulta.insert(
            0, data_consulta.strftime("%d/%m/%Y")
        )
        tela_profissional.campo_horario_consulta.insert(0, "14:30")
        tela_profissional.agendar_consulta(
            tela_profissional.opcoes_paciente,
            tela_profissional.opcoes_local,
        )
        assert repositorio_profissional.agendamentos[-1] == {
            "paciente_id": 7,
            "profissional_id": 9,
            "gestacao_id": 18,
            "local_id": 4,
            "data_consulta": data_consulta,
            "horario": "14:30",
        }

        tela_profissional.mudar_aba("alertas")
        janela.update_idletasks()
        assert tela_profissional.seletor_filtro_prioridade.winfo_exists()
        tela_profissional.selecionar_prioridade("Alta")
        janela.update_idletasks()
        assert tela_profissional.prioridade_selecionada == "Alta"
        tela_profissional.container_geral.destroy()
    finally:
        for callback in janela.tk.call("after", "info"):
            janela.after_cancel(callback)
        janela.destroy()


def test_professional_dashboard_reports_mysql_failure_without_sqlite(monkeypatch):
    class RepositorioIndisponivel:
        def listar_pacientes_profissional(self, profissional_id):
            del profissional_id
            raise DatabaseConnectionError("conexão indisponível")

    # O dashboard profissional usa RepositorioEngajamento (que herda de
    # RepositorioClinico); o nome RepositorioClinico não existe mais
    # neste módulo, então o mock vai no nome importado de verdade.
    monkeypatch.setattr(
        "dashboard_profissional.RepositorioEngajamento",
        RepositorioIndisponivel,
    )
    janela = App()
    janela.withdraw()
    try:
        janela.limpar_janela()
        tela = TelaDashboardProfissional(
            janela,
            {"id": 9, "nome": "Profissional de teste", "tipo": "profissional"},
        )
        janela.update_idletasks()

        assert tela.erro_dados is not None
        assert "MySQL" in tela.erro_dados
        assert tela.PACIENTES == []
        assert tela.consultas == []
        assert tela.alertas == []
        assert tela.locais == []
        assert tela.erro_dados in _textos_rotulados(tela.painel_conteudo)
        tela.container_geral.destroy()
    finally:
        for callback in janela.tk.call("after", "info"):
            janela.after_cancel(callback)
        janela.destroy()
