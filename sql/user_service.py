import mysql.connector
import bcrypt
from sql.db import get_connection  # suppose que tu as une fonction get_connection() pour MySQL

# -----------------------------
# Créer un utilisateur
# -----------------------------
def create_user(username, password, email, role_id=None, actor_id=0):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)

    # Vérifier si l'utilisateur existe déjà
    cur.execute("SELECT id FROM users WHERE username=%s", (username,))
    row = cur.fetchone()
    if row:
        user_id = row['id']  # réutilise l'id existant
    else:
        # Hash du mot de passe
        pwd_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        cur.execute(
            "INSERT INTO users (username, password_hash, email, created_at) VALUES (%s,%s,%s,NOW())",
            (username, pwd_hash, email)
        )
        user_id = cur.lastrowid

        # Associer au rôle si fourni
        if role_id:
            cur.execute("INSERT INTO role_user (user_id, role_id) VALUES (%s,%s)", (user_id, role_id))
        conn.commit()

        # Log dans MongoDB si souhaité
        try:
            from mongo.log_service import log_action
            log_action(actor_id, "CREATE_USER", f"user:{user_id}", "success")
        except ImportError:
            pass  # pas de Mongo si module manquant

    cur.close()
    conn.close()
    return user_id

# -----------------------------
# Vérifier si un utilisateur a une permission
# -----------------------------
def has_permission(user_id, permission_name):
    conn = get_connection()
    cur = conn.cursor()

    query = """
    SELECT COUNT(*) 
    FROM users u
    JOIN role_user ru ON u.id = ru.user_id
    JOIN permission_role pr ON ru.role_id = pr.role_id
    JOIN permissions p ON pr.permission_id = p.id
    WHERE u.id = %s AND p.name = %s
    """
    cur.execute(query, (user_id, permission_name))
    count = cur.fetchone()[0]

    cur.close()
    conn.close()
    return count > 0

# -----------------------------
# Récupérer un utilisateur par nom
# -----------------------------
def get_user_by_username(username):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT id, username FROM users WHERE username=%s", (username,))
    user = cur.fetchone()
    cur.close()
    conn.close()
    return user
