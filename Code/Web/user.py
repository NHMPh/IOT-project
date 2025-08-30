import sqlite3
from flask import Flask, render_template, jsonify, request
import paho.mqtt.client as mqtt 
from datetime import datetime

def getUser(username, password):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    print(f"Attempting to get user: {username}")
    cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    print(f"Executed query for user: {username}")
    user = cursor.fetchone()    
    conn.close()
    return user
def getUserName(username):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    print(f"Attempting to get user: {username}")
    cursor.execute("SELECT * FROM users WHERE username=?", (username,))
    print(f"Executed query for user: {username}")
    user = cursor.fetchone()    
    conn.close()
    return user
def createUser(username, password,email):
    conn = sqlite3.connect('iot_data.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO users (username, password, email) VALUES (?, ?, ?)", (username, password, email))
    conn.commit()
    conn.close()
    #  self.mqtt_broker = "nhmph.cloud.shiftr.io"
    #     self.mqtt_user = "nhmph"
    #     self.mqtt_password = "FgZhWC7Dv0oLTp1A"
    
    