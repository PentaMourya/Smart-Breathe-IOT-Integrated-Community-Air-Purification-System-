#!/usr/bin/env python3
"""
SMART BREATHE - UNIFIED SYSTEM
SIMULATION MODE (ACTIVE) + PRODUCTION MODE (COMMENTED OUT)

To switch to PRODUCTION:
1. Uncomment the entire "===== PRODUCTION CODE (COMMENTED OUT) =====" block below.
2. Comment out the SIMULATION parts (SensorSimulator, the main loop that calls it).
3. Or simply copy the production_main() logic into the main execution area.
"""

import random
import time
import math
from datetime import datetime
from dataclasses import dataclass
from typing import Dict, List, Tuple
from collections import defaultdict

# ======================================================================
# CONFIGURATION - TOGGLE BETWEEN SIMULATION & REAL HARDWARE (GPIO)
# ======================================================================
SIMULATION_MODE = True  # Set to False to enable physical GPIO controls (Raspberry Pi)

# If using hardware, uncomment the following imports:
# import RPi.GPIO as GPIO
# from gpiozero import PWMLED, Servo

# ----------------------------------------------------------------------
# PIN DEFINITIONS (dummy values for simulation, real ones for hardware)
# ----------------------------------------------------------------------
# Assign dummy pin numbers – they will be used only if SIMULATION_MODE is False.
# When switching to hardware, uncomment the real GPIO pin numbers below.
FAN_PIN = 18        # PWM pin for fan speed control (dummy for sim)
ALARM_PIN = 23      # Digital output for buzzer/alarm
LED_RED_PIN = 24    # RGB LED Red
LED_GREEN_PIN = 25  # RGB LED Green
LED_BLUE_PIN = 26   # RGB LED Blue
FILTER_BOOST_PIN = 27  # Relay to engage secondary filter

# ----------------------------------------------------------------------
# (These can be overridden when hardware is enabled)
# ----------------------------------------------------------------------

# ======================================================================
# PART 1: DATA MODELS & THRESHOLDS (Common to both codes)
# ======================================================================

@dataclass
class SensorReading:
    """Raw sensor data structure."""
    timestamp: datetime
    pm25: float      # µg/m³
    pm10: float      # µg/m³
    co2: float       # ppm
    vocs: float      # ppm
    temperature: float  # °C
    humidity: float  # %

@dataclass
class MetricAnalysis:
    """Individual metric risk analysis."""
    name: str
    value: float
    unit: str
    status: str  # Good, Moderate, Unhealthy, Hazardous
    score: int   # 0 to 100 (100 is best)

class Condition:
    """Overall air quality condition labels."""
    PREFERRED = "✅ Preferred (Clean Air)"
    ACCEPTABLE = "🟡 Acceptable (Mild Risk)"
    CAUTION = "🟠 Caution (Unhealthy for Sensitive Groups)"
    WORST = "🔴 WORST (Hazardous)"

# Thresholds
PM25_THRESHOLDS = [(30, "Good", 100), (60, "Moderate", 70), (150, "Unhealthy", 40), (float('inf'), "Hazardous", 10)]
PM10_THRESHOLDS = [(50, "Good", 100), (100, "Moderate", 70), (250, "Unhealthy", 40), (float('inf'), "Hazardous", 10)]
CO2_THRESHOLDS = [(600, "Good", 100), (1000, "Moderate", 70), (1500, "Unhealthy", 40), (float('inf'), "Hazardous", 10)]
VOC_THRESHOLDS = [(0.5, "Good", 100), (1.0, "Moderate", 70), (2.0, "Unhealthy", 40), (float('inf'), "Hazardous", 10)]

def classify_metric(value: float, thresholds: List[Tuple[float, str, int]]) -> Tuple[str, int]:
    """Classify a metric based on thresholds. Returns (status, score)."""
    for threshold, status, score in thresholds:
        if value <= threshold:
            return status, score
    return "Unknown", 0

# ======================================================================
# PART 2: ACTION ENGINE (Translates analysis to actions)
# ======================================================================

class ActionEngine:
    """Translates air quality conditions into physical actions (or simulated prints)."""
    
    def __init__(self, simulation: bool = True):
        self.simulation = simulation
        self.current_state = None
        
        if not self.simulation:
            self._init_hardware()
    
    def _init_hardware(self):
        """Initialize GPIO pins (hardware mode). Uncomment to enable."""
        # GPIO.setmode(GPIO.BCM)
        # GPIO.setup(FAN_PIN, GPIO.OUT)
        # GPIO.setup(ALARM_PIN, GPIO.OUT)
        # GPIO.setup(LED_RED_PIN, GPIO.OUT)
        # GPIO.setup(LED_GREEN_PIN, GPIO.OUT)
        # GPIO.setup(LED_BLUE_PIN, GPIO.OUT)
        # GPIO.setup(FILTER_BOOST_PIN, GPIO.OUT)
        # self.fan_pwm = GPIO.PWM(FAN_PIN, 1000)
        # self.fan_pwm.start(0)
        print("[Hardware] GPIO initialized. (Uncomment real imports/pins to activate)")
    
    def _set_pin(self, pin, state):
        if not self.simulation:
            # GPIO.output(pin, state)
            pass

    def _set_pwm(self, duty_cycle):
        if not self.simulation:
            # self.fan_pwm.ChangeDutyCycle(duty_cycle)
            pass

    def execute(self, condition: str, metrics: Dict[str, MetricAnalysis]):
        """Execute the appropriate response based on condition."""
        if condition == Condition.WORST:
            fan_speed = 100
            alarm = True
            rgb_color = "RED (Flashing)"
            filter_boost = True
            message = "🚨 EMERGENCY: Full Purification + Alarm!"
        elif condition == Condition.CAUTION:
            fan_speed = 70
            alarm = False
            rgb_color = "ORANGE"
            filter_boost = True
            message = "⚠️ High pollution detected. Boosting filtration."
        elif condition == Condition.ACCEPTABLE:
            fan_speed = 40
            alarm = False
            rgb_color = "YELLOW"
            filter_boost = False
            message = "🟡 Moderate conditions. Maintaining standard flow."
        else:  # PREFERRED
            fan_speed = 10
            alarm = False
            rgb_color = "GREEN"
            filter_boost = False
            message = "✅ Air quality is clean. System idle."

        self._set_pwm(fan_speed)
        # ALARM_PIN and FILTER_BOOST_PIN are now defined globally
        self._set_pin(ALARM_PIN, True if alarm else False)
        self._set_pin(FILTER_BOOST_PIN, True if filter_boost else False)
        
        print("\n" + "▬" * 80)
        print(f"📢 ACTION EXECUTION SUMMARY: {message}")
        print(f"   🌀 Fan Speed set to {fan_speed}%")
        print(f"   🔊 Alarm: {'ON' if alarm else 'OFF'}")
        print(f"   💨 Secondary Filter Boost: {'ENABLED' if filter_boost else 'DISABLED'}")
        print(f"   💡 LED Status: {rgb_color}")
        
        if condition == Condition.WORST:
            print("   " + "🔥" * 20)
            print("   🚨🚨 CRITICAL: HAZARDOUS AIR QUALITY DETECTED! 🚨🚨")
            print("   " + "🔥" * 20)
        print("▬" * 80)
        
        self.current_state = {
            "condition": condition,
            "fan_speed": fan_speed,
            "alarm": alarm,
            "filter_boost": filter_boost,
            "rgb": rgb_color
        }

# ======================================================================
# PART 3: ANALYSIS ENGINE (Rich analysis with accumulators)
# ======================================================================

class AirQualityAnalyzer:
    """Analyzes sensor data and determines overall condition."""

    def __init__(self):
        self.history: List[SensorReading] = []
        self.condition_counts = defaultdict(int)
        self.total_runs = 0
        self.metric_accumulators = defaultdict(list)

    def analyze_reading(self, reading: SensorReading) -> Dict:
        pm25_status, pm25_score = classify_metric(reading.pm25, PM25_THRESHOLDS)
        pm10_status, pm10_score = classify_metric(reading.pm10, PM10_THRESHOLDS)
        co2_status, co2_score = classify_metric(reading.co2, CO2_THRESHOLDS)
        voc_status, voc_score = classify_metric(reading.vocs, VOC_THRESHOLDS)

        temp_penalty = -10 if (reading.temperature < 0 or reading.temperature > 40) else 0
        humid_penalty = -5 if (reading.humidity < 20 or reading.humidity > 80) else 0

        composite_score = (
            (pm25_score * 0.40) + (pm10_score * 0.20) + 
            (co2_score * 0.20) + (voc_score * 0.20)
        ) + temp_penalty + humid_penalty
        composite_score = max(0, min(100, composite_score))

        if composite_score >= 85:
            overall_status = Condition.PREFERRED
        elif composite_score >= 65:
            overall_status = Condition.ACCEPTABLE
        elif composite_score >= 40:
            overall_status = Condition.CAUTION
        else:
            overall_status = Condition.WORST

        self.history.append(reading)
        self.total_runs += 1
        self.condition_counts[overall_status] += 1
        self.metric_accumulators['pm25'].append(reading.pm25)
        self.metric_accumulators['pm10'].append(reading.pm10)
        self.metric_accumulators['co2'].append(reading.co2)
        self.metric_accumulators['vocs'].append(reading.vocs)
        self.metric_accumulators['temp'].append(reading.temperature)
        self.metric_accumulators['humidity'].append(reading.humidity)

        return {
            "timestamp": reading.timestamp,
            "metrics": {
                "PM2.5": MetricAnalysis("PM2.5", reading.pm25, "µg/m³", pm25_status, pm25_score),
                "PM10": MetricAnalysis("PM10", reading.pm10, "µg/m³", pm10_status, pm10_score),
                "CO2": MetricAnalysis("CO2", reading.co2, "ppm", co2_status, co2_score),
                "VOCs": MetricAnalysis("VOCs", reading.vocs, "ppm", voc_status, voc_score),
                "Temperature": MetricAnalysis("Temp", reading.temperature, "°C", "N/A", 100),
                "Humidity": MetricAnalysis("Humidity", reading.humidity, "%", "N/A", 100),
            },
            "composite_score": round(composite_score, 1),
            "overall_condition": overall_status,
            "risk_level": self._get_risk_level(overall_status)
        }

    def _get_risk_level(self, condition: str) -> str:
        if condition == Condition.PREFERRED:
            return "Low"
        elif condition == Condition.ACCEPTABLE:
            return "Mild"
        elif condition == Condition.CAUTION:
            return "High"
        else:
            return "Critical"

    def get_summary_stats(self) -> Dict:
        if self.total_runs == 0:
            return {}

        avg_metrics = {}
        for key, values in self.metric_accumulators.items():
            if values:
                avg_metrics[key] = {
                    "avg": round(sum(values) / len(values), 2),
                    "min": round(min(values), 2),
                    "max": round(max(values), 2),
                }

        dist = {}
        for cond, count in self.condition_counts.items():
            dist[cond] = f"{count} ({count/self.total_runs*100:.1f}%)"

        return {
            "total_samples": self.total_runs,
            "condition_distribution": dist,
            "metric_stats": avg_metrics
        }

# ======================================================================
# PART 4: SENSOR SIMULATOR (SIMULATION MODE - ACTIVE)
# ======================================================================

class SensorSimulator:
    """Generates realistic, time-varying air quality data (for simulation)."""

    def __init__(self):
        self.time_step = 0
        self.base_pm25 = 35
        self.base_pm10 = 60
        self.base_co2 = 450
        self.base_vocs = 0.4

    def generate_reading(self) -> SensorReading:
        self.time_step += 1

        rush_hour_factor = 1.0
        if self.time_step % 12 == 0:
            rush_hour_factor = random.uniform(2.5, 4.0)
        elif self.time_step % 5 == 0:
            rush_hour_factor = random.uniform(0.6, 1.2)

        self.base_pm25 += random.gauss(0, 2)
        self.base_pm25 = max(5, min(300, self.base_pm25 * (0.98 + 0.04 * random.random())))
        self.base_pm10 = self.base_pm25 * random.uniform(1.2, 1.8)
        self.base_pm10 = max(10, min(400, self.base_pm10))
        self.base_co2 += random.gauss(0, 15)
        self.base_co2 = max(350, min(2000, self.base_co2))
        self.base_vocs += random.gauss(0, 0.02)
        self.base_vocs = max(0.1, min(3.5, self.base_vocs))

        pm25_val = self.base_pm25 * rush_hour_factor + random.gauss(0, 3)
        pm10_val = self.base_pm10 * rush_hour_factor + random.gauss(0, 5)
        co2_val = self.base_co2 * (1.0 + (rush_hour_factor - 1.0) * 0.3) + random.gauss(0, 20)
        vocs_val = self.base_vocs * (1.0 + (rush_hour_factor - 1.0) * 0.2) + random.gauss(0, 0.05)
        temp = 22 + 5 * math.sin(self.time_step / 20) + random.gauss(0, 0.5)
        humid = 50 + 15 * math.sin(self.time_step / 30 + 1) + random.gauss(0, 2)

        return SensorReading(
            timestamp=datetime.now(),
            pm25=round(max(0, pm25_val), 1),
            pm10=round(max(0, pm10_val), 1),
            co2=round(max(300, co2_val), 0),
            vocs=round(max(0.05, vocs_val), 2),
            temperature=round(temp, 1),
            humidity=round(max(10, min(95, humid)), 1)
        )

# ======================================================================
# PART 5: PRETTY PRINTERS (Table & Summary)
# ======================================================================

def print_header():
    print("\n" + "="*120)
    print(f"{'🌬️  SMART BREATHE - UNIFIED SYSTEM (ANALYSIS + ACTION ENGINE)':^120}")
    print(f"{'⚙️  Mode: ' + ('SIMULATION (Software Only)' if SIMULATION_MODE else 'HARDWARE (GPIO Enabled)'):^120}")
    print("="*120)
    print(f"{'Timestamp':<20} | {'PM2.5':<20} | {'PM10':<20} | {'CO2':<20} | {'VOCs':<20} | {'Score':<8} | {'Condition':<40}")
    print("-"*120)

def print_analysis(result: Dict):
    ts = result['timestamp'].strftime("%Y-%m-%d %H:%M:%S")
    m = result['metrics']
    
    pm25_str = f"{m['PM2.5'].value} {m['PM2.5'].unit} [{m['PM2.5'].status}]"
    pm10_str = f"{m['PM10'].value} {m['PM10'].unit} [{m['PM10'].status}]"
    co2_str = f"{m['CO2'].value} {m['CO2'].unit} [{m['CO2'].status}]"
    voc_str = f"{m['VOCs'].value} {m['VOCs'].unit} [{m['VOCs'].status}]"
    
    score = result['composite_score']
    condition = result['overall_condition']
    
    print(f"{ts:<20} | {pm25_str:<20} | {pm10_str:<20} | {co2_str:<20} | {voc_str:<20} | {score:>5.1f}%  | {condition:<40}")

    if condition in [Condition.WORST, Condition.CAUTION]:
        print(f"   ⚠️  ALERT: Risk Level = {result['risk_level']} | Temp: {m['Temperature'].value}°C, Humidity: {m['Humidity'].value}%")
    else:
        print(f"   ℹ️  Info: Temp: {m['Temperature'].value}°C, Humidity: {m['Humidity'].value}%")

def print_summary(analyzer: AirQualityAnalyzer):
    stats = analyzer.get_summary_stats()
    if not stats:
        return

    print("\n" + "="*120)
    print(f"{'📊 FINAL STATISTICAL SUMMARY (All Generated Conditions)':^120}")
    print("="*120)
    print(f"Total Samples Collected: {stats['total_samples']}")
    
    print("\n--- Condition Distribution (Preferred to Worst) ---")
    order = [Condition.WORST, Condition.CAUTION, Condition.ACCEPTABLE, Condition.PREFERRED]
    for cond in order:
        if cond in stats['condition_distribution']:
            print(f"  {cond}: {stats['condition_distribution'][cond]}")
        else:
            print(f"  {cond}: 0 (0.0%)")
    
    print("\n--- Aggregated Metric Statistics (Min / Avg / Max) ---")
    for metric, vals in stats['metric_stats'].items():
        print(f"  {metric.upper():<8} | Min: {vals['min']:<8} | Avg: {vals['avg']:<8} | Max: {vals['max']:<8}")

    worst_encountered = Condition.PREFERRED
    best_encountered = Condition.WORST
    for cond in order:
        if cond in stats['condition_distribution'] and stats['condition_distribution'][cond] != "0 (0.0%)":
            worst_encountered = cond
            break
    for cond in reversed(order):
        if cond in stats['condition_distribution'] and stats['condition_distribution'][cond] != "0 (0.0%)":
            best_encountered = cond
            break
    
    print(f"\n🔽 Worst Condition Recorded: {worst_encountered}")
    print(f"🔼 Best Condition Recorded : {best_encountered}")

# ======================================================================
# PART 6: MAIN EXECUTION (SIMULATION ACTIVE)
# ======================================================================

def main():
    """Run the live monitoring simulation with full analysis + actions."""
    analyzer = AirQualityAnalyzer()
    simulator = SensorSimulator()
    action_engine = ActionEngine(simulation=SIMULATION_MODE)
    
    print_header()
    
    try:
        for cycle in range(1, 21):
            reading = simulator.generate_reading()
            result = analyzer.analyze_reading(reading)
            
            print_analysis(result)
            action_engine.execute(result['overall_condition'], result['metrics'])
            
            if cycle % 5 == 0 and cycle < 20:
                print("-"*120)
            
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\n⏹️  Monitoring stopped by user.")
    
    print_summary(analyzer)

if __name__ == "__main__":
    main()


# ======================================================================
# ====== PRODUCTION CODE (COMMENTED OUT) ======
# ======================================================================

"""
To enable PRODUCTION mode:
1. Uncomment everything below this line.
2. Comment out the SIMULATION parts (SensorSimulator, main() loop that uses it).
3. Alternatively, rename production_main() to main() and comment out the old main().

PRODUCTION features:
- Reads from real I2C/Serial sensors (PMS5003, SGP30, BME280).
- Logs data to SQLite database.
- Publishes metrics via MQTT to a cloud broker.
- Uses asyncio for non-blocking, scheduled real-time reads.
- Implements a watchdog timer for system health.

# ----------------------------------------------------------------------
# PRODUCTION CONFIGURATION
# ----------------------------------------------------------------------
# import asyncio
# import sqlite3
# import json
# import serial
# import smbus2
# import paho.mqtt.client as mqtt
# from threading import Timer

# # Database file
# DB_FILE = "smart_breathe_production.db"
# 
# # MQTT Config
# MQTT_BROKER = "localhost"
# MQTT_PORT = 1883
# MQTT_TOPIC = "smartbreathe/sensors"
# 
# # I2C addresses (typical)
# BME280_ADDR = 0x76
# SGP30_ADDR = 0x58
# 
# # Serial port for PMS5003 (adjust to your system)
# PMS_SERIAL_PORT = "/dev/ttyUSB0"

# ----------------------------------------------------------------------
# PRODUCTION SENSOR DRIVERS
# ----------------------------------------------------------------------
# class ProductionSensorReader:
#     'Reads real data from I2C/Serial sensors.'
#     def __init__(self):
#         # self.bus = smbus2.SMBus(1)
#         # self.ser = serial.Serial(PMS_SERIAL_PORT, baudrate=9600, timeout=2)
#         pass
# 
#     def read_pms5003(self):
#         'Read PM2.5 and PM10 from PMS5003.'
#         # Implementation would parse serial data frames
#         pass
# 
#     def read_sgp30(self):
#         'Read CO2 and VOCs from SGP30.'
#         pass
# 
#     def read_bme280(self):
#         'Read Temperature and Humidity.'
#         pass
# 
#     def get_reading(self) -> SensorReading:
#         'Return a complete SensorReading object from real hardware.'
#         # pm25, pm10 = self.read_pms5003()
#         # co2, vocs = self.read_sgp30()
#         # temp, humid = self.read_bme280()
#         # return SensorReading(
#         #     timestamp=datetime.now(),
#         #     pm25=pm25,
#         #     pm10=pm10,
#         #     co2=co2,
#         #     vocs=vocs,
#         #     temperature=temp,
#         #     humidity=humid
#         # )
#         pass

# ----------------------------------------------------------------------
# PRODUCTION DATABASE HANDLER
# ----------------------------------------------------------------------
# class ProductionDatabase:
#     def __init__(self, db_file=DB_FILE):
#         self.conn = sqlite3.connect(db_file)
#         self._create_table()
# 
#     def _create_table(self):
#         cursor = self.conn.cursor()
#         cursor.execute('''
#             CREATE TABLE IF NOT EXISTS readings (
#                 id INTEGER PRIMARY KEY AUTOINCREMENT,
#                 timestamp TEXT,
#                 pm25 REAL,
#                 pm10 REAL,
#                 co2 REAL,
#                 vocs REAL,
#                 temperature REAL,
#                 humidity REAL,
#                 composite_score REAL,
#                 condition TEXT
#             )
#         ''')
#         self.conn.commit()
# 
#     def insert_reading(self, reading: SensorReading, score: float, condition: str):
#         cursor = self.conn.cursor()
#         cursor.execute('''
#             INSERT INTO readings 
#             (timestamp, pm25, pm10, co2, vocs, temperature, humidity, composite_score, condition)
#             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
#         ''', (
#             reading.timestamp.isoformat(),
#             reading.pm25, reading.pm10, reading.co2, reading.vocs,
#             reading.temperature, reading.humidity,
#             score, condition
#         ))
#         self.conn.commit()

# ----------------------------------------------------------------------
# PRODUCTION MQTT PUBLISHER
# ----------------------------------------------------------------------
# class ProductionMQTT:
#     def __init__(self, broker=MQTT_BROKER, port=MQTT_PORT):
#         self.client = mqtt.Client()
#         self.client.connect(broker, port, 60)
# 
#     def publish(self, topic: str, payload: dict):
#         self.client.publish(topic, json.dumps(payload))

# ----------------------------------------------------------------------
# PRODUCTION ASYNCIO SCHEDULER (Non-blocking, real-time)
# ----------------------------------------------------------------------
# async def production_loop(interval_seconds=5):
#     'Async loop that reads sensors, analyzes, logs, and acts.'
#     analyzer = AirQualityAnalyzer()
#     reader = ProductionSensorReader()
#     db = ProductionDatabase()
#     mqtt = ProductionMQTT()
#     action_engine = ActionEngine(simulation=SIMULATION_MODE)  # GPIO still controlled
# 
#     print('🌍 PRODUCTION MODE: Reading real sensors...')
#     cycle = 0
#     
#     while True:
#         try:
#             cycle += 1
#             # 1. Read real hardware
#             reading = reader.get_reading()
#             
#             # 2. Analyze
#             result = analyzer.analyze_reading(reading)
#             
#             # 3. Print (for monitoring)
#             print_analysis(result)
#             
#             # 4. Execute physical actions
#             action_engine.execute(result['overall_condition'], result['metrics'])
#             
#             # 5. Log to SQLite
#             db.insert_reading(
#                 reading, 
#                 result['composite_score'], 
#                 result['overall_condition']
#             )
#             
#             # 6. Publish to MQTT
#             mqtt.publish(MQTT_TOPIC, {
#                 'timestamp': reading.timestamp.isoformat(),
#                 'pm25': reading.pm25,
#                 'pm10': reading.pm10,
#                 'co2': reading.co2,
#                 'vocs': reading.vocs,
#                 'temp': reading.temperature,
#                 'humidity': reading.humidity,
#                 'score': result['composite_score'],
#                 'condition': result['overall_condition']
#             })
#             
#             # 7. Wait for next interval
#             await asyncio.sleep(interval_seconds)
#             
#         except Exception as e:
#             print(f'❌ Production error: {e}')
#             # Watchdog: if error, wait 10s and retry
#             await asyncio.sleep(10)

# ----------------------------------------------------------------------
# PRODUCTION MAIN ENTRY POINT
# ----------------------------------------------------------------------
# def production_main():
#     'Starts the async production loop.'
#     try:
#         asyncio.run(production_loop(interval_seconds=5))
#     except KeyboardInterrupt:
#         print('\n🛑 Production system stopped.')

# # To run production, replace the `if __name__ == "__main__":` block with:
# # if __name__ == "__main__":
# #     production_main()
#
# ======================================================================
# END OF PRODUCTION CODE (COMMENTED OUT)
# ======================================================================
"""