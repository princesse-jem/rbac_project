from datetime import datetime
from mongo.mongo_db import get_mongo

def log_action(user_id, action, target, status, ip="127.0.0.1"):
    db = get_mongo()
    log = {
        "user_id": user_id,
        "action": action,
        "target": target,
        "timestamp": datetime.utcnow(),
        "ip": ip,
        "status": status
    }
    db.activity_logs.insert_one(log)
    print(f"[LOG] {action} by user {user_id} → {status}")
