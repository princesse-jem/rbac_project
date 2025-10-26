from faker import Faker
import mysql.connector
import bcrypt
import random

fake = Faker()

DB = {
    'host': 'localhost',
    'port': 3306,
    'database': 'bdd_project',
    'user': 'root',
    'password': ''
}

# Connexion d'abord
conn = mysql.connector.connect(**DB)
cur = conn.cursor()

# Vérifier si la table roles est vide
cur.execute("SELECT COUNT(*) FROM roles;")
count = cur.fetchone()[0]

if count == 0:
    roles_data = [
        ("admin", "Administrateur avec tous les droits"),
        ("manager", "Peut gérer les utilisateurs"),
        ("user", "Utilisateur standard")
    ]
    cur.executemany("INSERT INTO roles (name, description) VALUES (%s, %s);", roles_data)
    conn.commit()
    print("✅ Rôles créés (admin, manager, user).")

# Charger les role ids existants
cur.execute("SELECT id FROM roles;")
roles = [r[0] for r in cur.fetchall()]
if not roles:
    raise SystemExit("❌ Pas de rôles dans la table roles — crée-les d'abord.")

# Fonction pour créer un utilisateur
def create_user(username, plain_password, email):
    pwd_hash = bcrypt.hashpw(plain_password.encode(), bcrypt.gensalt()).decode('utf-8')
    cur.execute(
        "INSERT INTO users (username, password_hash, email, created_at) VALUES (%s,%s,%s,NOW());",
        (username, pwd_hash, email)
    )
    conn.commit()
    return cur.lastrowid

try:
    for _ in range(100):  # nombre d'utilisateurs à créer
        username = fake.user_name() + str(random.randint(1,9999))
        email = fake.email()
        pwd = fake.password(length=10)
        user_id = create_user(username, pwd, email)

        print(f"User créé: {username} ({email}) id={user_id}")

        # assigner 1 à 2 rôles aléatoires
        assigned = random.sample(roles, k=random.choice([1,1,2]))
        for r in assigned:
            cur.execute(
                "INSERT IGNORE INTO role_user (user_id, role_id) VALUES (%s,%s);",
                (user_id, r)
            )
        conn.commit()

    print("✅ Insertion terminée avec succès.")

except Exception as e:
    conn.rollback()
    print("❌ Erreur:", e)

finally:
    cur.close()
    conn.close()
