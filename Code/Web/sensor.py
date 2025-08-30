import sqlite3
def addTempertureData(device_id,timestamp, temperature):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO temperature_data (device_id, timestamp, temperature) VALUES (?, ?, ?)", 
                   (device_id, timestamp, temperature))
    conn.commit()
    conn.close()

# New sensor data functions
def addPirMotionData(device_id, timestamp, motion_detected):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO pir_motion_data (device_id, timestamp, motion_detected) VALUES (?, ?, ?)",
                   (device_id, timestamp, motion_detected))
    conn.commit()
    conn.close()

    # addLightIntensityData removed
def addHumidData(device_id, timestamp, humidity):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO humidity_data (device_id, timestamp, humidity) VALUES (?, ?, ?)", 
                   (device_id, timestamp, humidity))
    conn.commit()
    conn.close()
def addLightData(device_id, timestamp, light_level):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO light_sensor_data (device_id, timestamp, light_level) VALUES (?, ?, ?)", 
                   (device_id, timestamp, light_level))
    conn.commit()
    conn.close()

#get sensor data
#temperature
def getTemperatureData(device_id):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM temperature_data WHERE device_id=? ORDER BY timestamp DESC LIMIT 200", (device_id,))
    data = cursor.fetchall()
    conn.close()
    return data
def getHumidityData(device_id):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM humidity_data WHERE device_id=? ORDER BY timestamp DESC LIMIT 200", (device_id,))
    data = cursor.fetchall()
    conn.close()
    return data
def getLightData(device_id):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM light_sensor_data WHERE device_id=? ORDER BY timestamp DESC LIMIT 200", (device_id,))
    data = cursor.fetchall()
    conn.close()
    return data
# PIR motion data
def getPirMotionData(device_id):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM pir_motion_data WHERE device_id=? ORDER BY timestamp DESC LIMIT 200", (device_id,))
    data = cursor.fetchall()
    conn.close()
    return data
# Gesture sensor
def addGestureData(device_id, timestamp, gesture_type):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO gesture_sensor_data (device_id, timestamp, gesture_type) VALUES (?, ?, ?)",
        (device_id, timestamp, gesture_type)
    )
    conn.commit()
    conn.close()

def getGestureData(device_id):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM gesture_sensor_data WHERE device_id=? ORDER BY timestamp DESC LIMIT 200",
        (device_id,)
    )
    data = cursor.fetchall()
    conn.close()
    return data

# Sound sensor
def addSoundData(device_id, timestamp, sound_level):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO sound_sensor_data (device_id, timestamp, sound_level) VALUES (?, ?, ?)",
        (device_id, timestamp, sound_level)
    )
    conn.commit()
    conn.close()

def getSoundData(device_id):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM sound_sensor_data WHERE device_id=? ORDER BY timestamp DESC LIMIT 200",
        (device_id,)
    )
    data = cursor.fetchall()
    conn.close()
    return data

# Laser distance sensor
def addLaserDistanceData(device_id, timestamp, distance):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO laser_distance_data (device_id, timestamp, distance) VALUES (?, ?, ?)",
        (device_id, timestamp, distance)
    )
    conn.commit()
    conn.close()

def getLaserDistanceData(device_id):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM laser_distance_data WHERE device_id=? ORDER BY timestamp DESC LIMIT 200",
        (device_id,)
    )
    data = cursor.fetchall()
    conn.close()
    return data

# Heart rate sensor
def addHeartRateData(device_id, timestamp, heart_rate):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO heart_rate_data (device_id, timestamp, heart_rate) VALUES (?, ?, ?)",
        (device_id, timestamp, heart_rate)
    )
    conn.commit()
    conn.close()

def getHeartRateData(device_id):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM heart_rate_data WHERE device_id=? ORDER BY timestamp DESC LIMIT 200",
        (device_id,)
    )
    data = cursor.fetchall()
    conn.close()
    return data

# Pressure sensor
def addPressureData(device_id, timestamp, pressure):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO pressure_sensor_data (device_id, timestamp, pressure) VALUES (?, ?, ?)",
        (device_id, timestamp, pressure)
    )
    conn.commit()
    conn.close()

def getPressureData(device_id):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM pressure_sensor_data WHERE device_id=? ORDER BY timestamp DESC LIMIT 200",
        (device_id,)
    )
    data = cursor.fetchall()
    conn.close()
    return data

# Color sensor
def addColorData(device_id, timestamp, red, green, blue):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO color_sensor_data (device_id, timestamp, red, green, blue) VALUES (?, ?, ?, ?, ?)",
        (device_id, timestamp, red, green, blue)
    )
    conn.commit()
    conn.close()
def addGasSensorData(device_id, timestamp, gas_level):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO gas_sensor_data (device_id, timestamp, gas) VALUES (?, ?, ?)",
        (device_id, timestamp, gas_level)
    )
    conn.commit()
    conn.close()
def getGasSensorData(device_id):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM gas_sensor_data WHERE device_id=? ORDER BY timestamp DESC LIMIT 200",
        (device_id,)
    )
    data = cursor.fetchall()
    conn.close()
    return data
def getUltrasonicData(device_id):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM ultrasonic_sensor_data WHERE device_id=? ORDER BY timestamp DESC LIMIT 200",
        (device_id,)
    )
    data = cursor.fetchall()
    conn.close()
    return data
def addUltrasonicData(device_id, timestamp, distance):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO ultrasonic_sensor_data (device_id, timestamp, distance) VALUES (?, ?, ?)",
        (device_id, timestamp, distance)
    )
    conn.commit()
    conn.close()
def getColorData(device_id):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM color_sensor_data WHERE device_id=? ORDER BY timestamp DESC LIMIT 200",
        (device_id,)
    )
    data = cursor.fetchall()
    conn.close()
    return data

def getSensorData(device_id):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute(
        "SELECT current_value FROM devices WHERE id=?",
        (device_id,)
    )
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else None