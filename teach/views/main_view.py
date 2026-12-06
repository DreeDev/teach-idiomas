import tkinter as tk
from tkinter import ttk

from teach.config import ICON_PATH, SUPPORTED_LANGUAGES, THEME, WINDOW_GEOMETRY, WINDOW_TITLE
from teach.models.key_store import KeyStore


class MainView:
    def __init__(self, root):
        self.root = root
        self.root.title(WINDOW_TITLE)
        self.root.geometry(WINDOW_GEOMETRY)
        self.root.minsize(380, 640)
        self.root.configure(bg=THEME["bg"])

        if ICON_PATH.exists():
            self.root.iconbitmap(str(ICON_PATH))

        self._on_send = None
        self._on_speak = None
        self._on_clear = None
        self._on_save_key = None

        self.languages = SUPPORTED_LANGUAGES
        self.selected_lang = self.languages[0]
        self._lang_cards = {}
        self._placeholder_active = False

        self._build()
        self.show_onboarding()

    def _build(self):
        self.container = tk.Frame(self.root, bg=THEME["bg"])
        self.container.pack(fill=tk.BOTH, expand=True)

        self._build_onboarding()
        self._build_chat()

    # ------------------------------------------------------------------
    # TELA 1: ONBOARDING / SELEÇÃO DE IDIOMA
    # ------------------------------------------------------------------
    def _build_onboarding(self):
        self.onboarding_frame = tk.Frame(self.container, bg=THEME["surface"], padx=28, pady=28)

        # Logo / Marca
        brand_row = tk.Frame(self.onboarding_frame, bg=THEME["surface"])
        brand_row.pack(fill=tk.X, pady=(8, 28))

        logo_badge = tk.Label(
            brand_row,
            text="文A",
            font=("Segoe UI", 11, "bold"),
            bg=THEME["primary"],
            fg="#FFFFFF",
            width=3,
            height=1,
            pady=4,
        )
        logo_badge.pack(side=tk.LEFT)

        tk.Label(
            brand_row,
            text="Teach Idiomas",
            font=("Segoe UI", 13, "bold"),
            bg=THEME["surface"],
            fg=THEME["text"],
            padx=10,
        ).pack(side=tk.LEFT)

        # Título principal
        title_box = tk.Frame(self.onboarding_frame, bg=THEME["surface"])
        title_box.pack(fill=tk.X, pady=(0, 10))

        line1 = tk.Frame(title_box, bg=THEME["surface"])
        line1.pack(anchor="w")
        tk.Label(
            line1,
            text="Converse, erre e ",
            font=("Segoe UI", 21, "bold"),
            bg=THEME["surface"],
            fg=THEME["text"],
        ).pack(side=tk.LEFT)
        tk.Label(
            line1,
            text="aprenda",
            font=("Segoe UI", 21, "bold"),
            bg=THEME["surface"],
            fg=THEME["primary"],
        ).pack(side=tk.LEFT)

        tk.Label(
            title_box,
            text="de verdade.",
            font=("Segoe UI", 21, "bold"),
            bg=THEME["surface"],
            fg=THEME["text"],
        ).pack(anchor="w")

        tk.Label(
            self.onboarding_frame,
            text="Seu tutor de IA corrige sua gramática em tempo real\ne mostra a pronúncia de cada resposta.",
            font=("Segoe UI", 10),
            bg=THEME["surface"],
            fg=THEME["text_muted"],
            justify=tk.LEFT,
        ).pack(anchor="w", pady=(0, 24))

        tk.Label(
            self.onboarding_frame,
            text="Qual idioma você quer praticar?",
            font=("Segoe UI", 10, "bold"),
            bg=THEME["surface"],
            fg=THEME["text"],
        ).pack(anchor="w", pady=(0, 10))

        # Lista escalável de idiomas
        self.lang_list_frame = tk.Frame(self.onboarding_frame, bg=THEME["surface"])
        self.lang_list_frame.pack(fill=tk.X)

        for lang in self.languages:
            self._create_language_card(lang)

        self._refresh_language_cards()

        # Botão iniciar na parte inferior
        spacer = tk.Frame(self.onboarding_frame, bg=THEME["surface"])
        spacer.pack(fill=tk.BOTH, expand=True)

        btn_start = tk.Button(
            self.onboarding_frame,
            text="✨  Começar a praticar",
            command=self.show_chat,
            bg=THEME["primary"],
            activebackground=THEME["primary_hover"],
            fg="#FFFFFF",
            activeforeground="#FFFFFF",
            font=("Segoe UI", 11, "bold"),
            relief=tk.FLAT,
            cursor="hand2",
            pady=12,
        )
        btn_start.pack(fill=tk.X, pady=(16, 4))

        self.btn_key_onboarding = tk.Button(
            self.onboarding_frame,
            text="🔑 Configurar chave Gemini (BYOK)",
            command=self._open_key_modal,
            bg=THEME["surface"],
            fg=THEME["text_muted"],
            font=("Segoe UI", 9),
            relief=tk.FLAT,
            cursor="hand2",
        )
        if not KeyStore().has_api_key():
            self.btn_key_onboarding.pack(pady=(4, 0))

    def _create_language_card(self, lang):
        card = tk.Frame(
            self.lang_list_frame,
            bg=THEME["surface"],
            highlightthickness=2,
            highlightbackground=THEME["border"],
            padx=14,
            pady=12,
            cursor="hand2",
        )
        card.pack(fill=tk.X, pady=6)

        lbl_short = tk.Label(
            card,
            text=lang["short"],
            font=("Segoe UI", 10, "bold"),
            bg=THEME["surface"],
            fg=THEME["text_muted"],
            width=3,
        )
        lbl_short.pack(side=tk.LEFT)

        lbl_name = tk.Label(
            card,
            text=lang["name"],
            font=("Segoe UI", 11, "bold"),
            bg=THEME["surface"],
            fg=THEME["text"],
            padx=8,
        )
        lbl_name.pack(side=tk.LEFT)

        lbl_check = tk.Label(
            card,
            text="○",
            font=("Segoe UI", 13, "bold"),
            bg=THEME["surface"],
            fg=THEME["border"],
        )
        lbl_check.pack(side=tk.RIGHT)

        def on_select(_event=None, chosen=lang):
            self.select_language(chosen)

        for widget in (card, lbl_short, lbl_name, lbl_check):
            widget.bind("<Button-1>", on_select)

        self._lang_cards[lang["code"]] = {
            "card": card,
            "check": lbl_check,
        }

    def _refresh_language_cards(self):
        for code, widgets in self._lang_cards.items():
            is_selected = code == self.selected_lang["code"]
            widgets["card"].configure(
                highlightbackground=THEME["primary"] if is_selected else THEME["border"],
                bg=THEME["primary_light"] if is_selected else THEME["surface"],
            )
            for child in widgets["card"].winfo_children():
                child.configure(bg=THEME["primary_light"] if is_selected else THEME["surface"])
            widgets["check"].configure(
                text="✔" if is_selected else "○",
                fg=THEME["primary"] if is_selected else THEME["border"],
            )

    def select_language(self, lang):
        self.selected_lang = lang
        self._refresh_language_cards()
        self._update_chat_language_ui()

    # ------------------------------------------------------------------
    # TELA 2: CHAT PRINCIPAL
    # ------------------------------------------------------------------
    def _build_chat(self):
        self.chat_frame = tk.Frame(self.container, bg=THEME["bg"])

        # Header fixo
        header = tk.Frame(
            self.chat_frame,
            bg=THEME["surface"],
            highlightthickness=1,
            highlightbackground=THEME["border"],
            padx=12,
            pady=10,
        )
        header.pack(fill=tk.X)

        btn_back = tk.Button(
            header,
            text="←",
            command=self.show_onboarding,
            bg=THEME["surface"],
            fg=THEME["text"],
            font=("Segoe UI", 13, "bold"),
            relief=tk.FLAT,
            cursor="hand2",
            padx=6,
        )
        btn_back.pack(side=tk.LEFT)

        avatar = tk.Label(
            header,
            text="AI",
            font=("Segoe UI", 10, "bold"),
            bg=THEME["secondary_light"],
            fg=THEME["secondary_text"],
            width=3,
            pady=6,
        )
        avatar.pack(side=tk.LEFT, padx=(4, 10))

        title_info = tk.Frame(header, bg=THEME["surface"])
        title_info.pack(side=tk.LEFT, fill=tk.X, expand=True)

        tk.Label(
            title_info,
            text="Teach AI",
            font=("Segoe UI", 11, "bold"),
            bg=THEME["surface"],
            fg=THEME["text"],
        ).pack(anchor="w")

        self.lbl_status = tk.Label(
            title_info,
            text="",
            font=("Segoe UI", 8),
            bg=THEME["surface"],
            fg=THEME["secondary"],
        )
        self.lbl_status.pack(anchor="w")

        # Seletor rápido de idioma no header
        self.lang_var = tk.StringVar(value=f"{self.selected_lang['short']} {self.selected_lang['code'].upper()}")
        lang_options = [f"{l['short']} {l['code'].upper()}" for l in self.languages]
        self.lang_menu = ttk.Combobox(
            header,
            textvariable=self.lang_var,
            values=lang_options,
            state="readonly",
            width=7,
            font=("Segoe UI", 9, "bold"),
        )
        self.lang_menu.pack(side=tk.LEFT, padx=(0, 6))
        self.lang_menu.bind("<<ComboboxSelected>>", self._on_header_lang_change)

        btn_clear = tk.Button(
            header,
            text="🗑️",
            command=self._handle_clear,
            bg=THEME["surface"],
            fg=THEME["text_muted"],
            font=("Segoe UI", 11),
            relief=tk.FLAT,
            cursor="hand2",
            padx=4,
        )
        btn_clear.pack(side=tk.RIGHT)

        self.btn_key = tk.Button(
            header,
            text="🔑",
            command=self._open_key_modal,
            bg=THEME["surface"],
            fg=THEME["text_muted"],
            font=("Segoe UI", 11),
            relief=tk.FLAT,
            cursor="hand2",
            padx=4,
        )
        if not KeyStore().has_api_key():
            self.btn_key.pack(side=tk.RIGHT)

        # Área scrollável de mensagens
        chat_container = tk.Frame(self.chat_frame, bg=THEME["bg"])
        chat_container.pack(fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(chat_container, bg=THEME["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(chat_container, orient=tk.VERTICAL, command=self.canvas.yview)
        self.messages_frame = tk.Frame(self.canvas, bg=THEME["bg"], padx=14, pady=12)

        self.messages_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )

        self.canvas_window = self.canvas.create_window((0, 0), window=self.messages_frame, anchor="nw")
        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfig(self.canvas_window, width=e.width),
        )
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Scroll com mouse wheel
        self.canvas.bind_all(
            "<MouseWheel>",
            lambda e: self.canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"),
        )

        # Rodapé fixo: barra de input
        footer = tk.Frame(
            self.chat_frame,
            bg=THEME["surface"],
            highlightthickness=1,
            highlightbackground=THEME["border"],
            padx=12,
            pady=10,
        )
        footer.pack(fill=tk.X)

        input_row = tk.Frame(
            footer,
            bg=THEME["bg"],
            highlightthickness=1,
            highlightbackground=THEME["border"],
            padx=12,
            pady=6,
        )
        input_row.pack(fill=tk.X)

        self.txt_input = tk.Entry(
            input_row,
            font=("Segoe UI", 10),
            bg=THEME["bg"],
            fg=THEME["text"],
            relief=tk.FLAT,
            insertbackground=THEME["primary"],
        )
        self.txt_input.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        self.txt_input.bind("<Return>", self._handle_send)
        self.txt_input.bind("<FocusIn>", self._clear_placeholder)
        self.txt_input.bind("<FocusOut>", self._restore_placeholder)

        btn_send = tk.Button(
            input_row,
            text="➤",
            command=self._handle_send,
            bg=THEME["primary"],
            activebackground=THEME["primary_hover"],
            fg="#FFFFFF",
            activeforeground="#FFFFFF",
            font=("Segoe UI", 11, "bold"),
            relief=tk.FLAT,
            cursor="hand2",
            width=3,
            pady=3,
        )
        btn_send.pack(side=tk.RIGHT)

        self._update_chat_language_ui()

    def _on_header_lang_change(self, _event=None):
        selected_label = self.lang_var.get()
        for lang in self.languages:
            if f"{lang['short']} {lang['code'].upper()}" == selected_label:
                self.select_language(lang)
                break

    def _update_chat_language_ui(self):
        if hasattr(self, "lbl_status"):
            self.lbl_status.configure(text=f"● Online • Praticando {self.selected_lang['name']}")
        if hasattr(self, "lang_var"):
            self.lang_var.set(f"{self.selected_lang['short']} {self.selected_lang['code'].upper()}")
        if hasattr(self, "txt_input"):
            self._set_placeholder()

    def _set_placeholder(self):
        if not self.txt_input.get().strip() or self._placeholder_active:
            self.txt_input.delete(0, tk.END)
            self.txt_input.insert(0, self.selected_lang["placeholder"])
            self.txt_input.configure(fg=THEME["text_muted"])
            self._placeholder_active = True

    def _clear_placeholder(self, _event=None):
        if self._placeholder_active:
            self.txt_input.delete(0, tk.END)
            self.txt_input.configure(fg=THEME["text"])
            self._placeholder_active = False

    def _restore_placeholder(self, _event=None):
        if not self.txt_input.get().strip():
            self._set_placeholder()

    # ------------------------------------------------------------------
    # NAVEGAÇÃO ENTRE TELAS
    # ------------------------------------------------------------------
    def show_onboarding(self):
        self.chat_frame.pack_forget()
        self.onboarding_frame.pack(fill=tk.BOTH, expand=True)

    def show_chat(self):
        self.onboarding_frame.pack_forget()
        self.chat_frame.pack(fill=tk.BOTH, expand=True)
        self._update_chat_language_ui()

    # ------------------------------------------------------------------
    # INTERFACE PÚBLICA (COMPATÍVEL COM AppController)
    # ------------------------------------------------------------------
    def bind_handlers(self, on_send, on_speak, on_clear, on_save_key=None):
        self._on_send = on_send
        self._on_speak = on_speak
        self._on_clear = on_clear
        self._on_save_key = on_save_key

    def _open_key_modal(self):
        modal = tk.Toplevel(self.root)
        modal.title("Chave Gemini (BYOK)")
        modal.geometry("360x210")
        modal.resizable(False, False)
        modal.configure(bg=THEME["surface"], padx=20, pady=16)
        modal.transient(self.root)
        modal.grab_set()

        tk.Label(
            modal,
            text="Sua chave gratuita do Gemini",
            font=("Segoe UI", 11, "bold"),
            bg=THEME["surface"],
            fg=THEME["text"],
        ).pack(anchor="w")

        tk.Label(
            modal,
            text="Gere em aistudio.google.com/apikey e cole abaixo.\nEla fica salva apenas no seu computador.",
            font=("Segoe UI", 8),
            bg=THEME["surface"],
            fg=THEME["text_muted"],
            justify=tk.LEFT,
        ).pack(anchor="w", pady=(4, 10))

        entry_key = tk.Entry(
            modal,
            show="*",
            font=("Segoe UI", 10),
            bg=THEME["bg"],
            fg=THEME["text"],
            relief=tk.SOLID,
            bd=1,
        )
        entry_key.pack(fill=tk.X, ipady=6)
        entry_key.focus_set()

        def save():
            key = entry_key.get().strip()
            if self._on_save_key and key:
                self._on_save_key(key)
                self.btn_key_onboarding.pack_forget()
                self.btn_key.pack_forget()
            modal.destroy()

        tk.Button(
            modal,
            text="Salvar chave",
            command=save,
            bg=THEME["primary"],
            fg="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            relief=tk.FLAT,
            cursor="hand2",
            pady=8,
        ).pack(fill=tk.X, pady=(14, 0))

    def _handle_send(self, event=None):
        if self._on_send:
            self._on_send()

    def _handle_speak(self, text=None):
        if self._on_speak:
            self._on_speak(text)

    def _handle_clear(self):
        if self._on_clear:
            self._on_clear()

    def get_input(self):
        if self._placeholder_active:
            return ""
        return self.txt_input.get().strip()

    def clear_input(self):
        self.txt_input.delete(0, tk.END)
        self._placeholder_active = False
        self.txt_input.configure(fg=THEME["text"])
        if self.root.focus_get() != self.txt_input:
            self._restore_placeholder()

    def append(self, text):
        clean = text.strip()
        if not clean:
            return

        lower = clean.lower()

        # Mensagem do usuário
        if lower.startswith("você:") or lower.startswith("you:"):
            msg = clean.split(":", 1)[1].strip()
            self._add_user_bubble(msg)
            return

        # Feedback / Correção gramatical
        if any(tag in lower for tag in ("sugestão", "correção", "gramática", "dica", "perfeito", "sem erros")):
            is_perfect = any(ok in lower for ok in ("perfeito", "sem erros", "correto", "excelente"))
            self._add_feedback_card(clean, is_perfect=is_perfect)
            return

        # Mensagem padrão do tutor
        msg = clean.split(":", 1)[1].strip() if lower.startswith(("tutor:", "ai:", "teach:")) else clean
        self._add_tutor_bubble(msg)

    def _add_user_bubble(self, text):
        row = tk.Frame(self.messages_frame, bg=THEME["bg"])
        row.pack(fill=tk.X, pady=(6, 2))

        wrapper = tk.Frame(row, bg=THEME["bg"])
        wrapper.pack(side=tk.RIGHT)

        bubble = tk.Label(
            wrapper,
            text=text,
            font=("Segoe UI", 10),
            bg=THEME["primary"],
            fg="#FFFFFF",
            wraplength=270,
            justify=tk.LEFT,
            padx=14,
            pady=10,
        )
        bubble.pack(anchor="e")

        tk.Button(
            wrapper,
            text="🔊 Ouvir",
            command=lambda t=text: self._handle_speak(t),
            bg=THEME["bg"],
            fg=THEME["text_muted"],
            font=("Segoe UI", 8, "bold"),
            relief=tk.FLAT,
            cursor="hand2",
            padx=2,
        ).pack(anchor="e", pady=(2, 0))

    def _add_tutor_bubble(self, text):
        row = tk.Frame(self.messages_frame, bg=THEME["bg"])
        row.pack(fill=tk.X, pady=(6, 4))

        bubble = tk.Frame(
            row,
            bg=THEME["surface"],
            highlightthickness=1,
            highlightbackground=THEME["border"],
            padx=14,
            pady=10,
        )
        bubble.pack(side=tk.LEFT)

        tk.Label(
            bubble,
            text=text,
            font=("Segoe UI", 10),
            bg=THEME["surface"],
            fg=THEME["text"],
            wraplength=270,
            justify=tk.LEFT,
        ).pack(anchor="w")

    def _add_feedback_card(self, text, is_perfect=False):
        row = tk.Frame(self.messages_frame, bg=THEME["bg"])
        row.pack(fill=tk.X, pady=(0, 6))

        if is_perfect:
            badge = tk.Label(
                row,
                text="✓ Gramática perfeita",
                font=("Segoe UI", 8, "bold"),
                bg=THEME["secondary_light"],
                fg=THEME["secondary_text"],
                padx=10,
                pady=4,
            )
            badge.pack(side=tk.RIGHT)
            return

        card = tk.Frame(
            row,
            bg=THEME["warning_bg"],
            highlightthickness=1,
            highlightbackground=THEME["warning_border"],
            padx=12,
            pady=8,
        )
        card.pack(side=tk.RIGHT)

        tk.Label(
            card,
            text=f"💡 {text}",
            font=("Segoe UI", 9),
            bg=THEME["warning_bg"],
            fg=THEME["warning_text"],
            wraplength=260,
            justify=tk.LEFT,
        ).pack(anchor="w")

    def clear_history(self):
        for widget in self.messages_frame.winfo_children():
            widget.destroy()

    def scroll_to_end(self):
        self.root.update_idletasks()
        self.canvas.yview_moveto(1.0)

    def show_typing(self):
        self.hide_typing()
        self._typing_row = tk.Frame(self.messages_frame, bg=THEME["bg"])
        self._typing_row.pack(fill=tk.X, pady=(4, 4))
        self._typing_label = tk.Label(
            self._typing_row,
            text="Teach AI está digitando",
            font=("Segoe UI", 9, "italic"),
            bg=THEME["bg"],
            fg=THEME["text_muted"],
            padx=8,
        )
        self._typing_label.pack(side=tk.LEFT)
        self._typing_step = 0
        self._typing_after_id = None
        self._animate_typing()
        self.scroll_to_end()

    def _animate_typing(self):
        if not hasattr(self, "_typing_label") or self._typing_label is None:
            return
        dots = "." * (self._typing_step % 4)
        self._typing_label.configure(text=f"Teach AI está digitando{dots}")
        self._typing_step += 1
        self._typing_after_id = self.root.after(400, self._animate_typing)

    def hide_typing(self):
        if hasattr(self, "_typing_after_id") and self._typing_after_id is not None:
            self.root.after_cancel(self._typing_after_id)
            self._typing_after_id = None
        self._typing_label = None
        if hasattr(self, "_typing_row") and self._typing_row is not None:
            self._typing_row.destroy()
            self._typing_row = None
