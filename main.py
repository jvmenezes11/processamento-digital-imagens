

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import processing as proc


BG        = "#ffffff"
PANEL     = "#f7f6fb"
PANEL_ALT = "#ece8f9"
ACCENT    = "#7c3aed"
ACCENT2   = "#ec4899"
ACCENT_DK = "#5b21b6"
TEXT      = "#1f2233"
TEXT_DIM  = "#6b7280"
PREVIEW   = "#f1eef9"
HEADER    = "#ffffff"
FONT      = "Segoe UI"

PREV_W, PREV_H = 280, 280


def setup_style(root):
    s = ttk.Style(root)
    try: s.theme_use("clam")
    except: pass

    s.configure(".",              background=BG, foreground=TEXT, font=(FONT,10))
    s.configure("TFrame",         background=BG)
    s.configure("P.TFrame",       background=PANEL)
    s.configure("TLabel",         background=BG,    foreground=TEXT)
    s.configure("P.TLabel",       background=PANEL, foreground=TEXT)
    s.configure("Dim.TLabel",     background=PANEL, foreground=TEXT_DIM, font=(FONT,9))
    s.configure("TLabelframe",    background=PANEL, bordercolor=PANEL_ALT, relief="flat")
    s.configure("TLabelframe.Label", background=PANEL, foreground=ACCENT, font=(FONT,10,"bold"))

    s.configure("TButton",  background=PANEL_ALT, foreground=TEXT,
                font=(FONT,10,"bold"), borderwidth=0, padding=6)
    s.map("TButton", background=[("active", ACCENT_DK)])

    s.configure("A.TButton", background=ACCENT, foreground="#fff",
                font=(FONT,10,"bold"), borderwidth=0, padding=8)
    s.map("A.TButton", background=[("active", ACCENT_DK), ("disabled", PANEL_ALT)],
                       foreground=[("disabled", TEXT_DIM)])

    s.configure("Cat.TButton", background=PANEL_ALT, foreground=ACCENT2,
                font=(FONT,9,"bold"), borderwidth=0, padding=(10,6))
    s.map("Cat.TButton", background=[("active", ACCENT_DK)],
                         foreground=[("active", "#fff")])

    s.configure("CatSel.TButton", background=ACCENT, foreground="#fff",
                font=(FONT,9,"bold"), borderwidth=0, padding=(10,6))
    s.map("CatSel.TButton", background=[("active", ACCENT_DK)])

    s.configure("TCombobox", fieldbackground=PREVIEW, background=PANEL_ALT,
                foreground=TEXT, arrowcolor=ACCENT, padding=4)
    s.map("TCombobox", fieldbackground=[("readonly", PREVIEW)],
                       foreground=[("readonly", TEXT)])

    s.configure("TScale",    background=PANEL, troughcolor=PANEL_ALT,
                sliderthickness=18, sliderrelief="flat")
    s.map("TScale", background=[("active", ACCENT)])

    s.configure("TCheckbutton", background=PANEL, foreground=TEXT)
    s.map("TCheckbutton", background=[("active", PANEL)])

    root.option_add("*TCombobox*Listbox.background", PREVIEW)
    root.option_add("*TCombobox*Listbox.foreground", TEXT)
    root.option_add("*TCombobox*Listbox.selectBackground", ACCENT_DK)



class ImageSlot(ttk.LabelFrame):
    def __init__(self, master, title):
        super().__init__(master, text=title, padding=10)
        self.image = None   # PIL Image
        self._build()

    def _build(self):
        # preview box
        box = tk.Frame(self, bg=PREVIEW, width=PREV_W, height=PREV_H)
        box.grid(row=0, column=0, pady=(0,8))
        box.grid_propagate(False)
        box.columnconfigure(0, weight=1)
        box.rowconfigure(0, weight=1)
        self.lbl = tk.Label(box, text="📁\n\nNenhuma imagem\ncarregada",
                            bg=PREVIEW, fg=TEXT_DIM, font=(FONT,11), justify="center")
        self.lbl.grid(sticky="nsew")

        ttk.Button(self, text="📂  Carregar imagem...",
                   command=self.load, style="A.TButton").grid(row=1, column=0, sticky="ew")

        self.info = ttk.Label(self, text="", style="Dim.TLabel", justify="left")
        self.info.grid(row=2, column=0, sticky="w", pady=(6,0))

    def load(self):
        path = filedialog.askopenfilename(
            filetypes=[("Imagens","*.bmp *.jpg *.jpeg *.png"),("Todos","*.*")])
        if not path: return
        try:
            self.image = proc.load_image(path)
        except Exception as e:
            messagebox.showerror("Erro", str(e)); return
        self._show(self.image)
        w, h = self.image.size
        mode = self.image.mode
        name = path.split("/")[-1].split("\\")[-1]
        self.info.config(text=f"{name}\n{w}×{h}  |  {mode}")

    def _show(self, img):
        thumb = proc.pil_to_display(img, (PREV_W, PREV_H))
        tk_img = ImageTk.PhotoImage(thumb)
        self.lbl.config(image=tk_img, text="")
        self.lbl.image = tk_img

    def show_result(self, img):
        self._show(img)


# ─────────────────────────────────────────────
# WIDGET: PAINEL DE RESULTADO
# ─────────────────────────────────────────────
class ResultSlot(ttk.LabelFrame):
    def __init__(self, master):
        super().__init__(master, text="✨  Resultado", padding=10)
        self.image = None
        self._build()

    def _build(self):
        box = tk.Frame(self, bg=PREVIEW, width=PREV_W, height=PREV_H)
        box.grid(row=0, column=0, pady=(0,8))
        box.grid_propagate(False)
        box.columnconfigure(0, weight=1)
        box.rowconfigure(0, weight=1)
        self.lbl = tk.Label(box, text="✨\n\nAqui aparece\no resultado",
                            bg=PREVIEW, fg=TEXT_DIM, font=(FONT,11), justify="center")
        self.lbl.grid(sticky="nsew")

        self.save_btn = ttk.Button(self, text="💾  Salvar resultado...",
                                   command=self._save, style="A.TButton", state="disabled")
        self.save_btn.grid(row=1, column=0, sticky="ew")

        self.info = ttk.Label(self, text="", style="Dim.TLabel", justify="left")
        self.info.grid(row=2, column=0, sticky="w", pady=(6,0))

    def show(self, img):
        self.image = img
        thumb = proc.pil_to_display(img, (PREV_W, PREV_H))
        tk_img = ImageTk.PhotoImage(thumb)
        self.lbl.config(image=tk_img, text="")
        self.lbl.image = tk_img
        w, h = img.size
        self.info.config(text=f"{w}×{h}  |  {img.mode}")
        self.save_btn.config(state="normal")

    def _save(self):
        if not self.image: return
        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG","*.png"),("JPEG","*.jpg"),("BMP","*.bmp")])
        if not path: return
        try:
            proc.save_image(self.image, path)
            messagebox.showinfo("Salvo", f"Imagem salva em:\n{path}")
        except Exception as e:
            messagebox.showerror("Erro", str(e))



class ControlPanel(ttk.LabelFrame):
    def __init__(self, master, on_apply):
        super().__init__(master, text="⚙️  Parâmetros", padding=12)
        self.on_apply = on_apply
        self.widgets = {}
        self.vars = {}
        self._build()

    def _build(self):
        self.inner = ttk.Frame(self, style="P.TFrame")
        self.inner.pack(fill="both", expand=True)

    def clear(self):
        for w in self.inner.winfo_children():
            w.destroy()
        self.widgets.clear()
        self.vars.clear()

    def _slider_row(self, label, key, from_, to, init, fmt="{:.0f}", resolution=1):
        var = tk.DoubleVar(value=init)
        self.vars[key] = var

        row = ttk.Frame(self.inner, style="P.TFrame")
        row.pack(fill="x", pady=4)

        ttk.Label(row, text=label, style="P.TLabel", width=26, anchor="w").pack(side="left")

        val_lbl = ttk.Label(row, text=fmt.format(init), style="P.TLabel", width=7, anchor="e")
        val_lbl.pack(side="right")

        def update(v):
            val_lbl.config(text=fmt.format(float(v)))

        sl = ttk.Scale(row, from_=from_, to=to, variable=var,
                       orient="horizontal", command=update)
        sl.pack(side="left", fill="x", expand=True, padx=(8,8))
        return var

    def _entry_row(self, label, key, init):
        var = tk.StringVar(value=str(init))
        self.vars[key] = var
        row = ttk.Frame(self.inner, style="P.TFrame")
        row.pack(fill="x", pady=4)
        ttk.Label(row, text=label, style="P.TLabel", width=26, anchor="w").pack(side="left")
        ttk.Entry(row, textvariable=var, width=10).pack(side="left", padx=8)
        return var

    def _check_row(self, label, key, init=False):
        var = tk.BooleanVar(value=init)
        self.vars[key] = var
        row = ttk.Frame(self.inner, style="P.TFrame")
        row.pack(fill="x", pady=4)
        ttk.Checkbutton(row, text=label, variable=var).pack(side="left")
        return var

    def setup_for(self, op_key):
        self.clear()
        cfg = OPERATIONS.get(op_key)
        if not cfg: return
        for param in cfg.get("params", []):
            p = param
            if p == "value":
                self._slider_row("Constante (soma/subtração):", "value", -255, 255, 50)
            elif p == "value_float":
                self._slider_row("Constante (mult/div):", "value_float", 0.1, 5.0, 1.5,
                                  fmt="{:.2f}", resolution=0.1)
            elif p == "alpha":
                self._slider_row("Alpha (blending 0–1):", "alpha", 0.0, 1.0, 0.5,
                                  fmt="{:.2f}")
            elif p == "threshold":
                self._slider_row("Limiar binarização (0–255):", "threshold", 0, 255, 127)
            elif p == "threshold_int":
                self._slider_row("Limiar (0–255):", "threshold_int", 0, 255, 127)
            elif p == "ksize":
                self._slider_row("Tamanho do kernel (ímpar):", "ksize", 3, 15, 3)
            elif p == "rank":
                self._slider_row("Rank (0 = mín, ksize²-1 = máx):", "rank", 0, 224, 4)
            elif p == "sigma":
                self._slider_row("Sigma (gaussiano):", "sigma", 0.1, 10.0, 1.0,
                                  fmt="{:.1f}")
            elif p == "use_diag":
                self._check_row("Usar diagonais (8-vizinhos)", "use_diag", False)

    def get_params(self):
        result = {}
        for key, var in self.vars.items():
            try:
                if isinstance(var, tk.BooleanVar):
                    result[key] = var.get()
                elif isinstance(var, tk.DoubleVar):
                    result[key] = var.get()
                else:
                    result[key] = var.get()
            except:
                result[key] = 0
        return result



OPERATIONS = {
    "── Selecione uma operação ──": None,

    "━━ ARITMÉTICA ━━": None,
    "a) Soma de duas imagens":              {"fn": "add_images",    "img2": True,  "params": []},
    "b) Soma de constante (brilho +)":      {"fn": "add_constant",  "img2": False, "params": ["value"]},
    "c) Subtração de duas imagens":         {"fn": "sub_images",    "img2": True,  "params": []},
    "d) Subtração de constante (brilho -)": {"fn": "sub_constant",  "img2": False, "params": ["value"]},
    "e) Multiplicação por constante":       {"fn": "mul_constant",  "img2": False, "params": ["value_float"]},
    "f) Divisão por constante":             {"fn": "div_constant",  "img2": False, "params": ["value_float"]},

    "━━ CONVERSÃO / GEOMETRIA ━━": None,
    "Escala de Cinza (RGB → L)":            {"fn": "rgb_to_gray",   "img2": False, "params": []},
    "Negativo":                             {"fn": "negative_image","img2": False, "params": []},
    "Flip Horizontal (esq → dir)":          {"fn": "flip_horizontal","img2":False, "params": []},
    "Flip Vertical (cima → baixo)":         {"fn": "flip_vertical", "img2": False, "params": []},

    "━━ COMBINAÇÃO ━━": None,
    "Diferença entre duas imagens":         {"fn": "diff_images",   "img2": True,  "params": []},
    "Blending (combinação linear)":         {"fn": "blend_images",  "img2": True,  "params": ["alpha"]},
    "Média de duas imagens":                {"fn": "average_images","img2": True,  "params": []},

    "━━ LÓGICA (imagens binárias) ━━": None,
    "AND":  {"fn": "logic_and",  "img2": True,  "params": ["threshold"]},
    "OR":   {"fn": "logic_or",   "img2": True,  "params": ["threshold"]},
    "XOR":  {"fn": "logic_xor",  "img2": True,  "params": ["threshold"]},
    "NOT":  {"fn": "logic_not",  "img2": False, "params": ["threshold"]},

    "━━ INTENSIDADE ━━": None,
    "Limiarização":                         {"fn": "threshold_image",   "img2": False, "params": ["threshold_int"]},
    "Equalização de Histograma":            {"fn": "equalize_histogram","img2": False, "params": []},

    "━━ FILTROS PASSA-BAIXA ━━": None,
    "MAX":                    {"fn": "max_filter",            "img2": False, "params": ["ksize"]},
    "MIN":                    {"fn": "min_filter",            "img2": False, "params": ["ksize"]},
    "MEAN (média)":           {"fn": "mean_filter",           "img2": False, "params": ["ksize"]},
    "Mediana":                {"fn": "median_filter",         "img2": False, "params": ["ksize"]},
    "Ordem (rank)":           {"fn": "order_filter",          "img2": False, "params": ["ksize","rank"]},
    "Suavização Conservativa":{"fn": "conservative_smoothing","img2": False, "params": ["ksize"]},
    "Gaussiano":              {"fn": "gaussian_filter",       "img2": False, "params": ["ksize","sigma"]},

    "━━ FILTROS PASSA-ALTA ━━": None,
    "Prewitt (borda 1ª ordem)":  {"fn": "prewitt_edge",  "img2": False, "params": []},
    "Sobel (borda 1ª ordem)":    {"fn": "sobel_edge",    "img2": False, "params": []},
    "Laplaciano (borda 2ª ordem)":{"fn": "laplacian_edge","img2": False, "params": ["use_diag"]},

    "━━ MORFOLOGIA ━━": None,
    "Dilatação":  {"fn": "dilation",             "img2": False, "params": ["ksize","threshold_int"]},
    "Erosão":     {"fn": "erosion",              "img2": False, "params": ["ksize","threshold_int"]},
    "Abertura":   {"fn": "opening",              "img2": False, "params": ["ksize","threshold_int"]},
    "Fechamento": {"fn": "closing",              "img2": False, "params": ["ksize","threshold_int"]},
    "Contorno":   {"fn": "morphological_contour","img2": False, "params": ["ksize","threshold_int"]},
}


OP_KEYS = list(OPERATIONS.keys())


def _build_categories():
    cats = {}
    current = None
    for key, val in OPERATIONS.items():
        if val is None and key.startswith("━━"):
            current = key.strip("━ ")
            cats[current] = []
        elif val is not None and current:
            cats[current].append(key)
    return cats

CATEGORIES = _build_categories()



class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Processamento Digital de Imagens - PDI")
        self.geometry("1280x820")
        self.configure(bg=BG)
        setup_style(self)
        self._build()

    # ── LAYOUT ───────────────────────────────
    def _build(self):
        # cabeçalho
        hdr = tk.Frame(self, bg=HEADER)
        hdr.pack(fill="x")
        bar = tk.Frame(hdr, bg=ACCENT, height=4)
        bar.pack(fill="x")
        tk.Frame(bar, bg=ACCENT2, height=4, width=140).place(relx=1.0, x=0, anchor="ne")
        inner = tk.Frame(hdr, bg=HEADER)
        inner.pack(fill="x", padx=20, pady=14)
        tk.Label(inner, text="🖼️", bg=HEADER, fg=ACCENT,
                 font=(FONT,26)).pack(side="left", padx=(0,12))
        txt = tk.Frame(inner, bg=HEADER)
        txt.pack(side="left")
        tk.Label(txt, text="Processamento Digital de Imagens",
                 bg=HEADER, fg=TEXT, font=(FONT,19,"bold")).pack(anchor="w")
        tk.Frame(hdr, bg=PANEL_ALT, height=1).pack(fill="x")

        # slots de imagem
        top = ttk.Frame(self, padding=12)
        top.pack(fill="x")

        self.slot1 = ImageSlot(top, "🖼  Imagem 1")
        self.slot1.grid(row=0, column=0, padx=8, sticky="n")

        self.slot2 = ImageSlot(top, "🖼  Imagem 2")
        self.slot2.grid(row=0, column=1, padx=8, sticky="n")

        self.result = ResultSlot(top)
        self.result.grid(row=0, column=2, padx=8, sticky="n")

        # histograma
        hist_btn = ttk.Button(top, text="📊  Histograma\n(Imagem 1)",
                              command=self._show_histogram)
        hist_btn.grid(row=0, column=3, padx=8, sticky="n", pady=20)

        # painel operações
        ops_frame = ttk.LabelFrame(self, text="⚙️  Operações", padding=14)
        ops_frame.pack(fill="both", expand=True, padx=16, pady=(0,16))

        # combobox de operação
        sel_row = ttk.Frame(ops_frame, style="P.TFrame")
        sel_row.pack(fill="x", pady=(0,8))
        ttk.Label(sel_row, text="Operação:", style="P.TLabel").pack(side="left", padx=(0,8))
        self.op_var = tk.StringVar(value=OP_KEYS[0])
        self.combo = ttk.Combobox(sel_row, textvariable=self.op_var,
                                   values=OP_KEYS, width=52, state="readonly")
        self.combo.pack(side="left")
        self.combo.bind("<<ComboboxSelected>>", self._on_op_change)

        # painel de parâmetros dinâmico
        self.ctrl = ControlPanel(ops_frame, self._apply)
        self.ctrl.pack(fill="x", pady=8)

        # categorias (atalho para filtrar o combobox de operações)
        cat_frame = ttk.Frame(ops_frame, style="P.TFrame")
        cat_frame.pack(fill="x", pady=(8,8))
        ttk.Label(cat_frame, text="Categorias:", style="P.TLabel").pack(side="left", padx=(0,8))
        self.cat_buttons = {}
        all_btn = ttk.Button(cat_frame, text="Todas", style="CatSel.TButton",
                             command=lambda: self._filter_category(None))
        all_btn.pack(side="left", padx=3, pady=3)
        self.cat_buttons[None] = all_btn
        for cat in CATEGORIES:
            b = ttk.Button(cat_frame, text=cat.title(), style="Cat.TButton",
                           command=lambda c=cat: self._filter_category(c))
            b.pack(side="left", padx=3, pady=3)
            self.cat_buttons[cat] = b

        # botão aplicar
        btn_row = ttk.Frame(ops_frame, style="P.TFrame")
        btn_row.pack(fill="x", pady=(4,0))
        ttk.Button(btn_row, text="▶  Aplicar operação",
                   command=self._apply, style="A.TButton").pack(side="left", padx=(0,10))

    # ── CATEGORIAS ────────────────────────────
    def _filter_category(self, cat):
        values = OP_KEYS if cat is None else ["── Selecione uma operação ──"] + CATEGORIES[cat]
        self.combo["values"] = values
        self.op_var.set(values[0])
        self.ctrl.clear()
        for c, btn in self.cat_buttons.items():
            btn.configure(style="CatSel.TButton" if c == cat else "Cat.TButton")

    # ── OPERAÇÃO ──────────────────────────────
    def _on_op_change(self, event=None):
        key = self.op_var.get()
        self.ctrl.setup_for(key)

    def _apply(self):
        key = self.op_var.get()
        op  = OPERATIONS.get(key)
        if not op:
            messagebox.showwarning("Atenção","Selecione uma operação válida.")
            return
        if self.slot1.image is None:
            messagebox.showwarning("Atenção","Carregue a Imagem 1 primeiro.")
            return
        if op.get("img2") and self.slot2.image is None:
            messagebox.showwarning("Atenção","Esta operação precisa da Imagem 2.")
            return

        params = self.ctrl.get_params()

        try:
            fn = getattr(proc, op["fn"])

            # monta kwargs
            kwargs = {}
            raw = params
            p_list = op.get("params", [])

            if "value" in p_list:
                kwargs["value"] = int(raw.get("value", 50))
            if "value_float" in p_list:
                kwargs["value"] = float(raw.get("value_float", 1.5))
            if "alpha" in p_list:
                kwargs["alpha"] = float(raw.get("alpha", 0.5))
            if "threshold" in p_list:
                kwargs["threshold"] = int(raw.get("threshold", 127))
            if "threshold_int" in p_list:
                kwargs["threshold"] = int(raw.get("threshold_int", 127))
            if "ksize" in p_list:
                k = int(raw.get("ksize", 3))
                k = k if k % 2 == 1 else k + 1
                kwargs["ksize"] = k
            if "rank" in p_list:
                kwargs["rank"] = int(raw.get("rank", 4))
            if "sigma" in p_list:
                kwargs["sigma"] = float(raw.get("sigma", 1.0))
            if "use_diag" in p_list:
                kwargs["use_diagonals"] = bool(raw.get("use_diag", False))

            if op.get("img2"):
                result = fn(self.slot1.image, self.slot2.image, **kwargs)
            else:
                result = fn(self.slot1.image, **kwargs)

            self.result.show(result)

        except Exception as e:
            messagebox.showerror("Erro ao processar", str(e))

    # ── HISTOGRAMA ────────────────────────────
    def _show_histogram(self):
        if self.slot1.image is None:
            messagebox.showwarning("Atenção","Carregue a Imagem 1 primeiro.")
            return
        hist = proc.get_histogram(self.slot1.image)

        win = tk.Toplevel(self)
        win.title("Histograma — Imagem 1")
        win.configure(bg=BG)

        cw, ch = 540, 220
        canvas = tk.Canvas(win, width=cw, height=ch, bg=PREVIEW, highlightthickness=0)
        canvas.pack(padx=16, pady=16)

        mx = max(hist) or 1
        bw = cw / 256
        for i, v in enumerate(hist):
            bh = (v/mx)*(ch-10)
            canvas.create_rectangle(i*bw, ch-bh, (i+1)*bw, ch, fill=ACCENT, outline="")

        tk.Label(win, text="← sombras                          meios-tons                          luzes →",
                 bg=BG, fg=TEXT_DIM, font=(FONT,9)).pack(pady=(0,12))


if __name__ == "__main__":
    App().mainloop()
