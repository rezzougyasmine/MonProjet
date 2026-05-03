from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

def get_database():
    try:
        client = MongoClient("mongodb://localhost:27017/")
        client.admin.command("ping")  # tester la connexion
        print("Connexion à MongoDB réussie ")
        return client["user_management"]
    except ConnectionFailure:
        print("Erreur de connexion à MongoDB ")
        return None

def get_collection():
    db = get_database()
    if db is not None:
        return db["users"]
    return None


#        CRUD     #
def insert_user(user):
    collection = get_collection()
    if collection is not None:
        try:
            collection.insert_one(user)
            print("Utilisateur ajouté ")
        except Exception as e:
            print("Erreur lors de l'insertion :", e)

def get_all_users():
    collection = get_collection()
    if collection is not None:
        return list(collection.find())
    return []

def search_users(query):
    collection = get_collection()
    if collection is not None:
        return list(collection.find(query))
    return []

def update_user(phone_number, new_data):
    collection = get_collection()
    if collection is not None:
        result = collection.update_one(
            {"phone_number": phone_number},
            {"$set": new_data}
        )
        if result.modified_count > 0:
            print("Utilisateur mis à jour ")
        else:
            print("Aucune modification ")

def delete_user(phone_number):
    collection = get_collection()
    if collection is not None:
        result = collection.delete_one({"phone_number": phone_number})
        if result.deleted_count > 0:
            print("Utilisateur supprimé ✅")
        else:
            print("Utilisateur non trouvé ❗")
            
# Gérer les exceptions de connexion MongoDB(6)
from pymongo.errors import ConnectionFailure

def get_database():
    try:
        client = MongoClient("mongodb://localhost:27017/")
        client.admin.command("ping")
        return client["user_management"]
    except ConnectionFailure:
        print("Erreur connexion MongoDB ❌")
        return None

