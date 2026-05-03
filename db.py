"""
db.py — Module de connexion et opérations MongoDB
"""

from pymongo import MongoClient, ASCENDING
from pymongo.errors import ConnectionFailure, DuplicateKeyError
from datetime import datetime


# ─── Connexion ───────────────────────────────────────────────────────────────

def get_db():
    """Retourne la base de données. Lève une exception si la connexion échoue."""
    try:
        client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=3000)
        client.admin.command("ping")          # vérifie la connexion
        db = client["user_management"]

        # Index unique sur phone_number (créé une seule fois)
        db["users"].create_index([("phone_number", ASCENDING)], unique=True)

        return db
    except ConnectionFailure as e:
        raise ConnectionError(f"Impossible de se connecter à MongoDB : {e}")


# ─── CRUD ─────────────────────────────────────────────────────────────────────

def insert_user(first_name, last_name, birth_date, birth_place, phone_number):
    """
    Ajoute un nouvel utilisateur.
    Retourne (True, "Succès") ou (False, "message d'erreur").
    """
    db = get_db()
    doc = {
        "first_name": first_name.strip(),
        "last_name": last_name.strip(),
        "birth_date": birth_date.strip(),
        "birth_place": birth_place.strip(),
        "phone_number": phone_number.strip(),
    }
    try:
        db["users"].insert_one(doc)
        return True, "Utilisateur ajouté avec succès."
    except DuplicateKeyError:
        return False, "Ce numéro de téléphone existe déjà."
    except Exception as e:
        return False, str(e)


def get_all_users():
    """Retourne la liste de tous les utilisateurs (sans le champ _id interne)."""
    db = get_db()
    return list(db["users"].find({}, {"_id": 0}))


def search_users(query: str):
    """
    Recherche dans tous les champs textuels.
    Retourne la liste des documents correspondants.
    """
    db = get_db()
    if not query.strip():
        return get_all_users()

    regex = {"$regex": query.strip(), "$options": "i"}
    filtre = {
        "$or": [
            {"first_name": regex},
            {"last_name": regex},
            {"birth_date": regex},
            {"birth_place": regex},
            {"phone_number": regex},
        ]
    }
    return list(db["users"].find(filtre, {"_id": 0}))


def update_user(old_phone, first_name, last_name, birth_date, birth_place, new_phone):
    """
    Met à jour l'utilisateur identifié par old_phone.
    Retourne (True, "Succès") ou (False, "message d'erreur").
    """
    db = get_db()
    update_doc = {
        "$set": {
            "first_name": first_name.strip(),
            "last_name": last_name.strip(),
            "birth_date": birth_date.strip(),
            "birth_place": birth_place.strip(),
            "phone_number": new_phone.strip(),
        }
    }
    try:
        result = db["users"].update_one({"phone_number": old_phone}, update_doc)
        if result.matched_count == 0:
            return False, "Utilisateur introuvable."
        return True, "Utilisateur mis à jour avec succès."
    except DuplicateKeyError:
        return False, "Ce numéro de téléphone est déjà utilisé par un autre utilisateur."
    except Exception as e:
        return False, str(e)


def delete_user(phone_number):
    """
    Supprime l'utilisateur correspondant au numéro de téléphone.
    Retourne (True, "Succès") ou (False, "message d'erreur").
    """
    db = get_db()
    try:
        result = db["users"].delete_one({"phone_number": phone_number})
        if result.deleted_count == 0:
            return False, "Utilisateur introuvable."
        return True, "Utilisateur supprimé avec succès."
    except Exception as e:
        return False, str(e)


# ─── Validation ───────────────────────────────────────────────────────────────

def validate_fields(first_name, last_name, birth_date, birth_place, phone_number):
    """
    Valide tous les champs. Retourne (True, "") si OK, sinon (False, "erreur").
    """
    if not all([first_name.strip(), last_name.strip(),
                birth_date.strip(), birth_place.strip(), phone_number.strip()]):
        return False, "Tous les champs sont obligatoires."

    # Format date YYYY-MM-DD
    try:
        datetime.strptime(birth_date.strip(), "%Y-%m-%d")
    except ValueError:
        return False, "Format de date invalide. Utilisez YYYY-MM-DD."

    # Téléphone : chiffres uniquement, 10 chiffres min
    phone_clean = phone_number.strip().replace(" ", "")
    if not phone_clean.lstrip("+").isdigit() or len(phone_clean.lstrip("+")) < 9:
        return False, "Numéro de téléphone invalide (minimum 9 chiffres)."

    return True, ""