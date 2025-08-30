# -- Table for storing activation conditions
# CREATE TABLE activation_conditions (
#     id INTEGER PRIMARY KEY AUTOINCREMENT,
#     device_id INTEGER NOT NULL,
#     operation TEXT NOT NULL,       -- e.g., '>', '<', '=', '>=', '<='
#     threshold TEXT NOT NULL,       -- numeric threshold for condition
#     automation_id INTEGER NOT NULL,
#     FOREIGN KEY(device_id) REFERENCES devices(id),
#     FOREIGN KEY(automation_id) REFERENCES automation(id)
# );

# -- Table for storing activation actions
# CREATE TABLE activation_actions (
#     id INTEGER PRIMARY KEY AUTOINCREMENT,
#     device_id INTEGER,
#     automation_id INTEGER,
#     action_text TEXT,              -- description of what to do
#     FOREIGN KEY(device_id) REFERENCES devices(id),
#     FOREIGN KEY(automation_id) REFERENCES automation(id)
# );

# -- Main automation table linking condition to action
# CREATE TABLE automation (
#     id INTEGER PRIMARY KEY AUTOINCREMENT,
#     name TEXT,            -- descriptive name for the automation
#     user_id INTEGER NOT NULL,
#     FOREIGN KEY(user_id) REFERENCES users(id)
# );
import sqlite3
def addAutomation(user_id):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO automation (name, user_id) VALUES (?, ?)",
        ("New Automation", user_id)
    )
    automation_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return automation_id
def updateAutomation(automation_id, name):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE automation SET name=? WHERE id=?",
        (name, automation_id)
    )
    conn.commit()
    conn.close()
def getAutomation(automation_id):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM automation WHERE id=?",
        (automation_id,)
    )
    automation = cursor.fetchone()
    conn.close()
    return automation
def getAllAutomations(user_id):
    conn = sqlite3.connect('iot_data.db')
    conn.row_factory = sqlite3.Row  # allows dict-like access
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM automation WHERE user_id=?",
        (user_id,)
    )
    automations = cursor.fetchall()
    conn.close()
    return automations
def deleteAutomation(automation_id):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM automation WHERE id=?",
        (automation_id,)
    )
    conn.commit()
    conn.close()
def addCondition(automation_id, device_id, operation, threshold):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO activation_conditions (device_id, operation, threshold, automation_id) VALUES (?, ?, ?, ?)",
        (device_id, operation, threshold, automation_id)
    )
    conn.commit()
    conn.close()
def deleteCondition(condition_id):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM activation_conditions WHERE id=?",
        (condition_id,)
    )
    conn.commit()
    conn.close()
def getConditions(automation_id):
    conn = sqlite3.connect('iot_data.db')
    conn.row_factory = sqlite3.Row  # So we can access columns by name
    cursor = conn.cursor()

    cursor.execute("""
        SELECT ac.id AS condition_id,
               ac.operation,
               ac.threshold,
               d.id AS device_id,
               d.name AS device_name,
               d.type AS device_type
        FROM activation_conditions ac
        JOIN devices d ON ac.device_id = d.id
        WHERE ac.automation_id = ?
    """, (automation_id,))

    conditions = cursor.fetchall()
    conn.close()
    return conditions
def addAction(automation_id, device_id, action_text):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO activation_actions (device_id, automation_id, action_text) VALUES (?, ?, ?)",
        (device_id, automation_id, action_text)
    )
    conn.commit()
    conn.close()
def getActions(automation_id):
    conn = sqlite3.connect('iot_data.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("""
        SELECT aa.id AS action_id,
               aa.action_text,
               d.id AS device_id,
               d.name AS device_name,
               d.type AS device_type
        FROM activation_actions aa
        JOIN devices d ON aa.device_id = d.id
        WHERE aa.automation_id = ?
    """, (automation_id,))
    actions = cursor.fetchall()
    conn.close()
    return actions
def deleteAction(action_id):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM activation_actions WHERE id=?",
        (action_id,)
    )
    conn.commit()
    conn.close()
    
