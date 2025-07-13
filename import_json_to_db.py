import os
import json
import psycopg2
from psycopg2.extras import Json, execute_batch
from datetime import datetime
import sys
import time

# Database connection settings
DB_HOST = os.getenv('PGHOST', '192.168.4.94')
DB_PORT = os.getenv('PGPORT', '5432')
DB_NAME = os.getenv('PGDATABASE', 'garmin')
DB_USER = os.getenv('PGUSER', 'healthdata')
DB_PASS = os.getenv('PGPASSWORD', 'Barrack-Drippy3-Armrest')

# Establish database connection
conn = psycopg2.connect(
    host=DB_HOST,
    port=DB_PORT,
    dbname=DB_NAME,
    user=DB_USER,
    password=DB_PASS
)
conn.autocommit = True
cur = conn.cursor()

# Helper functions
parse_date = lambda d: d if isinstance(d, str) else datetime.fromtimestamp(d / 1000).strftime('%Y-%m-%d')
parse_ts = lambda t: t if isinstance(t, str) else datetime.fromtimestamp(t / 1000).strftime('%Y-%m-%d %H:%M:%S')

user_cache = {}
def get_user_id(garmin_user_id=None, email=None):
    if garmin_user_id is not None:
        garmin_user_id = str(garmin_user_id)
    key = (garmin_user_id, email)
    if key in user_cache:
        return user_cache[key]
    cur.execute("SELECT id FROM users WHERE garmin_user_id=%s OR email=%s LIMIT 1", (garmin_user_id, email))
    row = cur.fetchone()
    if row:
        user_cache[key] = row[0]
        return row[0]
    cur.execute("INSERT INTO users (garmin_user_id, email) VALUES (%s, %s) RETURNING id", (garmin_user_id, email))
    user_id = cur.fetchone()[0]
    user_cache[key] = user_id
    return user_id

# Progress bar function
def progress_bar(current, total, prefix='', length=40):
    percent = float(current) / total if total else 0
    filled = int(length * percent)
    bar = '█' * filled + '-' * (length - filled)
    sys.stdout.write(f'\r{prefix} |{bar}| {current}/{total} ({percent:.0%})')
    sys.stdout.flush()
    if current == total:
        sys.stdout.write('\n')

# Import functions
def import_daily_summary():
    print("Importing daily summary data...")
    if not os.path.exists('garmin_data.json'):
        print("  garmin_data.json not found, skipping daily summary import.")
        return
    with open('garmin_data.json') as f:
        data = json.load(f)

    count = 0
    total = len(data)
    for entry in data:
        args = [
            parse_date(entry.get('calendarDate')),
            int(entry.get('steps', 0)),
            int(entry.get('caloriesBurned', 0)),
            float(entry.get('activeCalories', 0.0)),
            float(entry.get('bmrCalories', 0.0)),
            float(entry.get('wellnessCalories', 0.0)),
            float(entry.get('consumedCalories', 0.0)),
            float(entry.get('remainingCalories', 0.0)),
            float(entry.get('vo2Max', 0.0)),
            entry.get('vo2MaxSource'),
            float(entry.get('enduranceScore', 0.0)),
            float(entry.get('trainingReadiness', 0.0)),
            float(entry.get('trainingEffect', 0.0)),
            entry.get('trainingStatus'),
            float(entry.get('bodyBatteryAvg', 0.0)),
            float(entry.get('bodyBatteryMin', 0.0)),
            float(entry.get('bodyBatteryMax', 0.0)),
            float(entry.get('restingHeartRate', 0.0)),
            float(entry.get('maxHeartRate', 0.0)),
            float(entry.get('minHeartRate', 0.0)),
            float(entry.get('avgHeartRate', 0.0)),
            float(entry.get('stressAvg', 0.0)),
            float(entry.get('sleepScore', 0.0)),
            int(entry.get('sleepDuration', 0)),
            float(entry.get('spo2Avg', 0.0)),
            float(entry.get('respirationAvg', 0.0)),
            int(entry.get('hydrationMl', 0)),
            float(entry.get('totalDistanceMeters', 0.0)),
            float(entry.get('weightKg', 0.0)),
            float(entry.get('bodyFatPercent', 0.0)),
            float(entry.get('muscleMassKg', 0.0)),
            float(entry.get('boneMassKg', 0.0)),
            float(entry.get('bmi', 0.0)),
            int(entry.get('bloodPressureSystolic', 0)),
            int(entry.get('bloodPressureDiastolic', 0)),
            float(entry.get('hrvAvg', 0.0)),
            float(entry.get('racePrediction5k', 0.0)),
            float(entry.get('racePrediction10k', 0.0)),
            float(entry.get('racePredictionHalf', 0.0)),
            float(entry.get('racePredictionFull', 0.0)),
            Json(entry.get('maxMetrics') if isinstance(entry.get('maxMetrics'), dict) else {})
        ]

        if len(args) != 41:
            print(f"ERROR: args has {len(args)} elements, but columns has 41! Fix the args list.")

        try:
            cur.execute('''
                INSERT INTO daily_summary (
                    calendar_date, steps, calories_burned, active_calories, bmr_calories, wellness_calories, consumed_calories, remaining_calories,
                    vo2max, vo2max_source, endurance_score, training_readiness, training_effect, training_status,
                    body_battery_avg, body_battery_min, body_battery_max, resting_heart_rate, max_heart_rate, min_heart_rate, avg_heart_rate,
                    stress_avg, sleep_score, sleep_duration, spo2_avg, respiration_avg, hydration_ml, total_distance_meters, weight_kg,
                    body_fat_percent, muscle_mass_kg, bone_mass_kg, bmi, blood_pressure_systolic, blood_pressure_diastolic, hrv_avg,
                    race_prediction_5k, race_prediction_10k, race_prediction_half, race_prediction_full, max_metrics_json
                ) VALUES (
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
                ) ON CONFLICT (calendar_date) DO UPDATE SET
                    steps = EXCLUDED.steps,
                    calories_burned = EXCLUDED.calories_burned,
                    active_calories = EXCLUDED.active_calories,
                    bmr_calories = EXCLUDED.bmr_calories,
                    wellness_calories = EXCLUDED.wellness_calories,
                    consumed_calories = EXCLUDED.consumed_calories,
                    remaining_calories = EXCLUDED.remaining_calories,
                    vo2max = EXCLUDED.vo2max,
                    vo2max_source = EXCLUDED.vo2max_source,
                    endurance_score = EXCLUDED.endurance_score,
                    training_readiness = EXCLUDED.training_readiness,
                    training_effect = EXCLUDED.training_effect,
                    training_status = EXCLUDED.training_status,
                    body_battery_avg = EXCLUDED.body_battery_avg,
                    body_battery_min = EXCLUDED.body_battery_min,
                    body_battery_max = EXCLUDED.body_battery_max,
                    resting_heart_rate = EXCLUDED.resting_heart_rate,
                    max_heart_rate = EXCLUDED.max_heart_rate,
                    min_heart_rate = EXCLUDED.min_heart_rate,
                    avg_heart_rate = EXCLUDED.avg_heart_rate,
                    stress_avg = EXCLUDED.stress_avg,
                    sleep_score = EXCLUDED.sleep_score,
                    sleep_duration = EXCLUDED.sleep_duration,
                    spo2_avg = EXCLUDED.spo2_avg,
                    respiration_avg = EXCLUDED.respiration_avg,
                    hydration_ml = EXCLUDED.hydration_ml,
                    total_distance_meters = EXCLUDED.total_distance_meters,
                    weight_kg = EXCLUDED.weight_kg,
                    body_fat_percent = EXCLUDED.body_fat_percent,
                    muscle_mass_kg = EXCLUDED.muscle_mass_kg,
                    bone_mass_kg = EXCLUDED.bone_mass_kg,
                    bmi = EXCLUDED.bmi,
                    blood_pressure_systolic = EXCLUDED.blood_pressure_systolic,
                    blood_pressure_diastolic = EXCLUDED.blood_pressure_diastolic,
                    hrv_avg = EXCLUDED.hrv_avg,
                    race_prediction_5k = EXCLUDED.race_prediction_5k,
                    race_prediction_10k = EXCLUDED.race_prediction_10k,
                    race_prediction_half = EXCLUDED.race_prediction_half,
                    race_prediction_full = EXCLUDED.race_prediction_full,
                    max_metrics_json = EXCLUDED.max_metrics_json
            ''', args)
            count += 1
        except Exception as e:
            print("ERROR: Failed to import daily summary:", e)
        progress_bar(count, total, prefix='Importing daily summary...')
    print(f"  Daily summary import complete. {count} rows added or updated.")

def import_body_composition():
    print("Importing body composition data...")
    if not os.path.exists('garmin_body_composition.json'):
        print("  garmin_body_composition.json not found, skipping body composition import.")
        return
    with open('garmin_body_composition.json') as f:
        data = json.load(f)
    user_id = get_user_id()
    batch = []
    count = 0
    total = len(data.get('dateWeightList', []))
    for entry in data.get('dateWeightList', []):
        # Safely handle None values for all fields
        weight = entry.get('weight', 0.0) or 0.0
        body_fat = entry.get('bodyFat', 0.0) or 0.0
        muscle_mass = entry.get('muscleMass', 0.0) or 0.0
        bone_mass = entry.get('boneMass', 0.0) or 0.0
        body_water = entry.get('bodyWater', 0.0) or 0.0
        bmi = entry.get('bmi', 0.0) or 0.0
        args = [
            user_id,
            parse_date(entry.get('calendarDate')),
            float(weight) / 1000.0,  # grams to kg
            float(body_fat),
            float(muscle_mass) / 1000.0,  # grams to kg
            float(bone_mass) / 1000.0,  # grams to kg
            float(body_water),
            float(bmi)
        ]
        batch.append(args)
        if len(batch) >= 1000:
            try:
                execute_batch(cur, '''
                    INSERT INTO weigh_ins (
                        user_id, calendar_date, weight_kg, body_fat_percent, muscle_mass_kg, bone_mass_kg, body_water_percent, bmi
                    ) VALUES (
                        %s, %s, %s, %s, %s, %s, %s, %s
                    ) ON CONFLICT (user_id, calendar_date) DO UPDATE SET
                        weight_kg = EXCLUDED.weight_kg,
                        body_fat_percent = EXCLUDED.body_fat_percent,
                        muscle_mass_kg = EXCLUDED.muscle_mass_kg,
                        bone_mass_kg = EXCLUDED.bone_mass_kg,
                        body_water_percent = EXCLUDED.body_water_percent,
                        bmi = EXCLUDED.bmi
                ''', batch)
                count += len(batch)
            except Exception as e:
                print("ERROR: Failed to import body composition batch:", e)
            batch = []
        progress_bar(count, total, prefix='Importing body composition...')
    if batch:
        try:
            execute_batch(cur, '''
                INSERT INTO weigh_ins (
                    user_id, calendar_date, weight_kg, body_fat_percent, muscle_mass_kg, bone_mass_kg, body_water_percent, bmi
                ) VALUES (
                    %s, %s, %s, %s, %s, %s, %s, %s
                ) ON CONFLICT (user_id, calendar_date) DO UPDATE SET
                    weight_kg = EXCLUDED.weight_kg,
                    body_fat_percent = EXCLUDED.body_fat_percent,
                    muscle_mass_kg = EXCLUDED.muscle_mass_kg,
                    bone_mass_kg = EXCLUDED.bone_mass_kg,
                    body_water_percent = EXCLUDED.body_water_percent,
                    bmi = EXCLUDED.bmi
            ''', batch)
            count += len(batch)
        except Exception as e:
            print("ERROR: Failed to import body composition batch:", e)
    print(f"  Body composition import complete. {count} rows added or updated.")

def import_body_battery():
    print("Importing body battery data...")
    if not os.path.exists('garmin_body_battery.json'):
        print("  garmin_body_battery.json not found, skipping body battery import.")
        return
    with open('garmin_body_battery.json') as f:
        data = json.load(f)
    user_id = get_user_id()
    batch = []
    count = 0
    total = sum(len(day.get('bodyBatteryValuesArray', [])) for day in data)
    for day in data:
        values = day.get('bodyBatteryValuesArray', [])
        calendar_date = day.get('date')
        for pair in values:
            if not isinstance(pair, list) or len(pair) != 2:
                continue
            ts_ms, value = pair
            if value is None:
                continue  # Skip None values to avoid TypeError
            ts = datetime.fromtimestamp(ts_ms / 1000.0).strftime('%Y-%m-%d %H:%M:%S')
            batch.append([user_id, calendar_date, ts, int(value)])
            if len(batch) >= 1000:
                try:
                    execute_batch(cur, '''
                        INSERT INTO body_battery_samples (
                            user_id, calendar_date, timestamp, body_battery_level
                        ) VALUES (
                            %s, %s, %s, %s
                        ) ON CONFLICT (user_id, timestamp) DO UPDATE SET
                            body_battery_level = EXCLUDED.body_battery_level
                    ''', batch)
                    count += len(batch)
                except Exception as e:
                    print("ERROR: Failed to import body battery batch:", e)
                batch = []
        progress_bar(count, total, prefix='Importing body battery...')
    # Insert any remaining
    if batch:
        try:
            execute_batch(cur, '''
                INSERT INTO body_battery_samples (
                    user_id, calendar_date, timestamp, body_battery_level
                ) VALUES (
                    %s, %s, %s, %s
                ) ON CONFLICT (user_id, timestamp) DO UPDATE SET
                    body_battery_level = EXCLUDED.body_battery_level
            ''', batch)
            count += len(batch)
        except Exception as e:
            print("ERROR: Failed to import body battery batch:", e)
    print(f"  Body battery import complete. {count} rows added or updated.")

def import_endurance_scores():
    print("Importing endurance score data...")
    if not os.path.exists('garmin_endurance_score.json'):
        print("  garmin_endurance_score.json not found, skipping endurance score import.")
        return
    with open('garmin_endurance_score.json') as f:
        data = json.load(f)
    user_id = get_user_id()
    batch = []
    count = 0
    total = len(data)
    for entry in data:
        dto = entry.get('enduranceScoreDTO')
        if not dto:
            continue
        calendar_date = dto.get('calendarDate')
        score = dto.get('overallScore')
        if calendar_date is None or score is None:
            continue
        args = [user_id, calendar_date, float(score)]
        batch.append(args)
        if len(batch) >= 1000:
            try:
                execute_batch(cur, '''
                    INSERT INTO endurance_scores (
                        user_id, calendar_date, endurance_score
                    ) VALUES (
                        %s, %s, %s
                    ) ON CONFLICT (user_id, calendar_date) DO UPDATE SET
                        endurance_score = EXCLUDED.endurance_score
                ''', batch)
                count += len(batch)
            except Exception as e:
                print("ERROR: Failed to import endurance score batch:", e)
            batch = []
        progress_bar(count, total, prefix='Importing endurance scores...')
    if batch:
        try:
            execute_batch(cur, '''
                INSERT INTO endurance_scores (
                    user_id, calendar_date, endurance_score
                ) VALUES (
                    %s, %s, %s
                ) ON CONFLICT (user_id, calendar_date) DO UPDATE SET
                    endurance_score = EXCLUDED.endurance_score
            ''', batch)
            count += len(batch)
        except Exception as e:
            print("ERROR: Failed to import endurance score batch:", e)
    print(f"  Endurance score import complete. {count} rows added or updated.")

def import_heart_rate_samples():
    print("Importing heart rate samples (batch mode)...")
    if not os.path.exists('garmin_heartrate.json'):
        print("  garmin_heartrate.json not found, skipping heart rate import.")
        return
    with open('garmin_heartrate.json') as f:
        data = json.load(f)
    batch = []
    count = 0
    # Fix: handle None for heartRateValues
    total = sum(len(entry.get('heartRateValues') or []) for entry in data)
    for entry in data:
        user_id = get_user_id(garmin_user_id=entry.get('userProfilePK'))
        calendar_date = parse_date(entry.get('calendarDate'))
        values = entry.get('heartRateValues') or []
        for pair in values:
            if not isinstance(pair, list) or len(pair) != 2:
                continue
            ts_ms, heart_rate = pair
            if heart_rate is None:
                continue
            ts = datetime.fromtimestamp(ts_ms / 1000.0).strftime('%Y-%m-%d %H:%M:%S')
            batch.append((user_id, calendar_date, ts, int(heart_rate)))
            if len(batch) >= 1000:
                try:
                    execute_batch(cur, '''
                        INSERT INTO heart_rate_samples (
                            user_id, calendar_date, timestamp, heart_rate
                        ) VALUES (
                            %s, %s, %s, %s
                        ) ON CONFLICT (user_id, timestamp) DO UPDATE SET
                            heart_rate = EXCLUDED.heart_rate
                    ''', batch)
                    count += len(batch)
                except Exception as e:
                    print("ERROR: Failed to import heart rate batch:", e)
                batch = []
        progress_bar(count, total, prefix='Importing heart rate samples...')
    # Insert any remaining
    if batch:
        try:
            execute_batch(cur, '''
                INSERT INTO heart_rate_samples (
                    user_id, calendar_date, timestamp, heart_rate
                ) VALUES (
                    %s, %s, %s, %s
                ) ON CONFLICT (user_id, timestamp) DO UPDATE SET
                    heart_rate = EXCLUDED.heart_rate
            ''', batch)
            count += len(batch)
        except Exception as e:
            print("ERROR: Failed to import heart rate batch:", e)
    print(f"  Heart rate import complete. {count} rows added or updated.")

def import_hrv_samples():
    print("Importing HRV samples (batch mode)...")
    if not os.path.exists('garmin_hrv.json'):
        print("  garmin_hrv.json not found, skipping HRV import.")
        return
    with open('garmin_hrv.json') as f:
        data = json.load(f)
    batch = []
    count = 0
    total = sum(len(entry.get('hrvReadings', [])) for entry in data)
    for entry in data:
        user_id = get_user_id(garmin_user_id=entry.get('userProfilePk'))
        hrv_summary = entry.get('hrvSummary', {})
        calendar_date = parse_date(hrv_summary.get('calendarDate'))
        readings = entry.get('hrvReadings', [])
        for reading in readings:
            hrv_value = reading.get('hrvValue')
            ts = reading.get('readingTimeGMT')
            if hrv_value is None or ts is None:
                continue
            batch.append((user_id, calendar_date, ts, float(hrv_value)))
            if len(batch) >= 1000:
                try:
                    execute_batch(cur, '''
                        INSERT INTO hrv_samples (
                            user_id, calendar_date, timestamp, hrv_value
                        ) VALUES (
                            %s, %s, %s, %s
                        ) ON CONFLICT (user_id, timestamp) DO UPDATE SET
                            hrv_value = EXCLUDED.hrv_value
                    ''', batch)
                    count += len(batch)
                except Exception as e:
                    print("ERROR: Failed to import HRV batch:", e)
                batch = []
        progress_bar(count, total, prefix='Importing HRV samples...')
    if batch:
        try:
            execute_batch(cur, '''
                INSERT INTO hrv_samples (
                    user_id, calendar_date, timestamp, hrv_value
                ) VALUES (
                    %s, %s, %s, %s
                ) ON CONFLICT (user_id, timestamp) DO UPDATE SET
                    hrv_value = EXCLUDED.hrv_value
            ''', batch)
            count += len(batch)
        except Exception as e:
            print("ERROR: Failed to import HRV batch:", e)
    print(f"  HRV import complete. {count} rows added or updated.")

def import_race_predictions():
    print("Importing race predictions...")
    if not os.path.exists('garmin_race_predictions.json'):
        print("  garmin_race_predictions.json not found, skipping race predictions import.")
        return
    with open('garmin_race_predictions.json') as f:
        data = json.load(f)
    batch = []
    count = 0
    total = len(data)
    for entry in data:
        user_id = get_user_id(garmin_user_id=entry.get('userId'))
        calendar_date = parse_date(entry.get('calendarDate'))
        for dist, key in [("5k", "time5K"), ("10k", "time10K"), ("half_marathon", "timeHalfMarathon"), ("marathon", "timeMarathon")]:
            time_val = entry.get(key)
            if time_val is not None:
                batch.append((user_id, calendar_date, dist, float(time_val)))
            if len(batch) >= 1000:
                try:
                    execute_batch(cur, '''
                        INSERT INTO race_predictions (
                            user_id, calendar_date, distance, predicted_time_seconds
                        ) VALUES (
                            %s, %s, %s, %s
                        ) ON CONFLICT (user_id, calendar_date, distance) DO UPDATE SET
                            predicted_time_seconds = EXCLUDED.predicted_time_seconds
                    ''', batch)
                    count += len(batch)
                except Exception as e:
                    print("ERROR: Failed to import race predictions batch:", e)
                batch = []
        progress_bar(count, total, prefix='Importing race predictions...')
    if batch:
        try:
            execute_batch(cur, '''
                INSERT INTO race_predictions (
                    user_id, calendar_date, distance, predicted_time_seconds
                ) VALUES (
                    %s, %s, %s, %s
                ) ON CONFLICT (user_id, calendar_date, distance) DO UPDATE SET
                    predicted_time_seconds = EXCLUDED.predicted_time_seconds
            ''', batch)
            count += len(batch)
        except Exception as e:
            print("ERROR: Failed to import race predictions batch:", e)
    print(f"  Race predictions import complete. {count} rows added or updated.")

def import_respiration_samples():
    print("Importing respiration samples (batch mode)...")
    if not os.path.exists('garmin_respiration.json'):
        print("  garmin_respiration.json not found, skipping respiration import.")
        return
    with open('garmin_respiration.json') as f:
        data = json.load(f)
    batch = []
    count = 0
    total = sum(len(entry.get('respirationValuesArray', [])) for entry in data)
    for entry in data:
        user_id = get_user_id(garmin_user_id=entry.get('userProfilePK'))
        calendar_date = parse_date(entry.get('calendarDate'))
        values = entry.get('respirationValuesArray', [])
        for pair in values:
            if not isinstance(pair, list) or len(pair) != 2:
                continue
            ts_ms, respiration = pair
            if respiration is None:
                continue
            ts = datetime.fromtimestamp(ts_ms / 1000.0).strftime('%Y-%m-%d %H:%M:%S')
            batch.append((user_id, calendar_date, ts, float(respiration)))
            if len(batch) >= 1000:
                try:
                    execute_batch(cur, '''
                        INSERT INTO respiration_samples (
                            user_id, calendar_date, timestamp, respiration_value
                        ) VALUES (
                            %s, %s, %s, %s
                        ) ON CONFLICT (user_id, timestamp) DO UPDATE SET
                            respiration_value = EXCLUDED.respiration_value
                    ''', batch)
                    count += len(batch)
                except Exception as e:
                    print("ERROR: Failed to import respiration batch:", e)
                batch = []
        progress_bar(count, total, prefix='Importing respiration samples...')
    if batch:
        try:
            execute_batch(cur, '''
                INSERT INTO respiration_samples (
                    user_id, calendar_date, timestamp, respiration_value
                ) VALUES (
                    %s, %s, %s, %s
                ) ON CONFLICT (user_id, timestamp) DO UPDATE SET
                    respiration_value = EXCLUDED.respiration_value
            ''', batch)
            count += len(batch)
        except Exception as e:
            print("ERROR: Failed to import respiration batch:", e)
    print(f"  Respiration import complete. {count} rows added or updated.")

def import_resting_heart_rate():
    print("Importing resting heart rate data...")
    if not os.path.exists('garmin_rhr.json'):
        print("  garmin_rhr.json not found, skipping RHR import.")
        return
    with open('garmin_rhr.json') as f:
        data = json.load(f)
    batch = []
    count = 0
    total = len(data)
    for entry in data:
        user_id = get_user_id(garmin_user_id=entry.get('userProfileId'))
        metrics = entry.get('allMetrics', {}).get('metricsMap', {})
        rhr_list = metrics.get('WELLNESS_RESTING_HEART_RATE', [])
        for rhr in rhr_list:
            calendar_date = parse_date(rhr.get('calendarDate'))
            value = rhr.get('value')
            if value is None or calendar_date is None:
                continue
            batch.append((user_id, calendar_date, float(value)))
    if batch:
        try:
            execute_batch(cur, '''
                INSERT INTO daily_summary (
                    user_id, calendar_date, resting_heart_rate
                ) VALUES (
                    %s, %s, %s
                ) ON CONFLICT (calendar_date) DO UPDATE SET
                    resting_heart_rate = EXCLUDED.resting_heart_rate
            ''', batch)
            count += len(batch)
        except Exception as e:
            print("ERROR: Failed to import resting heart rate:", e)
    print(f"  Resting heart rate import complete. {count} rows added or updated.")

def import_sleep_stages():
    print("Importing sleep stages from garmin_sleep.json ...")
    if not os.path.exists('garmin_sleep.json'):
        print("  garmin_sleep.json not found, skipping sleep stages import.")
        return
    with open('garmin_sleep.json') as f:
        data = json.load(f)
    user_id = get_user_id()
    count = 0
    total = len(data)
    for entry in data:
        dto = entry.get('dailySleepDTO', {})
        calendar_date = dto.get('calendarDate')
        if not calendar_date:
            continue
        stages = [
            ("deep", dto.get('deepSleepSeconds', 0)),
            ("light", dto.get('lightSleepSeconds', 0)),
            ("rem", dto.get('remSleepSeconds', 0)),
            ("awake", dto.get('awakeSleepSeconds', 0)),
        ]
        for stage, seconds in stages:
            if seconds is None:
                continue
            minutes = int(round(float(seconds) / 60.0))
            args = [user_id, calendar_date, stage, minutes]
            try:
                cur.execute('''
                    INSERT INTO sleep_stages (
                        user_id, calendar_date, stage, duration
                    ) VALUES (
                        %s, %s, %s, %s
                    ) ON CONFLICT (calendar_date, stage) DO UPDATE SET
                        duration = EXCLUDED.duration
                ''', args)
                count += 1
            except Exception as e:
                print(f"ERROR: Failed to import sleep stage {stage} for {calendar_date}: {e}")
        progress_bar(count, total, prefix='Importing sleep stages...')
    print(f"  Sleep stages import complete. {count} rows added or updated.")

def import_spo2():
    print("Importing SpO2 data from garmin_spo2.json ...")
    if not os.path.exists('garmin_spo2.json'):
        print("  garmin_spo2.json not found, skipping SpO2 import.")
        return
    with open('garmin_spo2.json') as f:
        data = json.load(f)
    count = 0
    total = len(data)
    for entry in data:
        calendar_date = entry.get('calendarDate')
        if not calendar_date:
            continue
        # Use the first non-null of averageSpO2, avgSleepSpO2, lastSevenDaysAvgSpO2
        spo2_avg = entry.get('averageSpO2')
        if spo2_avg is None:
            spo2_avg = entry.get('avgSleepSpO2')
        if spo2_avg is None:
            spo2_avg = entry.get('lastSevenDaysAvgSpO2')
        if spo2_avg is None:
            continue  # nothing to import
        try:
            cur.execute('''
                INSERT INTO daily_summary (
                    calendar_date, spo2_avg
                ) VALUES (
                    %s, %s
                ) ON CONFLICT (calendar_date) DO UPDATE SET
                    spo2_avg = EXCLUDED.spo2_avg
            ''', [calendar_date, spo2_avg])
            count += 1
        except Exception as e:
            print(f"ERROR: Failed to import SpO2 for {calendar_date}: {e}")
        progress_bar(count, total, prefix='Importing SpO2 data...')
    print(f"  SpO2 import complete. {count} rows added or updated.")

def import_garmin_stats():
    print("Importing Garmin stats from garmin_stats.json ...")
    if not os.path.exists('garmin_stats.json'):
        print("  garmin_stats.json not found, skipping Garmin stats import.")
        return
    with open('garmin_stats.json') as f:
        data = json.load(f)
    count = 0
    total = len(data)
    # Mapping from JSON keys to daily_summary columns
    field_map = {
        'totalSteps': 'steps',
        'totalKilocalories': 'calories_burned',
        'activeKilocalories': 'active_calories',
        'bmrKilocalories': 'bmr_calories',
        'wellnessKilocalories': 'wellness_calories',
        'consumedKilocalories': 'consumed_calories',
        'remainingKilocalories': 'remaining_calories',
        'totalDistanceMeters': 'total_distance_meters',
        'restingHeartRate': 'resting_heart_rate',
        'maxHeartRate': 'max_heart_rate',
        'minHeartRate': 'min_heart_rate',
        'averageStressLevel': 'stress_avg',
        'sleepingSeconds': 'sleep_duration',
        'avgWakingRespirationValue': 'respiration_avg',
        # Add more mappings as needed
    }
    for entry in data:
        calendar_date = entry.get('calendarDate')
        if not calendar_date:
            continue
        columns = []
        values = []
        for json_key, col in field_map.items():
            val = entry.get(json_key)
            if val is not None:
                # Convert seconds to minutes for sleep_duration
                if col == 'sleep_duration':
                    val = int(round(float(val) / 60.0))
                columns.append(col)
                values.append(val)
        if not columns:
            continue
        # Always include calendar_date
        columns = ['calendar_date'] + columns
        values = [calendar_date] + values
        # Build upsert SQL
        set_clause = ', '.join([f"{col} = EXCLUDED.{col}" for col in columns[1:]])
        sql = f"""
            INSERT INTO daily_summary (
                {', '.join(columns)}
            ) VALUES (
                {', '.join(['%s'] * len(columns))}
            ) ON CONFLICT (calendar_date) DO UPDATE SET
                {set_clause}
        """
        try:
            cur.execute(sql, values)
            count += 1
        except Exception as e:
            print(f"ERROR: Failed to import Garmin stats for {calendar_date}: {e}")
        progress_bar(count, total, prefix='Importing Garmin stats...')
    print(f"  Garmin stats import complete. {count} rows added or updated.")

def import_stress_samples():
    print("Importing stress samples from garmin_stress.json ...")
    if not os.path.exists('garmin_stress.json'):
        print("  garmin_stress.json not found, skipping stress samples import.")
        return
    with open('garmin_stress.json') as f:
        data = json.load(f)
    batch = []
    count = 0
    total = sum(len(entry.get('stressValuesArray', [])) for entry in data)
    for entry in data:
        user_id = get_user_id(garmin_user_id=entry.get('userProfilePK'))
        calendar_date = entry.get('calendarDate')
        start_ts = entry.get('startTimestampGMT')
        end_ts = entry.get('endTimestampGMT')
        values = entry.get('stressValuesArray', [])
        # Flatten values (each is a list of 1 int)
        values = [v[0] for v in values if isinstance(v, list) and len(v) > 0]
        if not (start_ts and end_ts and values):
            continue
        # Detect scale and rescale if needed
        max_val = max([v for v in values if v not in (-1, -2) and v is not None], default=0)
        scale = 1
        if max_val > 2000:
            scale = 100
        elif max_val > 200:
            scale = 10
        # Calculate timestamps for each sample
        try:
            start_dt = datetime.strptime(start_ts, '%Y-%m-%dT%H:%M:%S.%f')
            end_dt = datetime.strptime(end_ts, '%Y-%m-%dT%H:%M:%S.%f')
        except Exception as e:
            print(f"ERROR: Invalid timestamp in stress entry for {calendar_date}: {e}")
            continue
        total = len(values)
        if total < 2:
            continue
        delta = (end_dt - start_dt) / (total - 1)
        for i, stress_level in enumerate(values):
            if stress_level in (-1, -2) or stress_level is None:
                continue
            val = stress_level / scale
            if not (0 <= val <= 200):
                continue
            ts = start_dt + delta * i
            ts_str = ts.strftime('%Y-%m-%d %H:%M:%S')
            batch.append((user_id, calendar_date, ts_str, int(round(val))))
            if len(batch) >= 1000:
                try:
                    execute_batch(cur, '''
                        INSERT INTO stress_samples (
                            user_id, calendar_date, timestamp, stress_level
                        ) VALUES (
                            %s, %s, %s, %s
                        ) ON CONFLICT (user_id, timestamp) DO UPDATE SET
                            stress_level = EXCLUDED.stress_level
                    ''', batch)
                    count += len(batch)
                except Exception as e:
                    print("ERROR: Failed to import stress batch:", e)
                batch = []
        progress_bar(count, total, prefix='Importing stress samples...')
    if batch:
        try:
            execute_batch(cur, '''
                INSERT INTO stress_samples (
                    user_id, calendar_date, timestamp, stress_level
                ) VALUES (
                    %s, %s, %s, %s
                ) ON CONFLICT (user_id, timestamp) DO UPDATE SET
                    stress_level = EXCLUDED.stress_level
            ''', batch)
            count += len(batch)
        except Exception as e:
            print("ERROR: Failed to import stress batch:", e)
    print(f"  Stress samples import complete. {count} rows added or updated.")

def import_training_status():
    print("Importing training status from garmin_training_status.json ...")
    if not os.path.exists('garmin_training_status.json'):
        print("  garmin_training_status.json not found, skipping training status import.")
        return
    with open('garmin_training_status.json') as f:
        data = json.load(f)
    vo2max_batch = []
    metrics_batch = []
    vo2max_dates = set()
    metrics_dates = set()
    total = len(data)
    for idx, entry in enumerate(data, 1):
        # --- VO2Max ---
        vo2 = entry.get('mostRecentVO2Max', {})
        generic = vo2.get('generic', {})
        calendar_date = generic.get('calendarDate')
        vo2max = generic.get('vo2MaxPreciseValue') or generic.get('vo2MaxValue')
        if calendar_date and vo2max is not None and calendar_date not in vo2max_dates:
            vo2max_batch.append((calendar_date, float(vo2max), 'garmin', None))
            vo2max_dates.add(calendar_date)
        # --- Training Status ---
        status = entry.get('mostRecentTrainingStatus', {})
        latest = status.get('latestTrainingStatusData', {})
        for device_data in latest.values():
            cal_date = device_data.get('calendarDate')
            training_status = device_data.get('trainingStatusFeedbackPhrase')
            effect = device_data.get('acuteTrainingLoadDTO', {}).get('dailyAcuteChronicWorkloadRatio')
            if cal_date and cal_date not in metrics_dates:
                metrics_batch.append((cal_date, None, training_status, effect))
                metrics_dates.add(cal_date)
        progress_bar(idx, total, prefix='Importing training status...')
    # Upsert VO2Max (single-user: calendar_date is unique)
    if vo2max_batch:
        try:
            execute_batch(cur, '''
                INSERT INTO vo2max_samples (
                    calendar_date, vo2max, source, feedback
                ) VALUES (
                    %s, %s, %s, %s
                ) ON CONFLICT (calendar_date) DO UPDATE SET
                    vo2max = EXCLUDED.vo2max,
                    source = EXCLUDED.source,
                    feedback = EXCLUDED.feedback
            ''', vo2max_batch)
            print(f"  VO2Max import complete. {len(vo2max_batch)} rows added or updated.")
        except Exception as e:
            print(f"ERROR: Failed to import VO2Max: {e}")
    # Upsert Training Metrics (single-user: calendar_date is unique)
    if metrics_batch:
        try:
            execute_batch(cur, '''
                INSERT INTO training_metrics (
                    calendar_date, readiness_score, status, effect
                ) VALUES (
                    %s, %s, %s, %s
                ) ON CONFLICT (calendar_date) DO UPDATE SET
                    readiness_score = EXCLUDED.readiness_score,
                    status = EXCLUDED.status,
                    effect = EXCLUDED.effect
            ''', metrics_batch)
            print(f"  Training metrics import complete. {len(metrics_batch)} rows added or updated.")
        except Exception as e:
            print(f"ERROR: Failed to import training metrics: {e}")

def import_weigh_ins():
    print("Importing weigh-ins from garmin_weigh_ins.json ...")
    if not os.path.exists('garmin_weigh_ins.json'):
        print("  garmin_weigh_ins.json not found, skipping weigh-ins import.")
        return
    with open('garmin_weigh_ins.json') as f:
        data = json.load(f)
    user_id = get_user_id()
    summaries = data.get('dailyWeightSummaries', [])
    batch = []
    count = 0
    total = sum(len(day.get('allWeightMetrics', [])) for day in summaries)
    for day in summaries:
        for entry in day.get('allWeightMetrics', []):
            calendar_date = entry.get('calendarDate')
            weight_kg = float(entry.get('weight', 0.0)) / 1000.0 if entry.get('weight') is not None else None
            body_fat = entry.get('bodyFat')
            muscle_mass_kg = float(entry.get('muscleMass', 0.0)) / 1000.0 if entry.get('muscleMass') is not None else None
            bone_mass_kg = float(entry.get('boneMass', 0.0)) / 1000.0 if entry.get('boneMass') is not None else None
            body_water = entry.get('bodyWater')
            bmi = entry.get('bmi')
            # lean_mass and fat_mass are not in the JSON, set to None
            args = [user_id, calendar_date, weight_kg, body_fat, muscle_mass_kg, bone_mass_kg, body_water, None, None, bmi]
            batch.append(args)
            if len(batch) >= 1000:
                try:
                    execute_batch(cur, '''
                        INSERT INTO weigh_ins (
                            user_id, calendar_date, weight_kg, body_fat_percent, muscle_mass_kg, bone_mass_kg, body_water_percent, lean_mass, fat_mass, bmi
                        ) VALUES (
                            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
                        ) ON CONFLICT (user_id, calendar_date) DO UPDATE SET
                            weight_kg = EXCLUDED.weight_kg,
                            body_fat_percent = EXCLUDED.body_fat_percent,
                            muscle_mass_kg = EXCLUDED.muscle_mass_kg,
                            bone_mass_kg = EXCLUDED.bone_mass_kg,
                            body_water_percent = EXCLUDED.body_water_percent,
                            bmi = EXCLUDED.bmi
                    ''', batch)
                    count += len(batch)
                except Exception as e:
                    print(f"ERROR: Failed to import weigh-in batch: {e}")
                batch = []
            progress_bar(count, total, prefix='Importing weigh-ins...')
    if batch:
        try:
            execute_batch(cur, '''
                INSERT INTO weigh_ins (
                    user_id, calendar_date, weight_kg, body_fat_percent, muscle_mass_kg, bone_mass_kg, body_water_percent, lean_mass, fat_mass, bmi
                ) VALUES (
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
                ) ON CONFLICT (user_id, calendar_date) DO UPDATE SET
                    weight_kg = EXCLUDED.weight_kg,
                    body_fat_percent = EXCLUDED.body_fat_percent,
                    muscle_mass_kg = EXCLUDED.muscle_mass_kg,
                    bone_mass_kg = EXCLUDED.bone_mass_kg,
                    body_water_percent = EXCLUDED.body_water_percent,
                    bmi = EXCLUDED.bmi
            ''', batch)
            count += len(batch)
        except Exception as e:
            print(f"ERROR: Failed to import weigh-in batch: {e}")
    print(f"  Weigh-ins import complete. {count} rows added or updated.")

def import_sleep_score_from_garmin_sleep():
    print("Importing sleep score from garmin_sleep.json ...")
    if not os.path.exists('garmin_sleep.json'):
        print("  garmin_sleep.json not found, skipping sleep score import.")
        return
    with open('garmin_sleep.json') as f:
        data = json.load(f)
    count = 0
    total = len(data)
    for entry in data:
        # Try to get calendar_date from dailySleepDTO, else from top-level
        dto = entry.get('dailySleepDTO', {})
        calendar_date = dto.get('calendarDate') or entry.get('calendarDate')
        # Try to get sleep score from dailySleepDTO['sleepScores']['overall']['value']
        sleep_score = None
        sleep_scores = dto.get('sleepScores', {})
        if sleep_scores:
            overall = sleep_scores.get('overall', {})
            sleep_score = overall.get('value')
        # Fallback to previous logic if not found
        if sleep_score is None:
            overall = dto.get('overall', {})
            if not overall:
                overall = entry.get('overall', {})
            sleep_score = overall.get('value')
        if not calendar_date or sleep_score is None:
            continue
        try:
            cur.execute('''
                INSERT INTO daily_summary (
                    calendar_date, sleep_score
                ) VALUES (
                    %s, %s
                ) ON CONFLICT (calendar_date) DO UPDATE SET
                    sleep_score = EXCLUDED.sleep_score
            ''', [calendar_date, sleep_score])
            count += 1
        except Exception as e:
            print(f"ERROR: Failed to import sleep score for {calendar_date}: {e}")
        progress_bar(count, total, prefix='Importing sleep scores...')
    print(f"  Sleep score import complete. {count} rows added or updated.")

def main():
    print("Starting import process...")
    import_daily_summary()
    import_body_composition()
    import_body_battery()
    import_endurance_scores()
    import_heart_rate_samples()
    import_hrv_samples()
    import_race_predictions()
    import_respiration_samples()
    import_stress_samples()
    import_sleep_stages()
    import_resting_heart_rate()
    import_spo2()
    import_garmin_stats()
    import_training_status()
    import_weigh_ins()
    import_sleep_score_from_garmin_sleep()  # <-- Add this call
    print("All JSON files imported into the database.")

if __name__ == "__main__":
    main()
