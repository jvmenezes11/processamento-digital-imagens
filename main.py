"""
Aplicação de Processamento Digital de Imagens
GUI feita com Tkinter.

Carrega duas imagens (BMP, JPG, PNG), aplica operações de PDI e
exibe / salva o resultado.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import numpy as np
from PIL import Image, ImageTk

import processing as proc

PREVIEW_SIZE = (260, 260)
PREVIEW_BOX = (280, 280)

# ----------------------------------------------------------------------
# Paleta de cores / tema
# ----------------------------------------------------------------------
COLOR_BG = "#191c29"
COLOR_PANEL = "#23273a"
COLOR_PANEL_ALT = "#2e3349"
COLOR_ACCENT = "#8b5cf6"        # roxo
COLOR_ACCENT_DARK = "#6d3fd1"
COLOR_ACCENT2 = "#22d3ee"       # ciano (detalhes/destaques)
COLOR_TEXT = "#eef0f7"
COLOR_TEXT_DIM = "#9098b5"
COLOR_PREVIEW_BG = "#11131c"
COLOR_HEADER = "#15182a"
FONT_FAMILY = "Segoe UI"


# ----------------------------------------------------------------------
# Definição das operações disponíveis
# ----------------------------------------------------------------------
# Cada operação é definida por:
#   func: função em processing.py
#   needs_img2: se precisa da segunda imagem
#   params: lista de parâmetros extras necessários
#   binary: se a operação espera/gera imagem binária (cinza)
OPERATIONS = {
    "-- Selecione uma operação --": None,

    "[Aritmética] a) Soma de duas imagens": {
        "func": proc.add_images, "needs_img2": True, "params": []},
    "[Aritmética] b) Soma de constante (brilho +)": {
        "func": proc.add_constant, "needs_img2": False, "params": ["value"]},
    "[Aritmética] c) Subtração de duas imagens": {
        "func": proc.sub_images, "needs_img2": True, "params": []},
    "[Aritmética] d) Subtração de constante (brilho -)": {
        "func": proc.sub_constant, "needs_img2": False, "params": ["value"]},
    "[Aritmética] e) Multiplicação por constante (contraste)": {
        "func": proc.mul_constant, "needs_img2": False, "params": ["value_float"]},
    "[Aritmética] f) Divisão por constante (contraste)": {
        "func": proc.div_constant, "needs_img2": False, "params": ["value_float"]},

    "[Conversão] Escala de cinza": {
        "func": proc.rgb_to_gray, "needs_img2": False, "params": []},

    "[Geometria] Inverter esquerda-direita (flip horizontal)": {
        "func": proc.flip_horizontal, "needs_img2": False, "params": []},
    "[Geometria] Inverter cima-baixo (flip vertical)": {
        "func": proc.flip_vertical, "needs_img2": False, "params": []},

    "[Combinação] Diferença entre duas imagens": {
        "func": proc.diff_images, "needs_img2": True, "params": []},
    "[Combinação] Blending (combinação linear com alpha)": {
        "func": proc.blend_images, "needs_img2": True, "params": ["alpha"]},
    "[Combinação] Média de duas imagens": {
        "func": proc.average_images, "needs_img2": True, "params": []},

    "[Lógica] AND (imagens binárias)": {
        "func": proc.logic_and, "needs_img2": True, "params": ["threshold"]},
    "[Lógica] OR (imagens binárias)": {
        "func": proc.logic_or, "needs_img2": True, "params": ["threshold"]},
    "[Lógica] XOR (imagens binárias)": {
        "func": proc.logic_xor, "needs_img2": True, "params": ["threshold"]},
    "[Lógica] NOT (imagem binária)": {
        "func": proc.logic_not, "needs_img2": False, "params": ["threshold"]},

    "[Intensidade] Limiarização (threshold)": {
        "func": proc.threshold_image, "needs_img2": False, "params": ["threshold_int"]},
    "[Intensidade] Negativo": {
        "func": proc.negative_image, "needs_img2": False, "params": []},
    "[Intensidade] Equalização de histograma": {
        "func": proc.equalize_histogram, "needs_img2": False, "params": []},

    "[Filtro Passa-Baixa] MAX": {
        "func": proc.max_filter, "needs_img2": False, "params": ["ksize"]},
    "[Filtro Passa-Baixa] MIN": {
        "func": proc.min_filter, "needs_img2": False, "params": ["ksize"]},
    "[Filtro Passa-Baixa] MEAN (média)": {
        "func": proc.mean_filter, "needs_img2": False, "params": ["ksize"]},
    "[Filtro Passa-Baixa] MEDIANA (sal e pimenta)": {
        "func": proc.median_filter, "needs_img2": False, "params": ["ksize"]},
    "[Filtro Passa-Baixa] ORDEM (rank)": {
        "func": proc.order_filter, "needs_img2": False, "params": ["ksize", "rank"]},
    "[Filtro Passa-Baixa] Suavização Conservativa": {
        "func": proc.conservative_smoothing, "needs_img2": False, "params": ["ksize"]},
    "[Filtro Passa-Baixa] Gaussiano": {
        "func": proc.gaussian_filter, "needs_img2": False, "params": ["ksize", "sigma"]},

    "[Filtro Passa-Alta] Prewitt (borda 1ª ordem)": {
        "func": proc.prewitt_edge, "needs_img2": False, "params": []},
    "[Filtro Passa-Alta] Sobel (borda 1ª ordem)": {
        "func": proc.sobel_edge, "needs_img2": False, "params": []},
    "[Filtro Passa-Alta] Laplaciano (borda 2ª ordem)": {
        "func": proc.laplacian_edge, "needs_img2": False, "params": ["use_diag"]},

    "[Morfologia] Dilatação": {
        "func": proc.dilation, "needs_img2": False, "params": ["ksize", "threshold_int"]},
    "[Morfologia] Erosão": {
        "func": proc.erosion, "needs_img2": False, "params": ["ksize", "threshold_int"]},
    "[Morfologia] Abertura": {
        "func": proc.opening, "needs_img2": False, "params": ["ksize", "threshold_int"]},
    "[Morfologia] Fechamento": {
        "func": proc.closing, "needs_img2": False, "params": ["ksize", "threshold_int"]},
    "[Morfologia] Contorno": {
        "func": proc.morphological_contour, "needs_img2": False, "params": ["ksize", "threshold_int"]},

    "[Recorte] Recorte de Região": {
        "func": None, "needs_img2": False, "params": ["crop"], "special": "crop"},

    "[Compressão] Compressão JPEG (quality)": {
        "func": None, "needs_img2": False, "params": ["quality"], "special": "compress"},
}


class ImageSlot(ttk.LabelFrame):
    """Widget para carregar e exibir uma imagem."""

    def __init__(self, master, title):
        super().__init__(master, text=title, padding=10, style="Panel.TLabelframe")
        self.array = None  # numpy array da imagem original
        self.path = None

        preview_box = tk.Frame(self, bg=COLOR_PREVIEW_BG,
                                width=PREVIEW_BOX[0], height=PREVIEW_BOX[1])
        preview_box.grid(row=0, column=0, padx=4, pady=(0, 8))
        preview_box.grid_propagate(False)
        preview_box.columnconfigure(0, weight=1)
        preview_box.rowconfigure(0, weight=1)

        self.canvas_label = tk.Label(preview_box, text="📁\n\nNenhuma imagem\ncarregada",
                                      bg=COLOR_PREVIEW_BG, fg=COLOR_TEXT_DIM,
                                      font=(FONT_FAMILY, 11), justify="center")
        self.canvas_label.grid(row=0, column=0)

        btn_frame = ttk.Frame(self, style="Panel.TFrame")
        btn_frame.grid(row=1, column=0, sticky="ew")

        self.load_btn = ttk.Button(btn_frame, text="📂  Carregar imagem...",
                                    command=self.load_image, style="Accent.TButton")
        self.load_btn.pack(fill="x")

        self.info_label = ttk.Label(self, text="", style="PanelDim.TLabel",
                                     justify="left")
        self.info_label.grid(row=2, column=0, sticky="w", pady=(6, 0))

    def load_image(self):
        path = filedialog.askopenfilename(
            title="Selecione uma imagem",
            filetypes=[("Imagens", "*.bmp *.jpg *.jpeg *.png"),
                       ("Todos os arquivos", "*.*")]
        )
        if not path:
            return
        try:
            self.array = proc.load_image(path)
        except Exception as exc:
            messagebox.showerror("Erro ao carregar imagem", str(exc))
            return
        self.path = path
        self.show_array(self.array)
        h, w = self.array.shape[0], self.array.shape[1]
        ch = self.array.shape[2] if self.array.ndim == 3 else 1
        self.info_label.config(
            text=f"{path.split('/')[-1]}\nDimensões: {w} x {h}  | Canais: {ch}")

    def show_array(self, array):
        pil_img = proc.array_to_pil(array)
        pil_img = pil_img.copy()
        pil_img.thumbnail(PREVIEW_SIZE)
        tk_img = ImageTk.PhotoImage(pil_img)
        self.canvas_label.configure(image=tk_img, text="")
        self.canvas_label.image = tk_img  # manter referência


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Processamento Digital de Imagens - PDI")
        self.geometry("1220x780")
        self.configure(bg=COLOR_BG)
        self.result_array = None

        self._setup_style()
        self._build_layout()

    # ------------------------------------------------------------
    def _setup_style(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        base_font = (FONT_FAMILY, 10)
        bold_font = (FONT_FAMILY, 10, "bold")
        title_font = (FONT_FAMILY, 18, "bold")

        style.configure(".", background=COLOR_BG, foreground=COLOR_TEXT,
                        font=base_font)
        style.configure("TFrame", background=COLOR_BG)
        style.configure("Panel.TFrame", background=COLOR_PANEL)

        style.configure("TLabel", background=COLOR_BG, foreground=COLOR_TEXT,
                        font=base_font)
        style.configure("Panel.TLabel", background=COLOR_PANEL, foreground=COLOR_TEXT,
                        font=base_font)
        style.configure("PanelDim.TLabel", background=COLOR_PANEL,
                        foreground=COLOR_TEXT_DIM, font=(FONT_FAMILY, 9))
        style.configure("Title.TLabel", background=COLOR_BG, foreground=COLOR_TEXT,
                        font=title_font)
        style.configure("Subtitle.TLabel", background=COLOR_BG,
                        foreground=COLOR_TEXT_DIM, font=(FONT_FAMILY, 10))

        style.configure("TLabelframe", background=COLOR_PANEL,
                        bordercolor=COLOR_PANEL_ALT, relief="flat")
        style.configure("TLabelframe.Label", background=COLOR_PANEL,
                        foreground=COLOR_ACCENT, font=bold_font)
        style.configure("Panel.TLabelframe", background=COLOR_PANEL,
                        bordercolor=COLOR_PANEL_ALT, relief="flat")
        style.configure("Panel.TLabelframe.Label", background=COLOR_PANEL,
                        foreground=COLOR_ACCENT, font=bold_font)

        # Botões
        style.configure("TButton", background=COLOR_PANEL_ALT, foreground=COLOR_TEXT,
                        font=bold_font, borderwidth=0, focuscolor=COLOR_PANEL_ALT,
                        padding=6)
        style.map("TButton",
                  background=[("active", COLOR_ACCENT_DARK), ("disabled", COLOR_PANEL_ALT)],
                  foreground=[("disabled", COLOR_TEXT_DIM)])

        style.configure("Accent.TButton", background=COLOR_ACCENT, foreground="#ffffff",
                        font=bold_font, borderwidth=0, padding=8)
        style.map("Accent.TButton",
                  background=[("active", COLOR_ACCENT_DARK), ("disabled", COLOR_PANEL_ALT)],
                  foreground=[("disabled", COLOR_TEXT_DIM), ("!disabled", "#ffffff")])

        # Entradas / combobox
        style.configure("TEntry", fieldbackground=COLOR_PREVIEW_BG, foreground=COLOR_TEXT,
                        insertcolor=COLOR_TEXT, borderwidth=1, padding=4)
        style.configure("TCombobox", fieldbackground=COLOR_PREVIEW_BG,
                        background=COLOR_PANEL_ALT, foreground=COLOR_TEXT,
                        arrowcolor=COLOR_ACCENT, padding=4)
        style.map("TCombobox",
                  fieldbackground=[("readonly", COLOR_PREVIEW_BG)],
                  foreground=[("readonly", COLOR_TEXT)])

        style.configure("TCheckbutton", background=COLOR_PANEL,
                        foreground=COLOR_TEXT, font=base_font)
        style.map("TCheckbutton", background=[("active", COLOR_PANEL)])

        # combobox dropdown list colors
        self.option_add("*TCombobox*Listbox.background", COLOR_PREVIEW_BG)
        self.option_add("*TCombobox*Listbox.foreground", COLOR_TEXT)
        self.option_add("*TCombobox*Listbox.selectBackground", COLOR_ACCENT_DARK)
        self.option_add("*TCombobox*Listbox.selectForeground", COLOR_TEXT)

    # ------------------------------------------------------------
    def _build_layout(self):
        # ---- Cabeçalho com faixa colorida ---------------------------------
        header = tk.Frame(self, bg=COLOR_HEADER)
        header.pack(fill="x")

        accent_strip = tk.Frame(header, bg=COLOR_ACCENT, height=4)
        accent_strip.pack(fill="x", side="top")

        header_inner = tk.Frame(header, bg=COLOR_HEADER)
        header_inner.pack(fill="x", padx=20, pady=(14, 16))

        tk.Label(header_inner, text="🖼️", bg=COLOR_HEADER, fg=COLOR_TEXT,
                 font=(FONT_FAMILY, 26)).pack(side="left", padx=(0, 12))

        title_box = tk.Frame(header_inner, bg=COLOR_HEADER)
        title_box.pack(side="left", fill="x", expand=True)

        tk.Label(title_box, text="Processamento Digital de Imagens",
                 bg=COLOR_HEADER, fg=COLOR_TEXT,
                 font=(FONT_FAMILY, 19, "bold")).pack(anchor="w")
        tk.Label(title_box,
                 text="Aritmética  •  Lógica  •  Intensidade  •  Filtragem espacial  •  Morfologia",
                 bg=COLOR_HEADER, fg=COLOR_ACCENT2,
                 font=(FONT_FAMILY, 10, "bold")).pack(anchor="w", pady=(4, 0))

        # ---- Linha superior: slots de imagem + resultado --------
        top_frame = ttk.Frame(self, padding=12)
        top_frame.pack(fill="x")

        self.slot1 = ImageSlot(top_frame, "🖼 Imagem 1")
        self.slot1.grid(row=0, column=0, padx=8, pady=4, sticky="n")

        self.slot2 = ImageSlot(top_frame, "🖼 Imagem 2")
        self.slot2.grid(row=0, column=1, padx=8, pady=4, sticky="n")

        # Resultado
        result_frame = ttk.LabelFrame(top_frame, text="✨ Resultado", padding=10,
                                       style="Panel.TLabelframe")
        result_frame.grid(row=0, column=2, padx=8, pady=4, sticky="n")

        result_box = tk.Frame(result_frame, bg=COLOR_PREVIEW_BG,
                               width=PREVIEW_BOX[0], height=PREVIEW_BOX[1])
        result_box.grid(row=0, column=0, padx=4, pady=(0, 8))
        result_box.grid_propagate(False)
        result_box.columnconfigure(0, weight=1)
        result_box.rowconfigure(0, weight=1)

        self.result_label = tk.Label(result_box, text="✨\n\nO resultado\naparecerá aqui",
                                      bg=COLOR_PREVIEW_BG, fg=COLOR_TEXT_DIM,
                                      font=(FONT_FAMILY, 11), justify="center")
        self.result_label.grid(row=0, column=0)

        self.save_btn = ttk.Button(result_frame, text="💾  Salvar imagem resultante...",
                                    command=self.save_result, state="disabled",
                                    style="Accent.TButton")
        self.save_btn.grid(row=1, column=0, sticky="ew")

        self.result_info = ttk.Label(result_frame, text="", style="PanelDim.TLabel",
                                      justify="left")
        self.result_info.grid(row=2, column=0, sticky="w", pady=(6, 0))

        # ---- Linha inferior: controles de operação ---------------
        control_frame = ttk.LabelFrame(self, text="⚙️  Operações", padding=14,
                                        style="Panel.TLabelframe")
        control_frame.pack(fill="both", expand=True, padx=16, pady=(8, 16))
        for c in range(6):
            control_frame.columnconfigure(c, weight=1)

        ttk.Label(control_frame, text="Operação:", style="Panel.TLabel").grid(
            row=0, column=0, sticky="w")
        self.op_var = tk.StringVar(value=list(OPERATIONS.keys())[0])
        self.op_combo = ttk.Combobox(control_frame, textvariable=self.op_var,
                                      values=list(OPERATIONS.keys()),
                                      width=55, state="readonly")
        self.op_combo.grid(row=0, column=1, columnspan=4, sticky="w", padx=4, pady=4)
        self.op_combo.bind("<<ComboboxSelected>>", self.on_operation_change)

        # ---- Campos de parâmetro (mostrados/ocultados conforme operação) ----
        self.param_vars = {
            "value": tk.StringVar(value="50"),
            "value_float": tk.StringVar(value="1.5"),
            "alpha": tk.StringVar(value="0.5"),
            "threshold": tk.StringVar(value="127"),
            "threshold_int": tk.StringVar(value="127"),
            "ksize": tk.StringVar(value="3"),
            "rank": tk.StringVar(value="4"),
            "sigma": tk.StringVar(value="1.0"),
            "use_diag": tk.BooleanVar(value=False),
            "crop_x1": tk.StringVar(value="0"),
            "crop_y1": tk.StringVar(value="0"),
            "crop_x2": tk.StringVar(value="100"),
            "crop_y2": tk.StringVar(value="100"),
            "quality": tk.StringVar(value="50"),
        }

        self.param_widgets = {}

        def add_param(row, col, key, label_text, widget_type="entry", width=8):
            lbl = ttk.Label(control_frame, text=label_text, style="Panel.TLabel")
            if widget_type == "entry":
                widget = ttk.Entry(control_frame, textvariable=self.param_vars[key], width=width)
            elif widget_type == "check":
                widget = ttk.Checkbutton(control_frame, variable=self.param_vars[key])
            lbl.grid(row=row, column=col, sticky="e", padx=4, pady=4)
            widget.grid(row=row, column=col + 1, sticky="w", padx=4, pady=4)
            self.param_widgets[key] = (lbl, widget)

        add_param(1, 0, "value", "Constante (inteiro, soma/sub):")
        add_param(1, 2, "value_float", "Constante (decimal, mult/div):")
        add_param(1, 4, "alpha", "Alpha (blending 0-1):")

        add_param(2, 0, "threshold", "Limiar p/ binarização (lógica):")
        add_param(2, 2, "threshold_int", "Limiar (threshold/morfologia):")
        add_param(2, 4, "ksize", "Tamanho do kernel (ímpar):")

        add_param(3, 0, "rank", "Rank (filtro de ordem, 0..k²-1):")
        add_param(3, 2, "sigma", "Sigma (gaussiano):")
        add_param(3, 4, "use_diag", "Laplaciano com diagonais:", widget_type="check")

        add_param(4, 0, "crop_x1", "Recorte X1 (col início):")
        add_param(4, 2, "crop_y1", "Recorte Y1 (lin início):")
        add_param(4, 4, "quality", "Qualidade JPEG (1-95):")

        lbl_x2 = ttk.Label(control_frame, text="Recorte X2 (col fim):", style="Panel.TLabel")
        lbl_x2.grid(row=5, column=0, sticky="e", padx=4, pady=2)
        w_x2 = ttk.Entry(control_frame, textvariable=self.param_vars["crop_x2"], width=8)
        w_x2.grid(row=5, column=1, sticky="w", padx=4, pady=2)
        self.param_widgets["crop_x2"] = (lbl_x2, w_x2)

        lbl_y2 = ttk.Label(control_frame, text="Recorte Y2 (lin fim):", style="Panel.TLabel")
        lbl_y2.grid(row=5, column=2, sticky="e", padx=4, pady=2)
        w_y2 = ttk.Entry(control_frame, textvariable=self.param_vars["crop_y2"], width=8)
        w_y2.grid(row=5, column=3, sticky="w", padx=4, pady=2)
        self.param_widgets["crop_y2"] = (lbl_y2, w_y2)

        # ---- Botões de ação ----
        action_frame = ttk.Frame(control_frame, style="Panel.TFrame")
        action_frame.grid(row=6, column=0, columnspan=6, sticky="w", pady=12)

        self.apply_btn = ttk.Button(action_frame, text="▶  Aplicar operação",
                                     command=self.apply_operation, style="Accent.TButton")
        self.apply_btn.pack(side="left", padx=(0, 8))

        self.hist_btn = ttk.Button(action_frame, text="📊  Mostrar histograma (Imagem 1)",
                                    command=self.show_histogram)
        self.hist_btn.pack(side="left", padx=4)

        # ---- Caixa de status / explicação ----
        self.status_text = tk.Text(control_frame, height=4, width=120, wrap="word",
                                    bg=COLOR_PREVIEW_BG, fg=COLOR_TEXT,
                                    insertbackground=COLOR_TEXT, relief="flat",
                                    font=(FONT_FAMILY, 10), padx=10, pady=8,
                                    highlightthickness=1, highlightbackground=COLOR_PANEL_ALT,
                                    highlightcolor=COLOR_ACCENT)
        self.status_text.grid(row=7, column=0, columnspan=6, sticky="ew", pady=(4, 0))
        self.status_text.insert("1.0", self._help_text("-- Selecione uma operação --"))
        self.status_text.config(state="disabled")

        self.on_operation_change()

    # ------------------------------------------------------------
    def _help_text(self, op_name):
        texts = {
            "-- Selecione uma operação --":
                "Carregue uma ou duas imagens (BMP, JPG, PNG), escolha uma operação, "
                "ajuste os parâmetros necessários (eles ficam habilitados conforme a "
                "operação selecionada) e clique em 'Aplicar operação'.",
            "[Aritmética] e) Multiplicação por constante (contraste)":
                "Multiplica cada pixel pela constante. Valores > 1 aumentam o contraste "
                "(podem causar OVERFLOW, saturado em 255). Valores entre 0 e 1 diminuem "
                "o contraste (podem causar UNDERFLOW, saturado em 0).",
            "[Aritmética] f) Divisão por constante (contraste)":
                "Divide cada pixel pela constante. Valores > 1 diminuem o contraste; "
                "valores entre 0 e 1 aumentam (podem causar OVERFLOW/UNDERFLOW, tratados "
                "com saturação 0-255).",
            "[Lógica] AND (imagens binárias)":
                "As imagens são primeiro binarizadas usando o limiar informado e então "
                "a operação lógica AND é aplicada pixel a pixel.",
            "[Filtro Passa-Alta] Laplaciano (borda 2ª ordem)":
                "Marque a opção 'com diagonais' para usar a máscara de 8-vizinhos "
                "(centro = -8); caso contrário usa a máscara de 4-vizinhos (centro = -4).",
            "[Morfologia] Dilatação":
                "A imagem é binarizada usando o limiar e em seguida dilatada com um "
                "elemento estruturante quadrado de tamanho 'ksize'.",
            "[Recorte] Recorte de Região":
                "Informe as coordenadas do recorte em pixels:\n"
                "X1, Y1 = canto superior esquerdo  |  X2, Y2 = canto inferior direito\n"
                "Exemplo: X1=50, Y1=30, X2=200, Y2=180 recorta uma região de 150x150 px.",
            "[Compressão] Compressão JPEG (quality)":
                "Comprime a imagem usando o algoritmo JPEG com a qualidade informada (1 a 95).\n"
                "Qualidade baixa (ex: 5-20) = arquivo menor, mais artefatos visíveis.\n"
                "Qualidade alta (ex: 80-95) = arquivo maior, melhor qualidade visual.\n"
                "O resultado mostra a imagem após compressão e descompressão, revelando os artefatos.",
        }
        return texts.get(op_name,
                          "Ajuste os parâmetros habilitados (em destaque) para esta operação "
                          "e clique em 'Aplicar operação'.")

    def _set_status(self, text):
        self.status_text.config(state="normal")
        self.status_text.delete("1.0", "end")
        self.status_text.insert("1.0", text)
        self.status_text.config(state="disabled")

    # ------------------------------------------------------------
    def on_operation_change(self, event=None):
        op = OPERATIONS.get(self.op_var.get())
        raw_params = set(op["params"]) if op else set()
        special = op.get("special") if op else None

        # mapeia param lógico para chaves de widget
        active_widgets = set()
        if "crop" in raw_params:
            active_widgets.update(["crop_x1", "crop_y1", "crop_x2", "crop_y2"])
        if "quality" in raw_params:
            active_widgets.add("quality")
        for p in raw_params:
            if p not in ("crop", "quality"):
                active_widgets.add(p)

        for key, (lbl, widget) in self.param_widgets.items():
            if key in active_widgets:
                lbl.state(["!disabled"])
                widget.state(["!disabled"])
            else:
                lbl.state(["disabled"])
                widget.state(["disabled"])

        self._set_status(self._help_text(self.op_var.get()))

    # ------------------------------------------------------------
    def _get_params(self, params):
        kwargs = {}
        try:
            for p in params:
                if p == "value":
                    kwargs["value"] = int(float(self.param_vars["value"].get()))
                elif p == "value_float":
                    kwargs["value"] = float(self.param_vars["value_float"].get())
                elif p == "alpha":
                    alpha = float(self.param_vars["alpha"].get())
                    if not (0 <= alpha <= 1):
                        raise ValueError("Alpha deve estar entre 0 e 1.")
                    kwargs["alpha"] = alpha
                elif p == "threshold":
                    kwargs["threshold"] = int(float(self.param_vars["threshold"].get()))
                elif p == "threshold_int":
                    kwargs["threshold"] = int(float(self.param_vars["threshold_int"].get()))
                elif p == "ksize":
                    k = int(float(self.param_vars["ksize"].get()))
                    if k < 1 or k % 2 == 0:
                        raise ValueError("O tamanho do kernel deve ser ímpar e >= 1.")
                    kwargs["ksize"] = k
                elif p == "rank":
                    kwargs["rank"] = int(float(self.param_vars["rank"].get()))
                elif p == "sigma":
                    kwargs["sigma"] = float(self.param_vars["sigma"].get())
                elif p == "use_diag":
                    kwargs["use_diagonals"] = bool(self.param_vars["use_diag"].get())
        except ValueError as exc:
            raise ValueError(f"Parâmetro inválido: {exc}")
        return kwargs

    # ------------------------------------------------------------
    def apply_operation(self):
        op_name = self.op_var.get()
        op = OPERATIONS.get(op_name)

        if op is None:
            messagebox.showwarning("Atenção", "Selecione uma operação válida.")
            return

        if self.slot1.array is None:
            messagebox.showwarning("Atenção", "Carregue a Imagem 1 primeiro.")
            return

        if op["needs_img2"] and self.slot2.array is None:
            messagebox.showwarning("Atenção", "Esta operação requer a Imagem 2 também.")
            return

        special = op.get("special")

        # ---- Recorte de Região ----
        if special == "crop":
            try:
                x1 = int(self.param_vars["crop_x1"].get())
                y1 = int(self.param_vars["crop_y1"].get())
                x2 = int(self.param_vars["crop_x2"].get())
                y2 = int(self.param_vars["crop_y2"].get())
            except ValueError:
                messagebox.showerror("Erro", "Coordenadas de recorte inválidas.")
                return
            result = proc.crop_image(self.slot1.array, x1, y1, x2, y2)
            self.result_array = result
            self._show_result(result)
            h, w = result.shape[0], result.shape[1]
            self._set_status(f"Recorte realizado: região ({x1},{y1}) → ({x2},{y2})  |  Tamanho: {w}x{h} px")
            return

        # ---- Compressão JPEG ----
        if special == "compress":
            try:
                quality = int(self.param_vars["quality"].get())
            except ValueError:
                messagebox.showerror("Erro", "Qualidade inválida (use 1 a 95).")
                return
            try:
                result, s_orig, s_comp, ratio = proc.compress_image(self.slot1.array, quality)
            except Exception as exc:
                messagebox.showerror("Erro ao comprimir", str(exc))
                return
            self.result_array = result
            self._show_result(result)
            self._set_status(
                f"Compressão JPEG  |  Qualidade: {quality}%\n"
                f"Tamanho original (PNG): {s_orig/1024:.1f} KB  →  "
                f"Comprimido: {s_comp/1024:.1f} KB  |  "
                f"Redução: {ratio:.1f}%")
            return

        # ---- Operações normais ----
        try:
            kwargs = self._get_params(op["params"])
        except ValueError as exc:
            messagebox.showerror("Erro de parâmetro", str(exc))
            return

        try:
            func = op["func"]
            if op["needs_img2"]:
                result = func(self.slot1.array, self.slot2.array, **kwargs)
            else:
                result = func(self.slot1.array, **kwargs)
        except Exception as exc:
            messagebox.showerror("Erro ao processar", str(exc))
            return

        self.result_array = result
        self._show_result(result)

    # ------------------------------------------------------------
    def _show_result(self, array):
        pil_img = proc.array_to_pil(array)
        pil_img_thumb = pil_img.copy()
        pil_img_thumb.thumbnail(PREVIEW_SIZE)
        tk_img = ImageTk.PhotoImage(pil_img_thumb)
        self.result_label.configure(image=tk_img, text="")
        self.result_label.image = tk_img

        h, w = array.shape[0], array.shape[1]
        ch = array.shape[2] if array.ndim == 3 else 1
        self.result_info.config(text=f"Dimensões: {w} x {h}  | Canais: {ch}")
        self.save_btn.config(state="normal")

    # ------------------------------------------------------------
    def save_result(self):
        if self.result_array is None:
            return
        path = filedialog.asksaveasfilename(
            title="Salvar imagem resultante",
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg"), ("Bitmap", "*.bmp")]
        )
        if not path:
            return
        try:
            proc.save_image(self.result_array, path)
            messagebox.showinfo("Sucesso", f"Imagem salva em:\n{path}")
        except Exception as exc:
            messagebox.showerror("Erro ao salvar", str(exc))

    # ------------------------------------------------------------
    def show_histogram(self):
        if self.slot1.array is None:
            messagebox.showwarning("Atenção", "Carregue a Imagem 1 primeiro.")
            return

        hist = proc.get_histogram(self.slot1.array)

        win = tk.Toplevel(self)
        win.title("Histograma - Imagem 1")
        win.configure(bg=COLOR_BG)
        canvas_w, canvas_h = 520, 300
        canvas = tk.Canvas(win, width=canvas_w, height=canvas_h,
                           bg=COLOR_PREVIEW_BG, highlightthickness=0)
        canvas.pack(padx=12, pady=12)

        max_val = max(hist.max(), 1)
        bar_w = canvas_w / 256.0
        for i, v in enumerate(hist):
            bar_h = (v / max_val) * (canvas_h - 20)
            x0 = i * bar_w
            x1 = x0 + bar_w
            y0 = canvas_h - bar_h
            y1 = canvas_h
            canvas.create_rectangle(x0, y0, x1, y1, fill=COLOR_ACCENT, outline="")


if __name__ == "__main__":
    app = App()
    app.mainloop()