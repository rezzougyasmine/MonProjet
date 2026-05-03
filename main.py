from db import insert_user, get_all_users

user = {
    "first_name": "Test",
    "last_name": "User",
    "birth_date": "2000-01-01",
    "birth_place": "Alger",
    "phone_number": "0770000000"
}

insert_user(user)

users = get_all_users()
for u in users:
    print(u)