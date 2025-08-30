import sqlite3

def getAllDevices(userid):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM devices WHERE user_id=?", (userid,))
    devices = cursor.fetchall()
    conn.close()
    return devices
def getDeviceIdByName(device_id,user_name,device_type):
    user_id = getUserIdByName(user_name)
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    print(f"Searching for device: {device_id}, user: {user_id}, type: {device_type}")
    if(device_type == 'lightlevel'):
        device_type = 'light_sensor'
    if(device_type == 'humidity'):
        device_type = 'humidity_sensor'
    if(device_type == 'temperature'):
        device_type = 'temp_sensor'
    cursor.execute("SELECT id FROM devices WHERE name=? AND user_id=? AND type=?", (device_id, user_id, device_type))
    device = cursor.fetchone()
    conn.close()
    print(f"Found device ID: {device[0] if device else 'None'}")
    return device[0] if device else None
def getDeviceNameById(device_id):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM devices WHERE id=?", (device_id,))
    device = cursor.fetchone()
    conn.close()
    return device[0] if device else None
def getDeviceTypeById(device_id):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute("SELECT type FROM devices WHERE id=?", (device_id,))
    device = cursor.fetchone()
    conn.close()
    return device[0] if device else None
def addDevice(device_name, user_id, device_type):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    device_name = device_name.replace(" ", "_")  
    cursor.execute("INSERT INTO devices (name, user_id, type) VALUES (?, ?, ?)", (device_name, user_id, device_type))
    conn.commit()
def deleteDevice(device_id):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM devices WHERE id=?", (device_id,))
    conn.commit()
    conn.close()
def getUserIdByName(user_name):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE username=?", (user_name,))
    user = cursor.fetchone()
    conn.close()
    return user[0] if user else None

def updateDeviceNameValue(device_id, value):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute("UPDATE devices SET current_value=? WHERE id=?", (value, device_id))
    conn.commit()
    conn.close()