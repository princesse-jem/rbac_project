cdfrom sql.db import get_connection
from mongo.log_service import log_action

def create_role(name, description, actor_id=0):
    conn = get_connection()
    cur = conn.cursor()

    # vérifier si le rôle existe déjà
    cur.execute("SELECT id FROM roles WHERE name=%s", (name,))
    row = cur.fetchone()
    if row:
        role_id = row[0]  # réutilise l'id existant
    else:
        cur.execute("INSERT INTO roles (name, description) VALUES (%s,%s)", (name, description))
        role_id = cur.lastrowid
        conn.commit()
        # log uniquement si création
        from mongo.log_service import log_action
        log_action(actor_id, "CREATE_ROLE", f"role:{role_id}", "success")

    cur.close()
    conn.close()
    return role_id

def assign_permission(role_id, permission_id, actor_id=0):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("INSERT INTO permission_role (role_id, permission_id) VALUES (%s,%s)", (role_id, permission_id))
    conn.commit()

    cur.close()
    conn.close()

    log_action(actor_id, "ASSIGN_PERMISSION", f"role:{role_id}->perm:{permission_id}", "success")
