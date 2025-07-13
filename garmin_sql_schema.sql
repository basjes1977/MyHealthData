-- Garmin & MyFitnessPal Analytics SQL Schema
-- Covers all major health/activity/nutrition data, including VO2Max, enduranceScore, training readiness, training effect, race predictions, HRV, max metrics, etc.

-- 1. User Table (optional, for multi-user support)
CREATE TABLE users (
    id SERIAL PRIMARY KEY, -- Unique identifier for each user
    garmin_user_id TEXT UNIQUE, -- Garmin user ID
    email TEXT -- User email address
);

-- 2. Daily Summary Table
CREATE TABLE daily_summary (
    id SERIAL PRIMARY KEY, -- Unique identifier for each daily summary
    user_id INTEGER REFERENCES users(id), -- Foreign key to users table
    calendar_date DATE NOT NULL, -- Date of the summary
    steps INTEGER DEFAULT 0, -- Total steps taken
    calories_burned INTEGER DEFAULT 0, -- Total calories burned
    active_calories DECIMAL(10, 2) DEFAULT 0.00, -- Active calories burned
    bmr_calories DECIMAL(10, 2) DEFAULT 0.00, -- Basal metabolic rate calories
    wellness_calories DECIMAL(10, 2) DEFAULT 0.00, -- Wellness calories burned
    consumed_calories DECIMAL(10, 2) DEFAULT 0.00, -- Total calories consumed
    remaining_calories DECIMAL(10, 2) DEFAULT 0.00, -- Remaining calories
    vo2max DECIMAL(5, 2), -- VO2Max value
    vo2max_source TEXT, -- Source of VO2Max data
    endurance_score DECIMAL(5, 2), -- Endurance score
    training_readiness DECIMAL(5, 2), -- Training readiness score
    training_effect DECIMAL(5, 2), -- Training effect score
    training_status TEXT, -- Training status description
    body_battery_avg DECIMAL(5, 2), -- Average body battery level
    body_battery_min DECIMAL(5, 2), -- Minimum body battery level
    body_battery_max DECIMAL(5, 2), -- Maximum body battery level
    resting_heart_rate DECIMAL(5, 2), -- Resting heart rate
    max_heart_rate DECIMAL(5, 2), -- Maximum heart rate
    min_heart_rate DECIMAL(5, 2), -- Minimum heart rate
    avg_heart_rate DECIMAL(5, 2), -- Average heart rate
    stress_avg DECIMAL(5, 2), -- Average stress level
    sleep_score DECIMAL(5, 2), -- Sleep score
    sleep_duration INTEGER DEFAULT 0, -- Total sleep duration in minutes
    spo2_avg DECIMAL(5, 2), -- Average SpO2 level
    respiration_avg DECIMAL(5, 2), -- Average respiration rate
    hydration_ml INTEGER DEFAULT 0, -- Total hydration in milliliters
    total_distance_meters DECIMAL(10, 2) DEFAULT 0.00, -- Total distance in meters
    weight_kg DECIMAL(5, 2), -- Weight in kilograms
    body_fat_percent DECIMAL(5, 2), -- Body fat percentage
    muscle_mass_kg DECIMAL(5, 2), -- Muscle mass in kilograms
    bone_mass_kg DECIMAL(5, 2), -- Bone mass in kilograms
    bmi DECIMAL(5, 2), -- Body Mass Index
    blood_pressure_systolic INTEGER, -- Systolic blood pressure
    blood_pressure_diastolic INTEGER, -- Diastolic blood pressure
    hrv_avg DECIMAL(5, 2), -- Average heart rate variability
    race_prediction_5k DECIMAL(10, 2), -- Predicted time for 5k race in seconds
    race_prediction_10k DECIMAL(10, 2), -- Predicted time for 10k race in seconds
    race_prediction_half DECIMAL(10, 2), -- Predicted time for half marathon in seconds
    race_prediction_full DECIMAL(10, 2), -- Predicted time for full marathon in seconds
    max_metrics_json JSONB -- JSON field for additional max metrics
);

-- 3. Heart Rate Time Series
CREATE TABLE heart_rate_samples (
    id SERIAL PRIMARY KEY, -- Unique identifier for each heart rate sample
    user_id INTEGER REFERENCES users(id), -- Foreign key to users table
    calendar_date DATE NOT NULL, -- Date of the sample
    timestamp TIMESTAMP NOT NULL, -- Timestamp of the sample
    heart_rate INTEGER NOT NULL -- Heart rate value
);

-- 4. Stress Time Series
CREATE TABLE stress_samples (
    id SERIAL PRIMARY KEY, -- Unique identifier for each stress sample
    user_id INTEGER REFERENCES users(id), -- Foreign key to users table
    calendar_date DATE NOT NULL, -- Date of the sample
    timestamp TIMESTAMP NOT NULL, -- Timestamp of the sample
    stress_level INTEGER NOT NULL -- Stress level value
);

-- 5. Body Battery Time Series
CREATE TABLE body_battery_samples (
    id SERIAL PRIMARY KEY, -- Unique identifier for each body battery sample
    user_id INTEGER REFERENCES users(id), -- Foreign key to users table
    calendar_date DATE NOT NULL, -- Date of the sample
    timestamp TIMESTAMP NOT NULL, -- Timestamp of the sample
    body_battery_level INTEGER NOT NULL -- Body battery level
);

-- 6. Sleep Stages
CREATE TABLE sleep_stages (
    id SERIAL PRIMARY KEY, -- Unique identifier for each sleep stage
    user_id INTEGER REFERENCES users(id), -- Foreign key to users table
    calendar_date DATE NOT NULL, -- Date of the sleep stage
    stage TEXT NOT NULL, -- Sleep stage (e.g., light, deep, REM)
    duration INTEGER NOT NULL -- Duration of the sleep stage in minutes
);

-- 7. Weight/Body Composition
CREATE TABLE weigh_ins (
    id SERIAL PRIMARY KEY, -- Unique identifier for each weigh-in
    user_id INTEGER REFERENCES users(id), -- Foreign key to users table
    calendar_date DATE NOT NULL, -- Date of the weigh-in
    weight_kg DECIMAL(5, 2), -- Weight in kilograms
    body_fat_percent DECIMAL(5, 2), -- Body fat percentage
    muscle_mass_kg DECIMAL(5, 2), -- Muscle mass in kilograms
    bone_mass_kg DECIMAL(5, 2), -- Bone mass in kilograms
    body_water_percent DECIMAL(5, 2), -- Body water percentage
    lean_mass DECIMAL(5, 2), -- Lean mass in kilograms
    fat_mass DECIMAL(5, 2), -- Fat mass in kilograms
    bmi DECIMAL(5, 2) -- Body Mass Index
);

-- 8. Blood Pressure
CREATE TABLE blood_pressure (
    id SERIAL PRIMARY KEY, -- Unique identifier for each blood pressure reading
    user_id INTEGER REFERENCES users(id), -- Foreign key to users table
    calendar_date DATE NOT NULL, -- Date of the reading
    systolic INTEGER NOT NULL, -- Systolic blood pressure
    diastolic INTEGER NOT NULL, -- Diastolic blood pressure
    pulse INTEGER NOT NULL -- Pulse rate
);

-- 9. Hydration
CREATE TABLE hydration (
    id SERIAL PRIMARY KEY, -- Unique identifier for each hydration record
    user_id INTEGER REFERENCES users(id), -- Foreign key to users table
    calendar_date DATE NOT NULL, -- Date of the hydration record
    hydration_ml INTEGER NOT NULL -- Hydration in milliliters
);

-- 10. Race Predictions
CREATE TABLE race_predictions (
    id SERIAL PRIMARY KEY, -- Unique identifier for each race prediction
    user_id INTEGER REFERENCES users(id), -- Foreign key to users table
    calendar_date DATE NOT NULL, -- Date of the prediction
    distance TEXT NOT NULL, -- Race distance (e.g., 5k, 10k)
    predicted_time_seconds DECIMAL(10, 2) NOT NULL -- Predicted time in seconds
);

-- 11. HRV (Heart Rate Variability)
CREATE TABLE hrv_samples (
    id SERIAL PRIMARY KEY, -- Unique identifier for each HRV sample
    user_id INTEGER REFERENCES users(id), -- Foreign key to users table
    calendar_date DATE NOT NULL, -- Date of the sample
    timestamp TIMESTAMP NOT NULL, -- Timestamp of the sample
    hrv_value DECIMAL(5, 2) NOT NULL -- HRV value
);

-- 12. Training Readiness/Status/Effect
CREATE TABLE training_metrics (
    id SERIAL PRIMARY KEY, -- Unique identifier for each training metric
    user_id INTEGER REFERENCES users(id), -- Foreign key to users table
    calendar_date DATE NOT NULL, -- Date of the metric
    readiness_score DECIMAL(5, 2), -- Training readiness score
    status TEXT, -- Training status description
    effect DECIMAL(5, 2) -- Training effect score
);

-- 13. Endurance Score
CREATE TABLE endurance_scores (
    id SERIAL PRIMARY KEY, -- Unique identifier for each endurance score
    user_id INTEGER REFERENCES users(id), -- Foreign key to users table
    calendar_date DATE NOT NULL, -- Date of the score
    endurance_score DECIMAL(5, 2) -- Endurance score
);

-- 14. VO2Max
CREATE TABLE vo2max_samples (
    id SERIAL PRIMARY KEY, -- Unique identifier for each VO2Max sample
    user_id INTEGER REFERENCES users(id), -- Foreign key to users table
    calendar_date DATE NOT NULL, -- Date of the sample
    vo2max DECIMAL(5, 2), -- VO2Max value
    source TEXT, -- Source of VO2Max data
    feedback TEXT -- Feedback on VO2Max (e.g., "IMPROVING_VO2MAX")
);

-- 15. MyFitnessPal Diary (optional, for nutrition tracking)
CREATE TABLE mfp_diary (
    id SERIAL PRIMARY KEY, -- Unique identifier for each diary entry
    user_id INTEGER REFERENCES users(id), -- Foreign key to users table
    calendar_date DATE NOT NULL, -- Date of the diary entry
    meal TEXT NOT NULL, -- Meal name (e.g., breakfast, lunch)
    food_name TEXT NOT NULL, -- Name of the food item
    calories INTEGER NOT NULL -- Calories for the food item
);

-- 16. Respiration Time Series
CREATE TABLE respiration_samples (
    id SERIAL PRIMARY KEY, -- Unique identifier for each respiration sample
    user_id INTEGER REFERENCES users(id), -- Foreign key to users table
    calendar_date DATE NOT NULL, -- Date of the sample
    timestamp TIMESTAMP NOT NULL, -- Timestamp of the sample
    respiration_value DECIMAL(5, 2) NOT NULL, -- Respiration value (breaths per minute)
    UNIQUE (user_id, timestamp)
);

-- Add more tables as needed for additional time series or metrics.
