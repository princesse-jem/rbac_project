from faker import Faker
from pymongo import MongoClient
import random
from datetime import datetime

fake = Faker()

# Connexion à MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["rbac_logs"]
logs = db["activity_logs"]

actions = ["CREATE_USER", "DELETE_USER", "UPDATE_ROLE", "ASSIGN_PERMISSION", "LOGIN", "LOGOUT"]

for _ in range(50):  # nombre de logs à créer
    log = {
        "user_id": random.randint(1, 20),  # supposer que tu as 20 users SQL
        "action": random.choice(actions),
        "target": f"user:{random.randint(1, 50)}",
        "timestamp": datetime.utcnow(),
        "ip": fake.ipv4(),
        "status": random.choice(["success", "failed"])
    }
    logs.insert_one(log)

print("✅ 50 logs insérés dans MongoDB")
