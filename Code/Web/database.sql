CREATE TABLE "devices" (
	"id"	INTEGER,
	"user_id"	INTEGER,
	"name"	TEXT,
	"type"	TEXT,
    "current_value" TEXT, -- to store the latest value of the device
	PRIMARY KEY("id" AUTOINCREMENT),
	FOREIGN KEY("user_id") REFERENCES "users"("id")
),
CREATE TABLE "humidity_data" (
	"id"	INTEGER,
	"device_id"	INTEGER,
	"timestamp"	TEXT,
	"humidity"	REAL,
	PRIMARY KEY("id" AUTOINCREMENT),
	FOREIGN KEY("device_id") REFERENCES "devices"("id")
),
CREATE TABLE light_sensor_data (
	id INTEGER PRIMARY KEY AUTOINCREMENT,
	device_id INTEGER,
	timestamp TEXT,
	light_level REAL,
	FOREIGN KEY(device_id) REFERENCES devices(id)
)
,
CREATE TABLE pir_motion_data (
	id INTEGER PRIMARY KEY AUTOINCREMENT,
	device_id INTEGER,
	timestamp TEXT,
	motion_detected INTEGER, -- 0 for no motion, 1 for motion
	FOREIGN KEY(device_id) REFERENCES devices(id)
-- light_intensity_data table removed
CREATE TABLE "temperature_data" (
	"id"	INTEGER,
	"device_id"	INTEGER,
	"timestamp"	TEXT,
	"temperature"	REAL,
	PRIMARY KEY("id" AUTOINCREMENT),
	FOREIGN KEY("device_id") REFERENCES "devices"("id")
),
CREATE TABLE users (
	id INTEGER PRIMARY KEY AUTOINCREMENT,
	username TEXT UNIQUE,
	password TEXT,
	email TEXT
),
-- Gesture sensor data
CREATE TABLE gesture_sensor_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER,
    timestamp TEXT,
    gesture_type TEXT, -- e.g., "swipe_left", "swipe_right", "wave", etc.
    FOREIGN KEY(device_id) REFERENCES devices(id)
);

-- Sound sensor data
CREATE TABLE sound_sensor_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER,
    timestamp TEXT,
    sound_level REAL, -- in decibels
    FOREIGN KEY(device_id) REFERENCES devices(id)
);

-- Laser distance sensor data
CREATE TABLE laser_distance_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER,
    timestamp TEXT,
    distance REAL, -- in centimeters or meters
    FOREIGN KEY(device_id) REFERENCES devices(id)
);

-- Heart rate sensor data
CREATE TABLE heart_rate_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER,
    timestamp TEXT,
    heart_rate INTEGER, -- in beats per minute (BPM)
    FOREIGN KEY(device_id) REFERENCES devices(id)
);

-- Pressure sensor data
CREATE TABLE pressure_sensor_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER,
    timestamp TEXT,
    pressure REAL, -- in Pascals or kPa
    FOREIGN KEY(device_id) REFERENCES devices(id)
);CREATE TABLE color_sensor_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER,
    timestamp TEXT,
    red INTEGER,   -- 0-255
    green INTEGER, -- 0-255
    blue INTEGER,  -- 0-255
    FOREIGN KEY(device_id) REFERENCES devices(id)
);
CREATE TABLE gas_sensor_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER,
    timestamp TEXT,
    gas INTEGER, 
    FOREIGN KEY(device_id) REFERENCES devices(id)
);
CREATE TABLE ultrasonic_sensor_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER,
    timestamp TEXT,
    distance REAL, -- in centimeters or meters
    FOREIGN KEY(device_id) REFERENCES devices(id)
);
-- Table for storing activation conditions
-- Table for storing activation conditions
CREATE TABLE activation_conditions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER NOT NULL,
    operation TEXT NOT NULL,       -- e.g., '>', '<', '=', '>=', '<='
    threshold TEXT NOT NULL,       -- numeric threshold for condition
    automation_id INTEGER NOT NULL,
    FOREIGN KEY(device_id) REFERENCES devices(id),
    FOREIGN KEY(automation_id) REFERENCES automation(id)
);

-- Table for storing activation actions
CREATE TABLE activation_actions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id INTEGER,
    automation_id INTEGER,
    action_text TEXT,              -- description of what to do
    FOREIGN KEY(device_id) REFERENCES devices(id),
    FOREIGN KEY(automation_id) REFERENCES automation(id)
);

-- Main automation table linking condition to action
CREATE TABLE automation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,            -- descriptive name for the automation
    user_id INTEGER NOT NULL,
    FOREIGN KEY(user_id) REFERENCES users(id)
);