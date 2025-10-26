from sql.user_service import has_permission, get_user_by_username
from mongo.log_service import log_action

if __name__ == "__main__":
    print("=== Vérification des permissions utilisateurs ===\n")

    while True:
        username = input("Entrez le nom de l'utilisateur (ou 'exit' pour quitter) : ")
        if username.lower() == "exit":
            print("Fin du programme.")
            break

        user = get_user_by_username(username)
        if not user:
            print(f"❌ Utilisateur '{username}' non trouvé.\n")
            continue

        user_id = user['id']

        perm = input(f"Entrez la permission à vérifier pour {username} : ")
        if has_permission(user_id, perm):
            print(f"✅ {username} a la permission : {perm}")
            log_action(user_id, "CHECK_PERMISSION", perm, "success")
        else:
            print(f"❌ {username} n'a PAS la permission : {perm}")
            log_action(user_id, "CHECK_PERMISSION", perm, "failed")
        
        print()
