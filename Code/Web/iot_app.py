from concurrent.futures import thread
from time import time
from flask import Flask, render_template, jsonify, request
import paho.mqtt.client as mqtt
from flask import Flask, render_template,session
from user import *
from devices import *
from flask_socketio import SocketIO, emit
from datetime import datetime
from sensor import *
from automation import *
from flask import redirect, url_for
app = Flask(__name__)
app.secret_key = 'KHGUIYBGJBjhbdjhabdjabhb'
socketio = SocketIO(app)

mqttUser = "nhmph"  # Optional
mqttPassword = "FgZhWC7Dv0oLTp1A"  # Optional
hosturl = "nhmph.cloud.shiftr.io"  # Replace with your MQTT broker URL
def on_connect(client, userdata, flags, rc):
    socketio.emit('run_js_function', {'message': 'Hello from Python!'})
    print("Connected to MQTT Broker!")
   

# MQTT message handler
def on_message(client, userdata, msg):
    topic = msg.topic.replace(TOPIC_PREFIX, "")
    payload = msg.payload.decode()
    print(f"Received message on topic {topic}: {payload}")

    if topic.startswith("sensors/"):
        parts = topic.split('/')
        sensorofuser = parts[1]
        device_name = parts[2]
        sensor_type = parts[3]

        print(f"Sensor data for {sensorofuser} - {device_name} - {sensor_type}: {payload}")

        # Try to convert payload to appropriate type
        value = None
        if sensor_type in ['temperature', 'humidity', 'lightlevel', 'pir_motion', 'sound_sensor', 'heart_rate', 'pressure_sensor', 'laser_distance','gas_sensor','ultrasonic_sensor']:
            try:
                value = float(payload)
            except ValueError:
                print(f"Warning: Payload for {sensor_type} is not a float: {payload}")
                return
        elif sensor_type == 'gesture_sensor':
            value = payload  # Gesture likely a string
        elif sensor_type == 'color_sensor':
            # Expect payload like "r,g,b"
            try:
                rgb = tuple(map(int, payload.split(',')))
                if len(rgb) != 3:
                    raise ValueError("Invalid RGB color value")
                value = rgb
            except Exception as e:
                print(f"Warning: Payload for color_sensor invalid: {payload}, error: {e}")
                return
        else:
            print(f"Unknown sensor type: {sensor_type}")
            return

        socketio.emit('update_gauge', {
            'sensor': f"{sensorofuser}/{device_name}/{sensor_type}",
            'value': value if not isinstance(value, tuple) else payload  # Send string for RGB
        })
        print(f"Emitted update for sensor: {sensorofuser}/{device_name}/{sensor_type} with value: {payload}")
    
        store_sensor_data(
            device_id=getDeviceIdByName(device_name,sensorofuser, sensor_type),
            timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            sensor_type=sensor_type,
            value=value
        )
        if(sensor_type =='color_sensor'):
            value = f"{value[0]},{value[1]},{value[2]}"  # Convert RGB tuple to string
            
        updateDeviceNameValue(getDeviceIdByName(device_name,sensorofuser, sensor_type), value)  # Update device's current value in the database
        check_automation_conditions(sensorofuser)
        
       
    

mqttClient = mqtt.Client()
mqttClient.username_pw_set(mqttUser, mqttPassword)  # Optional
mqttClient.connect(hosturl, 1883)
mqttClient.loop_start()
mqttClient.on_message = on_message
mqttClient.on_connect = on_connect


TOPIC_PREFIX = "home/"


def initializeUserDevice(userid, username):
    # Initialize devices for the user
    devices = getAllDevices(userid)

    allowed_sensors = [
        'temp_sensor',
        'humidity_sensor',
        'light_sensor',
        'pir_motion',
        'gesture_sensor',
        'sound_sensor',
        'laser_distance',
        'heart_rate',
        'pressure_sensor',
        'gas_sensor',
        'color_sensor',
        'ultrasonic_sensor'
    ]
    
    allowed_controls = [
        'relay',
        'motor',
        'step',
        'servo',]
    for device in devices:
        # Replace spaces with underscores for MQTT topic compatibility in device names
        device_name = device[2].replace(" ", "_")
        device_type = device[3]

        # Subscribe to control topic
        if device_type in allowed_controls:
            control_topic = f"{TOPIC_PREFIX}control/{username}/{device_name}"
            mqttClient.subscribe(control_topic)
            print(f"Subscribed to control topic: {control_topic}")

        # Subscribe to sensor topics if device type is in allowed sensors
        if device_type in allowed_sensors:
            base_sensor_topic = f"{TOPIC_PREFIX}sensors/{username}/{device_name}/"
            topic_map = {
                'temp_sensor': [base_sensor_topic + 'temperature'],
                'humidity_sensor': [base_sensor_topic + 'humidity'],
                'light_sensor': [base_sensor_topic + 'lightlevel'],
                'pir_motion': [base_sensor_topic + 'pir_motion'],
                'gesture_sensor': [base_sensor_topic + 'gesture_sensor'],
                'sound_sensor': [base_sensor_topic + 'sound_sensor'],
                'laser_distance': [base_sensor_topic + 'laser_distance'],
                'heart_rate': [base_sensor_topic + 'heart_rate'],
                'pressure_sensor': [base_sensor_topic + 'pressure_sensor'],
                'color_sensor': [base_sensor_topic + 'color_sensor'],
                'gas_sensor': [base_sensor_topic + 'gas_sensor'],
                'ultrasonic_sensor': [base_sensor_topic + 'ultrasonic_sensor']
            }

            topics_to_subscribe = topic_map.get(device_type, [])
            for topic in topics_to_subscribe:
                mqttClient.subscribe(topic)

            print(f"Subscribed to sensor topics: {', '.join(topics_to_subscribe)}")
    

        

def format_devices(raw_devices):
    return [
        {"id": d[0], "user_id": d[1], "name": d[2], "type": d[3]}
        for d in raw_devices
    ]    

@app.route('/')
def index():
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    
    socketio.emit('run_js_function', {'message': 'Hello from Python!'})
    userdevices = getAllDevices(session.get('userid'))
    userdevices = format_devices(userdevices)
    automations = getAllAutomations(session.get('userid'))
    print(f"User automations: {automations}")
    print(f"User  devices: {userdevices}")
    initializeUserDevice(session['userid'], session['username'])
    return render_template('index.html',username = session.get('username'), userdevices=userdevices, automations=automations)
@app.route('/add_automation')
def add_automation():
    socketio.emit('run_js_function', {'message': 'Hello from Python!'})
    automation_id = addAutomation(session.get('userid'))
    return redirect(url_for('automation_page', automation_id=automation_id))

@app.route('/automation/<int:automation_id>')
def automation_page(automation_id):
    userdevices = getAllDevices(session.get('userid'))
    userdevices = format_devices(userdevices)
    condition_devices = getConditions(automation_id)
    activation_devices = getActions(automation_id)
    
    
        
    return render_template(
        'automation.html',
        userid=session.get('userid'),
        userdevices=userdevices,
        automation_id=automation_id,
        condition_devices=condition_devices
        , activation_devices=activation_devices
    )
@app.route('/delete_automation/<int:automation_id>', methods=['POST'])
def delete_automation(automation_id):
    print(f"Deleting automation with ID: {automation_id}")
    deleteAutomation(automation_id)
    return jsonify({"status": "success", "message": "Automation deleted successfully."})

@app.route('/delete_condition/<int:condition_id>', methods=['DELETE'])
def delete_condition(condition_id):
    print(f"Deleting condition with ID: {condition_id}")
    deleteCondition(condition_id)
    return jsonify({"status": "success", "message": "Condition deleted successfully."})
#  function deleteAction(actionId) {
#         if (confirm('Are you sure you want to delete this action?')) {
#             fetch('/delete_action/' + actionId, {
#                 method: 'DELETE'
#             })
#                 .then(response => response.json())
#                 .then(data => {
#                     if (data.status === 'success') {
#                         alert('Action deleted successfully!');
#                         window.location.reload();
#                     } else {
#                         alert('Error: ' + data.message);
#                     }
#                 });
#         }
#     }
@app.route('/delete_action/<int:action_id>', methods=['DELETE'])
def delete_action(action_id):
    print(f"Deleting action with ID: {action_id}")
    deleteAction(action_id)
    return jsonify({"status": "success", "message": "Action deleted successfully."})



# function saveAutomation(automationId) {
#     const automationName = document.querySelector('input[name="automationName"]').value;
#     if (!automationName) {
#         alert('Please enter an automation name.');
#         return;
#     }
#     fetch('/save_automation/' + automationId, {
#         method: 'POST',
#         headers: {
#             'Content-Type': 'application/json'
#         },
#         body: JSON.stringify({ automationName: automationName })
#     })
#         .then(response => response.json())
#         .then(data => {
#             if (data.status === 'success') {
#                 alert('Automation saved successfully!');
#                 window.location.reload();
#             } else {
#                 alert('Error: ' + data.message);
#             }
#         });
#    }
@app.route('/save_automation/<int:automation_id>', methods=['POST'])
def save_automation(automation_id):
    data = request.get_json()
    automation_name = data.get('automationName')
    print(f"Saving automation: {automation_id}, name: {automation_name}")
    updateAutomation(automation_id, automation_name)
    return jsonify({"status": "success", "message": "Automation saved successfully!"})












@app.route('/control', methods=['POST'])
def control_device():
    action = request.json.get('action')
    print(f"Action received: {action}")

    action = action.replace(" ", "_").lower()
    topic = action.rsplit('/', 1)[0]
    print(action)
    payload = None

    if "light" in action in action:
        payload = "ON" if "_on" in action else "OFF"
    elif "motor" in action  and "step" not in action:  # DC motor
        payload = "FORWARD" if "forward" in action else "BACKWARD"
    elif "step_motor" in action:
        payload = "STEP_FORWARD" if "forward" in action else "STEP_BACKWARD"
    elif "servo" in action:
        angle = action.split('/')[-1]
        payload = f"{angle}"

    if payload:
    #     print(f"Publishing to control topic2222222: {TOPIC_PREFIX}control/{topic}")
         mqttClient.publish(f"{TOPIC_PREFIX}control{topic}", payload)

    return jsonify({"status": "success", "action": action})

# Backend for the device management
#route for deleting a device with id
@app.route('/delete_device/<int:device_id>', methods=['POST'])
def delete_device(device_id):
    print(f"Deleting device with ID: {device_id}")
    deleteDevice(device_id)
    return jsonify({"status": "success", "message": "Device deleted successfully."})

@app.route('/add_device', methods=['POST'])
def add_device():
    data = request.get_json()
    device_name = data.get('deviceName')
    user_id = session.get('userid')
    device_type = data.get('deviceType')
    addDevice(device_name, user_id,device_type)
    initializeUserDevice(session['userid'], session['username'])
    if not device_name or not user_id or not device_type:
        return jsonify({"status": "error", "message": "Invalid input."}), 400
    
    return jsonify({"status": "success", "message": f"Device {device_name} added successfully!"})


#Backend for the login page
@app.route('/login', methods=['POST'])
def login():
    
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    print(f"Login attempt for user: {username}")
    user = getUser(username, password)
    
    if user:
        session['userid'] = user[0]  
        session['username'] = user[1]
        initializeUserDevice(session['userid'], session['username'])
        return jsonify({"status": "success", "redirect": "/dashboard"})
    else:
        return jsonify({"status": "error", "message": "Invalid username or password."})


@app.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    email = data.get('email')
    
    if getUserName(username):
        return jsonify({"status": "error", "message": "Username already exists."})
    
    createUser(username, password, email)
    return jsonify({"status": "success", "message": "User created successfully!"})

def store_sensor_data(device_id, timestamp, sensor_type, value):
    if sensor_type == 'temperature':
        addTempertureData(device_id, timestamp, value)
    elif sensor_type == 'humidity':
        addHumidData(device_id, timestamp, value)
    elif sensor_type == 'lightlevel':
        addLightData(device_id, timestamp, value)
    elif sensor_type == 'pir_motion':
        addPirMotionData(device_id, timestamp, int(value))  # motion_detected is int (0 or 1)
    elif sensor_type == 'gesture_sensor':
        addGestureData(device_id, timestamp, value)
    elif sensor_type == 'sound_sensor':
        addSoundData(device_id, timestamp, value)
    elif sensor_type == 'laser_distance':
        addLaserDistanceData(device_id, timestamp, value)
    elif sensor_type == 'heart_rate':
        addHeartRateData(device_id, timestamp, int(value))
    elif sensor_type == 'pressure_sensor':
        addPressureData(device_id, timestamp, value)
    elif sensor_type == 'color_sensor':
        r, g, b = value
        addColorData(device_id, timestamp, r, g, b)
    elif sensor_type == 'gas_sensor':
        addGasSensorData(device_id, timestamp, int(value))    
    elif sensor_type == 'ultrasonic_sensor':
        addUltrasonicData(device_id, timestamp, value)
    else:
        print(f"store_sensor_data: Unsupported sensor_type {sensor_type}")
    # light_intensity removed
   

@app.route('/sensor_data', methods=['GET'])
def get_sensor_data():
    print("Fetching sensor data")
    device_id = request.args.get('device_id')
    sensor_type = request.args.get('sensor_type')

    if not device_id or not sensor_type:
        return jsonify({'error': 'Missing parameters'}), 400

    # Map sensor_type to the appropriate function and value key(s)
    sensor_map = {
        'temp_sensor': (getTemperatureData, 'temperature'),
        'humidity_sensor': (getHumidityData, 'humidity'),
        'light_sensor': (getLightData, 'light_level'),
        'pir_motion': (getPirMotionData, 'motion_detected'),
        'gesture_sensor': (getGestureData, 'gesture_type'),
        'sound_sensor': (getSoundData, 'sound_level'),
        'laser_distance': (getLaserDistanceData, 'distance'),
        'heart_rate': (getHeartRateData, 'heart_rate'),
        'pressure_sensor': (getPressureData, 'pressure'),
        'gas_sensor': (getGasSensorData, 'gas'),
        'ultrasonic_sensor': (getUltrasonicData, 'distance'),
        'color_sensor': (getColorData, ('red', 'green', 'blue')),
    }

    if sensor_type not in sensor_map:
        print(f"get_sensor_data: Unsupported sensor_type {sensor_type}")
        return jsonify({'error': 'Unknown sensor type'}), 400

    get_data_func, value_key = sensor_map[sensor_type]
    data = get_data_func(device_id)

    # Format the data for return
    if sensor_type == 'color_sensor':
        formatted = [
            {
                "x": item[2],  # timestamp
                "r": item[3],  # red
                "g": item[4],  # green
                "b": item[5],  # blue
            }
            for item in data
        ]
    else:
        formatted = [
            {
                "x": item[2],  # timestamp
                "y": item[3],  # value
            }
            for item in data
        ]

    return jsonify(formatted)


@app.route('/add_condition', methods=['POST'])
def add_condition():
    data = request.get_json()
    automation_id = data.get('automation_id')
    device_id = data.get('device_id')
    operation = data.get('operation')
    threshold = data.get('threshold')
    userid = data.get('userid')
    deviceType = data.get('deviceType')
    automationName = data.get('automationName')
    print(f"Adding condition: automation_id={automation_id}, device_id={device_id}, operation={operation}, threshold={threshold}, userid={userid}, deviceType={deviceType}, automationName={automationName}")
    addCondition(automation_id, device_id, operation, threshold)
    return jsonify({"status": "success", "message": "Condition added successfully!"})
# function addActivationDevice(event) {
#         event.preventDefault();

#         const form = event.target;
#         const formData = new FormData(form);
#         const automation_id = formData.get('automation_id');
#         const device_id = formData.get('device_idA');
#         const action = formData.get('Action');
#         const userid = formData.get('userid');
#         const deviceType = formData.get('deviceTypeC');
#         const automationName = document.querySelector('input[name="automationName"]').value;
#         const data = {
#             automation_id: automation_id,
#             device_id: device_id,
#             action: action,
#             userid: userid,
#             deviceType: deviceType,
#             automationName: automationName
#         };
#         fetch('/add_activation', {
#             method: 'POST',
#             headers: {
#                 'Content-Type': 'application/json'
#             },
#             body: JSON.stringify(data)
#         })
#             .then(response => response.json())
#             .then(data => {
#                 if (data.status === 'success') {
#                     alert('Activation added successfully!');
#                     form.reset();
#                     //reload the page to show the new activation
#                     window.location.reload();
#                 } else {
#                     alert('Error: ' + data.message);
#                 }
#             });
#     }
@app.route('/add_activation', methods=['POST'])
def add_activation():
    data = request.get_json()
    automation_id = data.get('automation_id')
    device_id = data.get('device_id')
    action = data.get('action')
    userid = data.get('userid')
    deviceType = data.get('deviceType')
    automationName = data.get('automationName')
    print(f"Adding activation: automation_id={automation_id}, device_id={device_id}, action={action}, userid={userid}, deviceType={deviceType}, automationName={automationName}")
    addAction(automation_id, device_id, action)
    return jsonify({"status": "success", "message": "Activation added successfully!"})

def is_float(val):
    try:
        float(val)
        return True
    except (ValueError, TypeError):
        return False

def check_automation_conditions(sensorofuser):
    userid = getUserIdByName(sensorofuser)
    print("Checking automation conditions...")
    automations = getAllAutomations(userid)
    
    for automation in automations:
        automation_id = automation['id']
        condition_met = True  # Reset for each automation

        conditions = getConditions(automation_id)
        actions = getActions(automation_id)

        if not conditions or not actions:
            print(f"No conditions or actions for automation ID {automation_id}, skipping.")
            continue

        print(f"Checking conditions for automation ID {automation_id}...")

        for condition in conditions:
            device_id = condition['device_id']
            operation = condition['operation']
            threshold = condition['threshold']

            sensor_data = getSensorData(device_id)
            if sensor_data is None:
                print(f"No sensor data for device ID {device_id}, condition failed.")
                condition_met = False
                break

            # Decide if both values are numeric
            if is_float(sensor_data) and is_float(threshold):
                value = float(sensor_data)
                threshold_val = float(threshold)

                if operation == 'greater_than' and value <= threshold_val:
                    condition_met = False
                    break
                elif operation == 'less_than' and value >= threshold_val:
                    condition_met = False
                    break
                elif operation == 'equal_to' and value != threshold_val:
                    condition_met = False
                    break
            else:
                # Compare as strings (mainly for equal_to)
                val_str = str(sensor_data).strip()
                threshold_str = str(threshold).strip()

                if operation == 'equal_to' and val_str != threshold_str:
                    condition_met = False
                    break
                elif operation == 'greater_than' or operation == 'less_than':
                    # Can't do numeric comparison with strings for these ops
                    print(f"Cannot perform '{operation}' on non-numeric data for device ID {device_id}")
                    condition_met = False
                    break

        if not condition_met:
            print(f"Conditions NOT met for automation ID {automation_id}, skipping actions.")
            continue  # Go to next automation

        # ✅ Only runs if all conditions passed
        print(f"Conditions met for automation ID {automation_id}, executing actions...")
        print(f"Actions for automation ID {automation_id}: {actions}")
        for action in actions:
            device_id = action['device_id']
            action_text = action['action_text']
            device_name = getDeviceNameById(device_id).lower()
            device_type = getDeviceTypeById(device_id)

            print(f"Executing action for device ID {device_id}: {action_text}")

            if device_type == 'relay':
                payload = "ON" if "on" in action_text.lower() else "OFF"
                mqttClient.publish(f"{TOPIC_PREFIX}control/{sensorofuser}/{device_name}", payload)

            if device_type == 'motor':
                if "forward" in action_text.lower() or 'start' in action_text.lower():
                    mqttClient.publish(f"{TOPIC_PREFIX}control/{sensorofuser}/{device_name}", "FORWARD")
                elif "backward" in action_text.lower():
                    mqttClient.publish(f"{TOPIC_PREFIX}control/{sensorofuser}/{device_name}", "BACKWARD")

            if device_type == 'step':
                if "step_forward" in action_text.lower():
                    mqttClient.publish(f"{TOPIC_PREFIX}control/{sensorofuser}/{device_name}", "STEP_FORWARD")
                elif "step_backward" in action_text.lower():
                    mqttClient.publish(f"{TOPIC_PREFIX}control/{sensorofuser}/{device_name}", "STEP_BACKWARD")

            if device_type == 'servo':
               angle = action_text.lower().replace("set_angle_", "").strip()
               if angle == "0":
                    mqttClient.publish(f"{TOPIC_PREFIX}control/{sensorofuser}/{device_name}/move_servo_to_angle", "0")
               elif angle == "90":
                    mqttClient.publish(f"{TOPIC_PREFIX}control/{sensorofuser}/{device_name}/move_servo_to_angle", "90")
               elif angle == "180":
                    mqttClient.publish(f"{TOPIC_PREFIX}control/{sensorofuser}/{device_name}/move_servo_to_angle", "180")     
                            










if __name__ == '__main__':
    mqttClient.connect(hosturl, 1883)
    mqttClient.loop_start()
    app.run(debug=True)
