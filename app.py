"""
app.py — Interface graphique principale (Tkinter)
Advanced User Management System
"""

import tkinter as tk
from tkinter import ttk, messagebox
import db

# ─── Palette de couleurs ──────────────────────────────────────────────────────
BG        = "#0f1117"
SURFACE   = "#1a1d27"
ACCENT    = "#4f8ef7"
ACCENT2   = "#7c3aed"
SUCCESS   = "#22c55e"
DANGER    = "#ef4444"
TEXT      = "#e2e8f0"
TEXT_DIM  = "#64748b"
BORDER    = "#2d3148"
ENTRY_BG  = "#252836"

FONT_TITLE  = ("Segoe UI", 22, "bold")
FONT_HEAD   = ("Segoe UI", 11, "bold")
FONT_BODY   = ("Segoe UI", 10)
FONT_SMALL  = ("Segoe UI", 9)
FONT_BTN    = ("Segoe UI", 10, "bold")


class UserManagementApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("User Management System")
        self.geometry("1100x680")
        self.minsize(900, 600)
        self.configure(bg=BG)

        # Variable pour l'utilisateur sélectionné (phone = clé)
        self._selected_phone = None

        self._build_ui()
        self._load_users()

    # ─── Construction de l'interface ─────────────────────────────────────────

    def _build_ui(self):
        # ── Barre de titre ──
        header = tk.Frame(self, bg=ACCENT2, height=56)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="⚙  User Management System",
            font=FONT_TITLE,
            bg=ACCENT2, fg=TEXT,
            padx=24,
        ).pack(side="left", pady=8)

        tk.Label(
            header,
            text="MongoDB · Python · Tkinter",
            font=FONT_SMALL,
            bg=ACCENT2, fg="#c4b5fd",
            padx=16,
        ).pack(side="right", pady=8)

        # ── Corps principal ──
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=18, pady=14)

        # Panneau gauche (formulaire)
        left = tk.Frame(body, bg=SURFACE, bd=0, highlightthickness=1,
                        highlightbackground=BORDER)
        left.pack(side="left", fill="y", padx=(0, 12))
        left.configure(width=310)
        left.pack_propagate(False)

        self._build_form(left)

        # Panneau droit (tableau + recherche)
        right = tk.Frame(body, bg=BG)
        right.pack(side="left", fill="both", expand=True)

        self._build_search(right)
        self._build_table(right)
        self._build_bottom_buttons(right)

    def _build_form(self, parent):
        tk.Label(parent, text="Informations utilisateur",
                 font=FONT_HEAD, bg=SURFACE, fg=ACCENT,
                 pady=14).pack(fill="x", padx=20)

        sep = tk.Frame(parent, bg=BORDER, height=1)
        sep.pack(fill="x", padx=20)

        fields = [
            ("Prénom",              "first_name"),
            ("Nom",                 "last_name"),
            ("Date de naissance",   "birth_date"),
            ("Lieu de naissance",   "birth_place"),
            ("Numéro de téléphone", "phone_number"),
        ]

        self.entries = {}
        for label_text, key in fields:
            tk.Label(parent, text=label_text, font=FONT_SMALL,
                     bg=SURFACE, fg=TEXT_DIM, anchor="w").pack(
                fill="x", padx=20, pady=(10, 0))

            entry = tk.Entry(parent, font=FONT_BODY,
                             bg=ENTRY_BG, fg=TEXT,
                             insertbackground=TEXT,
                             relief="flat", bd=6,
                             highlightthickness=1,
                             highlightcolor=ACCENT,
                             highlightbackground=BORDER)
            entry.pack(fill="x", padx=20, ipady=6)
            self.entries[key] = entry

        # Hint date
        tk.Label(parent, text="Format date : YYYY-MM-DD",
                 font=FONT_SMALL, bg=SURFACE, fg=TEXT_DIM).pack(
            anchor="w", padx=20)

        # Boutons du formulaire
        btn_frame = tk.Frame(parent, bg=SURFACE)
        btn_frame.pack(fill="x", padx=20, pady=18)

        self._btn(btn_frame, "➕  Ajouter", ACCENT,
                  self._add_user).pack(fill="x", pady=(0, 6))
        self._btn(btn_frame, "✏️  Modifier", ACCENT2,
                  self._update_user).pack(fill="x", pady=(0, 6))
        self._btn(btn_frame, "🗑  Supprimer", DANGER,
                  self._delete_user).pack(fill="x", pady=(0, 6))
        self._btn(btn_frame, "🔄  Réinitialiser", "#374151",
                  self._clear_form).pack(fill="x")

        # Message de statut
        self.status_var = tk.StringVar(value="")
        self.status_lbl = tk.Label(parent, textvariable=self.status_var,
                                   font=FONT_SMALL, bg=SURFACE, fg=SUCCESS,
                                   wraplength=260, justify="left")
        self.status_lbl.pack(padx=20, pady=6)

    def _build_search(self, parent):
        search_frame = tk.Frame(parent, bg=BG)
        search_frame.pack(fill="x", pady=(0, 8))

        tk.Label(search_frame, text="🔍", font=("Segoe UI", 13),
                 bg=BG, fg=ACCENT).pack(side="left")

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._search_users())

        search_entry = tk.Entry(search_frame, textvariable=self.search_var,
                                font=FONT_BODY, bg=ENTRY_BG, fg=TEXT,
                                insertbackground=TEXT, relief="flat", bd=6,
                                highlightthickness=1, highlightcolor=ACCENT,
                                highlightbackground=BORDER)
        search_entry.pack(side="left", fill="x", expand=True, ipady=6, padx=8)

        tk.Label(search_frame, text="Recherche en temps réel",
                 font=FONT_SMALL, bg=BG, fg=TEXT_DIM).pack(side="right")

    def _build_table(self, parent):
        cols = ("Prénom", "Nom", "Date naiss.", "Lieu naiss.", "Téléphone")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Custom.Treeview",
                        background=SURFACE, fieldbackground=SURFACE,
                        foreground=TEXT, rowheight=30,
                        borderwidth=0, font=FONT_BODY)
        style.configure("Custom.Treeview.Heading",
                        background=ACCENT2, foreground=TEXT,
                        font=FONT_HEAD, borderwidth=0, relief="flat")
        style.map("Custom.Treeview",
                  background=[("selected", ACCENT)],
                  foreground=[("selected", "#fff")])

        frame = tk.Frame(parent, bg=BORDER, bd=1)
        frame.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(frame, columns=cols, show="headings",
                                 style="Custom.Treeview", selectmode="browse")

        widths = [130, 130, 120, 160, 140]
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center", minwidth=80)

        vsb = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)

        self.tree.bind("<<TreeviewSelect>>", self._on_row_select)

        # Alternance de couleurs
        self.tree.tag_configure("even", background=SURFACE)
        self.tree.tag_configure("odd",  background="#1f2235")

    def _build_bottom_buttons(self, parent):
        bar = tk.Frame(parent, bg=BG)
        bar.pack(fill="x", pady=(8, 0))

        self.count_lbl = tk.Label(bar, text="0 utilisateur(s)",
                                  font=FONT_SMALL, bg=BG, fg=TEXT_DIM)
        self.count_lbl.pack(side="left")

        self._btn(bar, "↻  Actualiser", "#374151",
                  self._load_users).pack(side="right")

    # ─── Actions ─────────────────────────────────────────────────────────────

    def _add_user(self):
        vals = self._get_form_values()
        ok, msg = db.validate_fields(*vals)
        if not ok:
            return self._show_status(msg, error=True)

        ok, msg = db.insert_user(*vals)
        self._show_status(msg, error=not ok)
        if ok:
            self._load_users()
            self._clear_form()

    def _update_user(self):
        if not self._selected_phone:
            return self._show_status("Sélectionnez un utilisateur à modifier.", error=True)

        vals = self._get_form_values()
        ok, msg = db.validate_fields(*vals)
        if not ok:
            return self._show_status(msg, error=True)

        ok, msg = db.update_user(self._selected_phone, *vals)
        self._show_status(msg, error=not ok)
        if ok:
            self._selected_phone = None
            self._load_users()
            self._clear_form()

    def _delete_user(self):
        if not self._selected_phone:
            return self._show_status("Sélectionnez un utilisateur à supprimer.", error=True)

        confirm = messagebox.askyesno(
            "Confirmer la suppression",
            f"Supprimer l'utilisateur avec le téléphone :\n{self._selected_phone} ?",
            icon="warning"
        )
        if not confirm:
            return

        ok, msg = db.delete_user(self._selected_phone)
        self._show_status(msg, error=not ok)
        if ok:
            self._selected_phone = None
            self._load_users()
            self._clear_form()

    def _search_users(self):
        query = self.search_var.get()
        users = db.search_users(query)
        self._populate_table(users)

    def _load_users(self):
        users = db.get_all_users()
        self._populate_table(users)

    def _on_row_select(self, event):
        selected = self.tree.focus()
        if not selected:
            return
        values = self.tree.item(selected, "values")
        if not values:
            return

        keys = ["first_name", "last_name", "birth_date", "birth_place", "phone_number"]
        self._clear_form()
        for key, val in zip(keys, values):
            self.entries[key].insert(0, val)

        self._selected_phone = values[4]   # phone_number = 5ème colonne

    # ─── Utilitaires ─────────────────────────────────────────────────────────

    def _get_form_values(self):
        return (
            self.entries["first_name"].get(),
            self.entries["last_name"].get(),
            self.entries["birth_date"].get(),
            self.entries["birth_place"].get(),
            self.entries["phone_number"].get(),
        )

    def _clear_form(self):
        for entry in self.entries.values():
            entry.delete(0, tk.END)
        self._selected_phone = None
        self.status_var.set("")

    def _populate_table(self, users):
        self.tree.delete(*self.tree.get_children())
        for i, user in enumerate(users):
            tag = "even" if i % 2 == 0 else "odd"
            self.tree.insert("", "end", values=(
                user.get("first_name", ""),
                user.get("last_name", ""),
                user.get("birth_date", ""),
                user.get("birth_place", ""),
                user.get("phone_number", ""),
            ), tags=(tag,))
        self.count_lbl.config(text=f"{len(users)} utilisateur(s)")

    def _show_status(self, msg, error=False):
        self.status_lbl.config(fg=DANGER if error else SUCCESS)
        self.status_var.set(msg)

    @staticmethod
    def _btn(parent, text, color, command):
        return tk.Button(
            parent, text=text, font=FONT_BTN,
            bg=color, fg=TEXT, activebackground=color,
            activeforeground=TEXT, relief="flat",
            cursor="hand2", pady=9, bd=0,
            command=command,
        )


# ─── Point d'entrée ──────────────────────────────────────────────────────────

if __name__ == "__main__":
    try:
        db.get_db()          # test connexion avant d'ouvrir l'interface
    except ConnectionError as e:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Erreur de connexion", str(e))
        root.destroy()
        raise SystemExit(1)

    app = UserManagementApp()
    app.mainloop()