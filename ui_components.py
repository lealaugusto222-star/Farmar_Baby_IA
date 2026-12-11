from collections.abc import Callable, Sequence
from functools import lru_cache
from importlib.metadata import PackageNotFoundError, distribution
import os

import customtkinter as ctk
from PIL import Image, ImageChops, ImageDraw, ImageFont

import theme
from theme import GradientFrame, card_flutuante

theme.instalar_tema()


_ICON_GLYPHS = {
    "envelope": "\uf0e0",
    "lock": "\uf023",
    "eye": "\uf06e",
    "eye-slash": "\uf070",
    "user": "\uf007",
    "phone": "\uf095",
    "calendar": "\uf073",
    "key": "\uf084",
    "shield": "\uf3ed",
    "home": "\uf015",
    "book": "\uf02d",
    "comments": "\uf086",
    "heartbeat": "\uf21e",
    "users": "\uf0c0",
    "exclamation-triangle": "\uf071",
    "calendar-check": "\uf274",
    "sign-out": "\uf2f5",
    "search": "\uf002",
}
_ICON_FONT = (
    "fontawesome-free/static/fontawesome_free/webfonts/fa-solid-900.ttf"
)


def aplicar_mascara_digitos(event, campo, grupos, separador="/"):
    """Formata grupos numéricos com separador durante a digitação."""
    if event.keysym in ("BackSpace", "Delete", "Left", "Right"):
        return

    texto = campo.get()
    cursor = event.widget.index("insert")
    digitos_antes = sum(caractere.isdigit() for caractere in texto[:cursor])
    digitos = "".join(caractere for caractere in texto if caractere.isdigit())

    texto_formatado = ""
    inicio = 0
    for tamanho in grupos:
        if inicio >= len(digitos):
            break
        if inicio:
            texto_formatado += separador
        texto_formatado += digitos[inicio:inicio + tamanho]
        inicio += tamanho

    campo.delete(0, "end")
    campo.insert(0, texto_formatado)

    if digitos_antes == 0:
        cursor_formatado = 0
    elif digitos_antes >= len(digitos):
        cursor_formatado = len(texto_formatado)
    else:
        vistos = 0
        cursor_formatado = len(texto_formatado)
        for indice, caractere in enumerate(texto_formatado):
            if caractere.isdigit():
                vistos += 1
                if vistos == digitos_antes:
                    cursor_formatado = indice + 1
                    break

    event.widget.icursor(cursor_formatado)


def preparar_logo(caminho, altura_desejada):
    """Recorta margens claras do logo e calcula seu tamanho proporcional."""
    imagem = Image.open(caminho).convert("RGBA")
    fundo = Image.new("RGBA", imagem.size, (255, 255, 255, 255))
    fundo.alpha_composite(imagem)
    imagem = fundo.convert("RGB")
    diferenca = ImageChops.difference(
        imagem,
        Image.new("RGB", imagem.size, (255, 255, 255)),
    )
    caixa = diferenca.convert("L").point(
        lambda pixel: 255 if pixel > 15 else 0
    ).getbbox()
    if caixa:
        imagem = imagem.crop(caixa)
    proporcao = imagem.width / imagem.height
    return imagem, int(altura_desejada * proporcao), altura_desejada


class PainelInstitucional(ctk.CTkFrame):
    """Painel de marca compartilhado pelas telas de acesso e cadastro."""

    def __init__(self, master, mensagem):
        super().__init__(master, fg_color=theme.SUPERFICIE, corner_radius=0)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        conteudo = ctk.CTkFrame(self, fg_color="transparent")
        conteudo.grid(row=1, column=0, sticky="ew", padx=24, pady=24)
        conteudo.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            conteudo,
            text="CUIDADO QUE ACOLHE",
            font=("Segoe UI", 10, "bold"),
            text_color=theme.MARCA,
        ).pack(pady=(0, 14))

        altura_logo = min(
            max(int(master.winfo_screenheight() * 0.16), 135),
            185,
        )
        caminho_logo = os.path.join(
            os.path.dirname(__file__),
            "foto_login.png",
        )
        try:
            imagem, largura, altura = preparar_logo(
                caminho_logo,
                altura_logo,
            )
            self.imagem_logo = ctk.CTkImage(
                light_image=imagem,
                dark_image=imagem,
                size=(largura, altura),
            )
            ctk.CTkLabel(
                conteudo,
                image=self.imagem_logo,
                text="",
            ).pack(pady=(0, 12))
        except FileNotFoundError:
            ctk.CTkLabel(
                conteudo,
                text="FARMAR BABY",
                font=("Arial", 22, "bold"),
                text_color="#b84f73",
            ).pack(pady=(12, 24))

        ctk.CTkLabel(
            conteudo,
            text="Cuidando de quem\ngera o futuro.",
            font=("Segoe UI", 22, "bold"),
            text_color=theme.TEXTO,
            justify="center",
        ).pack(pady=(4, 8))
        ctk.CTkLabel(
            conteudo,
            text=mensagem,
            font=("Segoe UI", 13),
            text_color=theme.TEXTO_SUTIL,
            justify="center",
            wraplength=310,
        ).pack()


def montar_layout_acesso(master, mensagem):
    """Layout das telas de acesso: fundo off-white em degradê e um único
    card branco centralizado (≈86% da janela) com marca e formulário.

    Retorna ``(painel_principal, painel_institucional, painel_formulario)``.
    """
    painel_principal = GradientFrame(master)
    painel_principal.pack(fill="both", expand=True)

    card = card_flutuante(painel_principal, relwidth=0.86, relheight=0.86)
    card.grid_rowconfigure(0, weight=1)
    card.grid_columnconfigure(0, weight=4, minsize=260)
    card.grid_columnconfigure(2, weight=6, minsize=400)

    painel_institucional = PainelInstitucional(card, mensagem=mensagem)
    painel_institucional.grid(
        row=0, column=0, sticky="nsew", padx=(24, 0), pady=24
    )
    ctk.CTkFrame(card, width=1, fg_color=theme.BORDA, corner_radius=0).grid(
        row=0, column=1, sticky="ns", pady=48
    )
    painel_formulario = ctk.CTkFrame(
        card, fg_color=theme.SUPERFICIE, corner_radius=0
    )
    painel_formulario.grid(
        row=0, column=2, sticky="nsew", padx=(0, 24), pady=24
    )
    painel_formulario.grid_rowconfigure(0, weight=1)
    painel_formulario.grid_columnconfigure(0, weight=1)
    return painel_principal, painel_institucional, painel_formulario


class Sidebar(ctk.CTkFrame):
    """Navegação lateral de marca com identidade, perfil e ação de saída."""

    def __init__(
        self,
        master,
        nome_usuario,
        perfil,
        itens: Sequence[tuple[str, str, str, Callable[[], None]]],
        comando_sair: Callable[[], None],
        accent_color="#d7658a",
        hover_color="#fbe7ef",
        largura=238,
    ):
        super().__init__(
            master,
            width=largura,
            fg_color="#f8eaf0",
            corner_radius=0,
        )
        self.pack_propagate(False)
        self.accent_color = accent_color
        self.hover_color = hover_color
        self.buttons = {}

        marca = ctk.CTkFrame(self, fg_color="transparent")
        marca.pack(fill="x", padx=18, pady=(24, 20))
        caminho_logo = os.path.join(
            os.path.dirname(__file__),
            "foto_login.png",
        )
        try:
            imagem, largura, altura = preparar_logo(caminho_logo, 42)
            self.imagem_logo = ctk.CTkImage(
                light_image=imagem,
                dark_image=imagem,
                size=(largura, altura),
            )
            ctk.CTkLabel(
                marca,
                image=self.imagem_logo,
                text="",
            ).pack(anchor="w", pady=(0, 8))
        except FileNotFoundError:
            ctk.CTkLabel(
                marca,
                text="FARMAR BABY",
                font=("Arial", 17, "bold"),
                text_color="#b84f73",
            ).pack(anchor="w", pady=(0, 8))

        ctk.CTkLabel(
            marca,
            text="Cuidado que acolhe",
            font=("Segoe UI", 11),
            text_color=theme.TEXTO_SUTIL,
            anchor="w",
        ).pack(fill="x")
        ctk.CTkFrame(
            self,
            height=1,
            fg_color=theme.BORDA,
        ).pack(fill="x", padx=18, pady=(0, 16))

        navegacao = ctk.CTkFrame(self, fg_color="transparent")
        navegacao.pack(fill="x", padx=12)
        for chave, rotulo, icone, comando in itens:
            botao = ctk.CTkButton(
                navegacao,
                text=rotulo,
                image=icon_image(icone, "#9e536c", 17),
                compound="left",
                anchor="w",
                height=46,
                font=("Segoe UI", 14, "bold"),
                fg_color="transparent",
                text_color=theme.TEXTO_SECUNDARIO,
                hover_color=hover_color,
                command=comando,
            )
            botao.pack(fill="x", pady=3)
            self.buttons[chave] = botao

        perfil_box = ctk.CTkFrame(
            self,
            fg_color=theme.FUNDO_TOPO,
            border_color=theme.BORDA,
            border_width=1,
            corner_radius=14,
        )
        self.nome_label = ctk.CTkLabel(
            perfil_box,
            text=(nome_usuario or "Usuário"),
            font=("Segoe UI", 14, "bold"),
            text_color=theme.TEXTO,
            anchor="w",
            wraplength=240,
        )
        self.nome_label.pack(fill="x", padx=12, pady=(10, 0))
        self.perfil_label = ctk.CTkLabel(
            perfil_box,
            text=perfil,
            font=("Segoe UI", 12),
            text_color=theme.TEXTO_SUTIL,
            anchor="w",
        )
        self.perfil_label.pack(fill="x", padx=12, pady=(0, 10))

        self.btn_sair = ctk.CTkButton(
            self,
            text="Sair",
            image=icon_image("sign-out", "#9e536c", 16),
            compound="left",
            anchor="w",
            height=44,
            font=("Segoe UI", 14, "bold"),
            fg_color="transparent",
            text_color=theme.TEXTO_SECUNDARIO,
            hover_color=hover_color,
            command=comando_sair,
        )
        self.btn_sair.pack(side="bottom", fill="x", padx=12, pady=(0, 18))
        perfil_box.pack(side="bottom", fill="x", padx=14, pady=(12, 8))

    def set_active(self, chave):
        """Destaca o item atualmente selecionado."""
        for nome, botao in self.buttons.items():
            ativo = nome == chave
            botao.configure(
                fg_color=self.accent_color if ativo else "transparent",
                text_color="white" if ativo else theme.TEXTO_SECUNDARIO,
            )


# Quadro rolável "ativo" (a página atual): usado como fallback da roda
# do mouse quando o cursor não está sobre nenhum quadro rolável (ex.:
# parado no menu lateral). Registrado por telas_novas.montar_tela_nova();
# a referência é conferida com winfo_exists() antes de usar, então
# quadros destruídos (troca de tela) nunca são rolados.
_QUADRO_ATIVO = None


def definir_quadro_ativo(quadro):
    """Registra o CTkScrollableFrame da página atual (ou None)."""
    global _QUADRO_ATIVO
    _QUADRO_ATIVO = quadro


def instalar_rolagem_sob_cursor(janela):
    """Faz a roda do mouse rolar o CTkScrollableFrame sob o cursor.

    Por que existe: no Windows o evento <MouseWheel> do Tk vai para o
    widget que está com o foco do teclado, não para o widget sob o
    cursor (é o comportamento documentado do Tk no Windows — o próprio
    matplotlib comenta isso em _backend_tk.py). O CustomTkinter decide
    se rola olhando ``event.widget``: depois de clicar num botão do
    menu lateral, o foco fica no botão, então a roda não rolava mais o
    conteúdo — a tela parecia travada no topo. No Linux (X11) o evento
    já vai para o widget sob o cursor, então lá nada muda.

    O handler é global (bind_all) e só age quando o handler do
    CustomTkinter NÃO agiria: o widget sob o cursor está dentro de um
    CTkScrollableFrame, mas o widget do evento (foco) não está dentro
    de nenhum. Assim nunca há rolagem dupla. Caixas de texto, sliders
    e barras de rolagem continuam com o comportamento próprio deles.
    Vale para as telas novas e para os dois dashboards, que usam o
    mesmo CTkScrollableFrame.

    Fallback (correção do pulo que persistiu no Windows mesmo com o
    handler acima): quando o cursor NÃO está sobre nenhum quadro
    rolável — o caso do vídeo do usuário, com o mouse parado sobre o
    menu lateral enquanto ele rolava a roda — a roda passa a rolar a
    página atual (o quadro ativo registrado, ou o único quadro rolável
    visível na janela). Sem isso, rolar com o mouse no menu não fazia
    nada e a tela parecia travada no topo. O fallback nunca age quando
    o cursor (ou o foco) está sobre um campo de entrada, para não
    roubar a rolagem de um texto/campo que o usuário está usando.
    """
    import tkinter as _tk

    def _quadro_de(widget):
        atual = widget
        while atual is not None:
            if isinstance(
                atual, (ctk.CTkTextbox, ctk.CTkSlider, ctk.CTkScrollbar)
            ):
                return None
            if isinstance(atual, ctk.CTkScrollableFrame):
                return atual
            atual = getattr(atual, "master", None)
        return None

    def _eh_entrada(widget):
        """True se o widget for (ou estiver dentro de) um campo de
        entrada: texto, slider, barra de rolagem, campo ou combo. Sobre
        esses widgets a roda não rola a página (nem pelo fallback)."""
        atual = widget
        while atual is not None:
            if isinstance(
                atual,
                (
                    ctk.CTkTextbox,
                    ctk.CTkSlider,
                    ctk.CTkScrollbar,
                    ctk.CTkEntry,
                    ctk.CTkComboBox,
                ),
            ):
                return True
            atual = getattr(atual, "master", None)
        return False

    def _quadro_ativo_valido():
        """O quadro registrado, se existir e ainda puder rolar."""
        global _QUADRO_ATIVO
        quadro = _QUADRO_ATIVO
        if quadro is None:
            return None
        try:
            if not quadro.winfo_exists():
                _QUADRO_ATIVO = None
                return None
            if quadro._parent_canvas.yview() == (0.0, 1.0):
                return None
        except Exception:
            return None
        return quadro

    def _quadro_visivel_unico():
        """O único CTkScrollableFrame visível e rolável da janela, se
        houver exatamente um. Sem registro explícito, é ele a página
        atual (vale para abas dos dashboards que usam quadro rolável)."""
        achados = []

        def visitar(widget):
            try:
                filhos = widget.winfo_children()
            except Exception:
                return
            for filho in filhos:
                if isinstance(filho, ctk.CTkScrollableFrame):
                    try:
                        if (
                            filho._parent_frame.winfo_ismapped()
                            and filho._parent_canvas.yview() != (0.0, 1.0)
                        ):
                            achados.append(filho)
                    except Exception:
                        pass
                visitar(filho)

        visitar(janela)
        return achados[0] if len(achados) == 1 else None

    def _ao_rodar(evento):
        try:
            sob_cursor = janela.winfo_containing(
                evento.x_root, evento.y_root
            )
        except Exception:
            sob_cursor = None
        if sob_cursor is None:
            # Sem posição do cursor no evento: tenta o fallback.
            pass
        elif _eh_entrada(sob_cursor):
            return
        if _eh_entrada(getattr(evento, "widget", None)):
            return
        quadro = _quadro_de(sob_cursor) if sob_cursor is not None else None
        if quadro is None:
            # Fallback: a roda rola a página atual mesmo com o cursor
            # fora do conteúdo (ex.: parado no menu lateral) ou sem a
            # posição do cursor no evento. Sem ele, nesses casos nada
            # rolava e a tela parecia travada no topo.
            quadro = _quadro_ativo_valido() or _quadro_visivel_unico()
        if quadro is None:
            return
        # Se o widget do evento já está dentro de algum quadro rolável,
        # o handler do CustomTkinter já rola; não duplicar.
        if _quadro_de(getattr(evento, "widget", None)) is not None:
            return
        try:
            canvas = quadro._parent_canvas
            if not canvas.winfo_exists():
                return
        except Exception:
            return
        delta = getattr(evento, "delta", 0)
        if delta:
            # Windows: <MouseWheel>, mesma quantidade do CustomTkinter
            # (-int(delta/6) unidades).
            if evento.state & 0x1:  # Shift: rolagem horizontal
                if canvas.xview() != (0.0, 1.0):
                    canvas.xview("scroll", -int(delta / 6), "units")
            elif canvas.yview() != (0.0, 1.0):
                canvas.yview("scroll", -int(delta / 6), "units")
        elif getattr(evento, "num", None) == 4:
            canvas.yview_scroll(-1, "units")
        elif getattr(evento, "num", None) == 5:
            canvas.yview_scroll(1, "units")

    janela.bind_all("<MouseWheel>", _ao_rodar, add=True)
    janela.bind_all("<Button-4>", _ao_rodar, add=True)
    janela.bind_all("<Button-5>", _ao_rodar, add=True)


@lru_cache(maxsize=1)
def _icon_font_path():
    try:
        font_path = distribution("fontawesome-free").locate_file(_ICON_FONT)
    except PackageNotFoundError as erro:
        raise RuntimeError(
            "Instale as dependências do projeto com "
            "'python -m pip install -r requirements.txt'."
        ) from erro

    if not font_path.is_file():
        raise RuntimeError(f"Arquivo de ícones não encontrado: {font_path}")
    return str(font_path)


@lru_cache(maxsize=32)
def _render_icon(name, color, size):
    if name not in _ICON_GLYPHS:
        raise ValueError(f"Ícone não suportado: {name}")

    scale = 4
    image = Image.new("RGBA", (size * scale, size * scale), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype(_icon_font_path(), size * scale)
    draw.text(
        (size * scale / 2, size * scale / 2),
        _ICON_GLYPHS[name],
        font=font,
        fill=color,
        anchor="mm",
    )
    return image


def icon_image(name, color="#667085", size=20):
    """Renderiza um glifo vetorial em alta resolução para o CustomTkinter."""
    return ctk.CTkImage(
        light_image=_render_icon(name, color, size),
        dark_image=_render_icon(name, color, size),
        size=(size, size),
    )


class IconEntry(ctk.CTkFrame):
    """Campo de entrada com ícone e borda de foco integrados."""

    def __init__(
        self,
        master,
        icon,
        placeholder_text,
        width=380,
        height=50,
        **entry_options,
    ):
        super().__init__(
            master,
            width=width,
            height=height,
            fg_color=theme.SUPERFICIE,
            border_color=theme.BORDA,
            border_width=1,
            corner_radius=theme.RAIO_CAMPO,
        )
        self.grid_propagate(False)
        self.grid_columnconfigure(1, weight=1)

        self.icon_label = ctk.CTkLabel(
            self,
            text="",
            image=icon_image(icon, "#8492a6", 18),
            width=42,
        )
        self.icon_label.grid(row=0, column=0, sticky="ns")
        self.entry = ctk.CTkEntry(
            self,
            placeholder_text=placeholder_text,
            border_width=0,
            corner_radius=0,
            fg_color="transparent",
            text_color=theme.TEXTO,
            placeholder_text_color=theme.TEXTO_PLACEHOLDER,
            **entry_options,
        )
        self.entry.grid(row=0, column=1, sticky="nsew", padx=(0, 12))
        self.entry.bind("<FocusIn>", self._focus_in)
        self.entry.bind("<FocusOut>", self._focus_out)

    def _focus_in(self, _event):
        self.configure(border_color="#d7658a", border_width=2)

    def _focus_out(self, _event):
        self.configure(border_color=theme.BORDA, border_width=1)

    def get(self):
        return self.entry.get()

    def delete(self, first, last=None):
        self.entry.delete(first, last)

    def insert(self, index, string):
        self.entry.insert(index, string)

    def bind(self, sequence=None, command=None, add=None):
        if hasattr(self, "entry"):
            return self.entry.bind(
                sequence,
                command,
                "+" if add is None else add,
            )
        return super().bind(sequence, command, add)

    def focus_set(self):
        if self.winfo_exists() and hasattr(self, "entry") and self.entry.winfo_exists():
            self.entry.focus_set()


class PasswordField(ctk.CTkFrame):
    """Campo de senha com ícone ocular e revelação temporária ou fixada."""

    def __init__(
        self,
        master,
        placeholder_text="Senha",
        width=380,
        height=50,
    ):
        super().__init__(
            master,
            width=width,
            height=height,
            fg_color=theme.SUPERFICIE,
            border_color=theme.BORDA,
            border_width=1,
            corner_radius=theme.RAIO_CAMPO,
        )
        self.grid_propagate(False)
        self.grid_columnconfigure(1, weight=1)
        self._hovered = False
        self._pinned = False
        self._visible = False

        self.icon_label = ctk.CTkLabel(
            self,
            text="",
            image=icon_image("lock", "#8492a6", 18),
            width=42,
        )
        self.icon_label.grid(row=0, column=0, sticky="ns")
        self.entry = ctk.CTkEntry(
            self,
            placeholder_text=placeholder_text,
            show="*",
            border_width=0,
            corner_radius=0,
            fg_color="transparent",
            text_color=theme.TEXTO,
            placeholder_text_color=theme.TEXTO_PLACEHOLDER,
        )
        self.entry.grid(row=0, column=1, sticky="nsew")
        self.eye_button = ctk.CTkButton(
            self,
            text="",
            image=icon_image("eye-slash", "#8492a6", 18),
            width=42,
            height=42,
            fg_color="transparent",
            hover_color="#f8eef2",
            command=self._toggle_pinned,
        )
        self.eye_button.grid(row=0, column=2, padx=(0, 4), pady=3)

        self.entry.bind("<FocusIn>", self._focus_in)
        self.entry.bind("<FocusOut>", self._focus_out)
        self.eye_button.bind("<Enter>", self._pointer_enter)
        self.eye_button.bind("<Leave>", self._pointer_leave)
        self.eye_button.bind("<FocusIn>", self._focus_in)
        self.eye_button.bind("<FocusOut>", self._focus_out)
        self._set_entry_visibility()

    def _set_entry_visibility(self):
        self._visible = self._pinned or self._hovered
        self.entry.configure(show="" if self._visible else "*")
        self.eye_button.configure(
            image=icon_image(
                "eye" if self._visible else "eye-slash",
                "#d7658a" if self._visible else "#8492a6",
                18,
            )
        )

    def _toggle_pinned(self):
        self._pinned = not self._pinned
        self._set_entry_visibility()

    def _pointer_enter(self, _event):
        self._hovered = True
        self._set_entry_visibility()

    def _pointer_leave(self, _event):
        self._hovered = False
        self._set_entry_visibility()

    def _focus_in(self, _event):
        self.configure(border_color="#d7658a", border_width=2)

    def _focus_out(self, _event):
        self.configure(border_color=theme.BORDA, border_width=1)

    def get(self):
        return self.entry.get()

    def bind(self, sequence=None, command=None, add=None):
        if hasattr(self, "entry"):
            return self.entry.bind(
                sequence,
                command,
                "+" if add is None else add,
            )
        return super().bind(sequence, command, add)

    def focus_set(self):
        if self.winfo_exists() and hasattr(self, "entry") and self.entry.winfo_exists():
            self.entry.focus_set()
