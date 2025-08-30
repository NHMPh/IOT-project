import tkinter as tk
from tkinter import ttk
import paho.mqtt.client as mqtt
import random

# === GUI Setup ===
root = tk.Tk()
root.title("IoT Device Controller")
root.geometry("800x600") 
# === Global Variables ===
client = None
connected = False

# === Log Console Function ===
def log(message):
    log_console.config(state='normal')
    log_console.insert(tk.END, message + "\n")
    log_console.see(tk.END)
    log_console.config(state='disabled')

# === Connect to MQTT Broker ===
def connect_broker():
    global client, connected

    broker_url = broker_entry.get()
    broker_user = broker_user_entry.get()
    broker_pass = broker_pass_entry.get()

    if not broker_url:
        log("⚠️ Broker URL is required!")
        return

    client = mqtt.Client()
    if broker_user and broker_pass:
        client.username_pw_set(broker_user, broker_pass)

    try:
        client.connect(broker_url, 1883, 60)
        connected = True
        log(f"✅ Connected to {broker_url}")
    except Exception as e:
        log(f"❌ Failed to connect: {e}")
        connected = False

# === Publish function ===
def publish_message(topic, payload):
    if not connected:
        log("❌ Not connected to broker. Please connect first.")
        return
    log(f"📤 Publishing to {topic}: {payload}")
    client.publish(topic, payload)

# === Component Toggle Functions ===
def toggle_device(component, state):
    username = username_entry.get()
    device = device_entry.get()
    if not username or not device:
        log("⚠️ Username and device name are required!")
        return
    topic = f"home/control/{username}/{device}/{component}/"
    publish_message(topic, state)

# === Random Sensor Value Submit ===
def send_random_data():
    username = username_entry.get()
    device = device_entry.get()
    if not username or not device:
        log("⚠️ Username and device name are required!")
        return

    temp = round(random.uniform(20, 35), 1)
    hum = random.randint(30, 80)
    light = random.randint(10, 30)
    pir = random.randint(0, 1)

    publish_message(f"home/sensors/{username}/{device}/pir_motion", pir)
    publish_message(f"home/sensors/{username}/{device}/temperature", temp)
    publish_message(f"home/sensors/{username}/{device}/humidity", hum)
    publish_message(f"home/sensors/{username}/{device}/lightlevel", light)

# === MQTT Broker Config ===
tk.Label(root, text="Broker URL").grid(row=0, column=0, padx=5, pady=5)
broker_entry = tk.Entry(root)
broker_entry.insert(0, "localhost")
broker_entry.grid(row=0, column=1, columnspan=2)

tk.Label(root, text="Broker Username").grid(row=1, column=0, padx=5, pady=5)
broker_user_entry = tk.Entry(root)
broker_user_entry.insert(0, "nhmph")  # Optional
broker_user_entry.grid(row=1, column=1, columnspan=2)

tk.Label(root, text="Broker Password").grid(row=2, column=0, padx=5, pady=5)
broker_pass_entry = tk.Entry(root, show="*")
broker_pass_entry.insert(0, "49483")  # Optional
broker_pass_entry.grid(row=2, column=1, columnspan=2)

ttk.Button(root, text="Connect to Broker", command=connect_broker)\
    .grid(row=3, column=0, columnspan=3, pady=5)

# === Username and DeviceName ===
tk.Label(root, text="Username").grid(row=4, column=0, padx=5, pady=5)
username_entry = tk.Entry(root)
username_entry.insert(0, "nhmph")  # Default username
username_entry.grid(row=4, column=1, columnspan=2)

tk.Label(root, text="Device Name").grid(row=5, column=0, padx=5, pady=5)
device_entry = tk.Entry(root)
device_entry.insert(0, "Living_room")  # Default device name
device_entry.grid(row=5, column=1, columnspan=2)

# === Fan Buttons ===
tk.Label(root, text="Fan").grid(row=6, column=0, padx=5, pady=5)
ttk.Button(root, text="ON",  command=lambda: toggle_device("fan", "turn_fan_on")).grid(row=6, column=1)
ttk.Button(root, text="OFF", command=lambda: toggle_device("fan", "turn_fan_off")).grid(row=6, column=2)

# === Light Buttons ===
tk.Label(root, text="Light").grid(row=7, column=0, padx=5, pady=5)
ttk.Button(root, text="ON",  command=lambda: toggle_device("light", "turn_light_on")).grid(row=7, column=1)
ttk.Button(root, text="OFF", command=lambda: toggle_device("light", "turn_light_off")).grid(row=7, column=2)

# === Motor Buttons ===
tk.Label(root, text="Motor").grid(row=8, column=0, padx=5, pady=5)
ttk.Button(root, text="ON",  command=lambda: toggle_device("motor", "turn_motor_forward")).grid(row=8, column=1)
ttk.Button(root, text="OFF", command=lambda: toggle_device("motor", "turn_motor_backward")).grid(row=8, column=2)

# === Random Sensor Submit Button ===
import threading

# === Auto Send Checkbox State ===
auto_send = tk.BooleanVar(value=False)
auto_send_thread = None

def auto_send_loop():
    while auto_send.get():
        send_random_data()
        for _ in range(50):  # Wait 5 seconds, but check every 100ms to allow checkbox to stop fast
            if not auto_send.get():
                break
            root.after(100)

def toggle_auto_send():
    global auto_send_thread
    if auto_send.get():
        auto_send_thread = threading.Thread(target=auto_send_loop, daemon=True)
        auto_send_thread.start()
        log("🔁 Auto-sending every 5 seconds enabled.")
    else:
        log("⏹️ Auto-sending stopped.")
def send_random_all_sensors():
    username = username_entry.get()
    device = device_entry.get()
    if not username or not device:
        log("⚠️ Username and device name are required!")
        return

    # Generate random data for each sensor type
    temp = round(random.uniform(20, 35), 1)
    hum = random.randint(30, 80)
    light = random.randint(0, 1000)  # Lux
    pir = random.randint(0, 1)
    gesture = random.choice(["Swipe Left", "Swipe Right", "Wave", "Push", "None"])
    sound = random.randint(30, 100)  # dB
    distance = round(random.uniform(0.5, 5.0), 2)  # meters
    heart_rate = random.randint(60, 120)  # bpm
    pressure = round(random.uniform(950, 1050), 1)  # hPa
    r, g, b = random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)

    # Publish to MQTT
    publish_message(f"home/sensors/{username}/{device}/temperature", temp)
    publish_message(f"home/sensors/{username}/{device}/humidity", hum)
    publish_message(f"home/sensors/{username}/{device}/lightlevel", light)
    publish_message(f"home/sensors/{username}/{device}/pir_motion", pir)
    publish_message(f"home/sensors/{username}/{device}/gesture_sensor", gesture)
    publish_message(f"home/sensors/{username}/{device}/sound_sensor", sound)
    publish_message(f"home/sensors/{username}/{device}/laser_distance", distance)
    publish_message(f"home/sensors/{username}/{device}/heart_rate", heart_rate)
    publish_message(f"home/sensors/{username}/{device}/pressure_sensor", pressure)
    publish_message(f"home/sensors/{username}/{device}/color_sensor", f"{r},{g},{b}")

    log("📊 Random values sent to ALL sensor types.")
# === Random Sensor Submit Button ===
ttk.Button(root, text="Send Random Temp/Humidity/Light", command=send_random_data)\
    .grid(row=9, column=0, columnspan=2, pady=10)

# === Auto-Send Checkbox ===
auto_send_checkbox = ttk.Checkbutton(root, text="Auto-send every 5s", variable=auto_send, command=toggle_auto_send)
auto_send_checkbox.grid(row=9, column=2, sticky='w')

# === Log Console ===
tk.Label(root, text="Console Log").grid(row=10, column=0, columnspan=3)
log_console = tk.Text(root, height=10, width=80, state='disabled', bg="#111", fg="#0f0")
log_console.grid(row=11, column=0, columnspan=3, padx=5, pady=5)
# === Button for sending all sensor data ===
ttk.Button(root, text="Send Random Data (All Sensors)", command=send_random_all_sensors)\
    .grid(row=12, column=0, columnspan=3, pady=10)
root.mainloop()



