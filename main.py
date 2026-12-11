import customtkinter as ctk

import theme
from ui_components import instalar_rolagem_sob_cursor

theme.instalar_tema()


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Farmar Baby - Sistema de Gestão de Gestação")
        ctk.set_appearance_mode("Light")  # Força o tema claro para combinar com a logo branca/rosa

        # Janela redimensionável, com tamanho mínimo para o layout não quebrar
        self.geometry("750x550")
        self.minsize(750, 550)
        self.resizable(True, True)

        # Abre ocupando a tela inteira, seja qual for o monitor
        self.after(0, self.maximizar)

        # Roda do mouse rola o quadro sob o cursor mesmo quando o foco
        # está num botão do menu (no Windows o <MouseWheel> vai para o
        # widget com foco, e o conteúdo parecia travado no topo).
        instalar_rolagem_sob_cursor(self)

        # Inicia o programa direto na tela de login
        self.usuario_atual = None
        self.perfil_atual = "gestante"
        self.abrir_login()

    def maximizar(self):
        try:
            self.state("zoomed")              # Windows
        except Exception:
            self.attributes("-zoomed", True)  # Linux

    def limpar_janela(self):
        """Remove todos os componentes antigos da tela para desenhar os novos"""
        for componente in self.winfo_children():
            componente.destroy()

    def abrir_login(self):
        self.limpar_janela()
        from login import TelaLogin
        TelaLogin(self)

    def abrir_cadastro(self):
        self.limpar_janela()
        from cadastro import TelaCadastro
        TelaCadastro(self)

    def abrir_dashboard(self, usuario=None):
        self.usuario_atual = usuario
        self.perfil_atual = "gestante"
        self.limpar_janela()
        from dashboard import TelaDashboard
        TelaDashboard(self, usuario)

    def abrir_dashboard_profissional(self, usuario=None):
        self.usuario_atual = usuario
        self.perfil_atual = "profissional"
        self.limpar_janela()

        # Painel exclusivo do médico/profissional de saúde
        from dashboard_profissional import TelaDashboardProfissional
        TelaDashboardProfissional(self, usuario)

    def abrir_telas_novas(self, tela="diario", usuario=None):
        """Abre as telas novas (branch telas-novas) no padrão existente.

        ``tela`` é a chave de uma das telas de telas_novas.TELAS. O
        perfil atual (guardado em abrir_dashboard /
        abrir_dashboard_profissional) é passado para TelaNovas, que
        mostra SÓ as telas daquele perfil; uma chave inválida para o
        perfil cai na primeira tela permitida dele. O botão Sair da
        janela de telas novas volta para o dashboard de origem.
        """
        if usuario is not None:
            self.usuario_atual = usuario
        self.limpar_janela()
        from telas_novas import TelaNovas
        TelaNovas(
            self,
            tela_inicial=tela,
            usuario=self.usuario_atual,
            voltar=self.voltar_para_dashboard,
            perfil=self.perfil_atual,
        )

    def voltar_para_dashboard(self):
        if self.perfil_atual == "profissional":
            self.abrir_dashboard_profissional(self.usuario_atual)
        else:
            self.abrir_dashboard(self.usuario_atual)


if __name__ == "__main__":
    app = App() 
    app.mainloop()