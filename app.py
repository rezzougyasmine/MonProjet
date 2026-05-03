import tkinter as tk
from tkinter import ttk, messagebox
import re

from db import get_all_users, insert_user, search_users, delete_user, update_user

# ===== Fenêtre =====
root = tk.Tk()
root.title("User Management")
root.geometry("900x500")

# ===== Champs =====
tk.Label(root, text="First Name").grid(row=0, column=0)
entry_first = tk.Entry(root)
entry_first.grid(row=0, column=1)

tk.Label(root, text="Last Name").grid(row=1, column=0)
entry_last = tk.Entry(root)
entry_last.grid(row=1, column=1)

tk.Label(root, text="Birth Date").grid(row=2, column=0)
entry_birth = tk.Entry(root)
entry_birth.grid(row=2, column=1)

tk.Label(root, text="Birth Place").grid(row=3, column=0)
entry_place = tk.Entry(root)
entry_place.grid(row=3, column=1)

tk.Label(root, text="Phone").grid(row=4, column=0)
entry_phone = tk.Entry(root)
entry_phone.grid(row=4, column=1)

# ===== Tableau =====
tree = ttk.Treeview(root, columns=("first", "last", "birth", "place", "phone"), show="headings")

for col in ("first", "last", "birth", "place", "phone"):
    tree.heading(col, text=col)

tree.grid(row=6, column=0, columnspan=5)

# ===== VALIDATION =====
def validate_fields():
    if (entry_first.get() == "" or
        entry_last.get() == "" or
        entry_birth.get() == "" or
        entry_place.get() == "" or
        entry_phone.get() == ""):
        
        messagebox.showerror("Erreur", "Tous les champs sont obligatoires")
        return False
    return True

def validate_date(date):
    pattern = r"^\d{4}-\d{2}-\d{2}$"
    if not re.match(pattern, date):
        messagebox.showerror("Erreur", "Date invalide (YYYY-MM-DD)")
        return False
    return True

def phone_exists(phone):
    results = search_users({"phone_number": phone})
    return len(results) > 0

# ===== Charger données =====
def load_users():
    for row in tree.get_children():
        tree.delete(row)

    try:
        for user in get_all_users():
            tree.insert("", "end", values=(
                user.get("first_name"),
                user.get("last_name"),
                user.get("birth_date"),
                user.get("birth_place"),
                user.get("phone_number")
            ))
    except Exception as e:
        messagebox.showerror("Erreur DB", str(e))

# ===== Ajouter =====
def add_user():
    if not validate_fields():
        return
    if not validate_date(entry_birth.get()):
        return
    if phone_exists(entry_phone.get()):
        messagebox.showerror("Erreur", "Numéro déjà utilisé")
        return

    user = {
        "first_name": entry_first.get(),
        "last_name": entry_last.get(),
        "birth_date": entry_birth.get(),
        "birth_place": entry_place.get(),
        "phone_number": entry_phone.get()
    }

    try:
        insert_user(user)
        messagebox.showinfo("Succès", "Utilisateur ajouté")
        load_users()
        clear_fields()
    except Exception as e:
        messagebox.showerror("Erreur", str(e))

tk.Button(root, text="Ajouter", command=add_user).grid(row=5, column=0)

# ===== Sélection =====
def select_user(event):
    selected = tree.selection()
    if selected:
        values = tree.item(selected[0])["values"]

        entry_first.delete(0, tk.END)
        entry_first.insert(0, values[0])

        entry_last.delete(0, tk.END)
        entry_last.insert(0, values[1])

        entry_birth.delete(0, tk.END)
        entry_birth.insert(0, values[2])

        entry_place.delete(0, tk.END)
        entry_place.insert(0, values[3])

        entry_phone.delete(0, tk.END)
        entry_phone.insert(0, values[4])

tree.bind("<ButtonRelease-1>", select_user)

# ===== Modifier =====
def update():
    selected = tree.selection()
    if selected:
        if not validate_fields():
            return
        if not validate_date(entry_birth.get()):
            return

        old_phone = tree.item(selected[0])["values"][4]
        new_phone = entry_phone.get()

        if new_phone != old_phone and phone_exists(new_phone):
            messagebox.showerror("Erreur", "Numéro déjà utilisé")
            return

        new_data = {
            "first_name": entry_first.get(),
            "last_name": entry_last.get(),
            "birth_date": entry_birth.get(),
            "birth_place": entry_place.get(),
            "phone_number": new_phone
        }

        try:
            update_user(old_phone, new_data)
            messagebox.showinfo("Succès", "Utilisateur modifié")
            load_users()
        except Exception as e:
            messagebox.showerror("Erreur", str(e))

tk.Button(root, text="Modifier", command=update).grid(row=5, column=1)

# ===== Supprimer =====
def delete():
    selected = tree.selection()
    if selected:
        confirm = messagebox.askyesno("Confirmation", "Supprimer cet utilisateur ?")
        if confirm:
            try:
                phone = tree.item(selected[0])["values"][4]
                delete_user(phone)
                messagebox.showinfo("Succès", "Utilisateur supprimé")
                load_users()
            except Exception as e:
                messagebox.showerror("Erreur", str(e))

tk.Button(root, text="Supprimer", command=delete).grid(row=5, column=2)

# ===== Recherche =====
search_entry = tk.Entry(root)
search_entry.grid(row=0, column=3)

def search():
    query = search_entry.get()

    results = search_users({
        "$or": [
            {"first_name": {"$regex": query, "$options": "i"}},
            {"last_name": {"$regex": query, "$options": "i"}},
            {"phone_number": {"$regex": query, "$options": "i"}}
        ]
    })

    for row in tree.get_children():
        tree.delete(row)

    for user in results:
        tree.insert("", "end", values=(
            user.get("first_name"),
            user.get("last_name"),
            user.get("birth_date"),
            user.get("birth_place"),
            user.get("phone_number")
        ))

tk.Button(root, text="Rechercher", command=search).grid(row=0, column=4)

# ===== Clear =====
def clear_fields():
    entry_first.delete(0, tk.END)
    entry_last.delete(0, tk.END)
    entry_birth.delete(0, tk.END)
    entry_place.delete(0, tk.END)
    entry_phone.delete(0, tk.END)

tk.Button(root, text="Clear", command=clear_fields).grid(row=5, column=3)

# ===== Démarrage =====
load_users()
root.mainloop()