# # import json
# # import os
# # from datetime import datetime

# # LOG_FILE = "logs.json"


# # def load_logs():
# #     if not os.path.exists(LOG_FILE):
# #         return []
# #     with open(LOG_FILE, "r") as f:
# #         return json.load(f)


# # def save_logs(logs):
# #     with open(LOG_FILE, "w") as f:
# #         json.dump(logs, f, indent=4)


# # def add_log(entry):
# #     logs = load_logs()
# #     logs.append(entry)
# #     save_logs(logs)


# # def get_logs():
# #     return load_logs()

# import json
# import os

# LOG_FILE = "logs.json"


# def load_logs():
#     if not os.path.exists(LOG_FILE):
#         return []
#     with open(LOG_FILE, "r") as f:
#         return json.load(f)


# def save_logs(logs):
#     with open(LOG_FILE, "w") as f:
#         json.dump(logs, f, indent=2)


# def add_log(entry):
#     logs = load_logs()
#     logs.append(entry)
#     save_logs(logs)


# def get_logs():
#     return load_logs()

# # Add to audit.py — replaces the JSON file approach
# import sqlite3
# from datetime import datetime

# DB = "aegis.db"

# def init_db():
#     conn = sqlite3.connect(DB)
#     conn.execute("""CREATE TABLE IF NOT EXISTS logs (
#         id INTEGER PRIMARY KEY AUTOINCREMENT,
#         command TEXT,
#         action TEXT,
#         risk TEXT,
#         reason TEXT,
#         armoriq_verified INTEGER,
#         timestamp TEXT
#     )""")
#     conn.commit()
#     conn.close()

# def add_log(entry):
#     conn = sqlite3.connect(DB)
#     r = entry.get("result", {})
#     conn.execute("""INSERT INTO logs 
#         (command, action, risk, reason, armoriq_verified, timestamp)
#         VALUES (?,?,?,?,?,?)""",
#         (entry.get("command"), r.get("action"), r.get("risk"),
#          r.get("reason"), int(r.get("armoriq_verified", False)),
#          datetime.now().isoformat()))
#     conn.commit()
#     conn.close()

# def get_logs():
#     conn = sqlite3.connect(DB)
#     rows = conn.execute("SELECT * FROM logs ORDER BY id DESC LIMIT 100").fetchall()
#     conn.close()
#     return [{"id":r[0],"command":r[1],"action":r[2],"risk":r[3],
#              "reason":r[4],"armoriq_verified":bool(r[5]),"timestamp":r[6]} for r in rows]


import sqlite3
from datetime import datetime

DB = "aegis.db"

def init_db():
    conn = sqlite3.connect(DB)
    conn.execute("""CREATE TABLE IF NOT EXISTS logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        command TEXT,
        action TEXT,
        risk TEXT,
        reason TEXT,
        resource TEXT,
        armoriq_verified INTEGER,
        timestamp TEXT
    )""")
    conn.commit()
    conn.close()

def add_log(entry):
    conn = sqlite3.connect(DB)
    r = entry.get("result", {})
    conn.execute(
        """INSERT INTO logs 
        (command, action, risk, reason, resource, armoriq_verified, timestamp)
        VALUES (?,?,?,?,?,?,?)""",
        (
            entry.get("command"),
            r.get("action"),
            r.get("risk"),
            r.get("reason"),
            r.get("resource", "—"),
            int(r.get("armoriq_verified", False)),
            datetime.now().isoformat()
        )
    )
    conn.commit()
    conn.close()

def get_logs():
    conn = sqlite3.connect(DB)
    rows = conn.execute(
        "SELECT * FROM logs ORDER BY id DESC LIMIT 100"
    ).fetchall()
    conn.close()
    return [
        {
            "id": r[0],
            "command": r[1],
            "action": r[2],
            "risk": r[3],
            "reason": r[4],
            "resource": r[5],
            "armoriq_verified": bool(r[6]),
            "timestamp": r[7]
        }
        for r in rows
    ]