import garminconnect
import myfitnesspal
import json
import os
import logging
from datetime import datetime, timedelta
from garth.exc import GarthHTTPError
from garminconnect import Garmin, GarminConnectAuthenticationError
from bs4 import BeautifulSoup
import requests

# Import settings
import importlib.util
settings_path = os.path.join(os.path.dirname(__file__), '.settings.py')
spec = importlib.util.spec_from_file_location("settings", settings_path)
settings = importlib.util.module_from_spec(spec)
spec.loader.exec_module(settings)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
EXPORT_DIR = SCRIPT_DIR
TOKEN_DIR = os.path.join(SCRIPT_DIR, "garminconnect")
os.makedirs(TOKEN_DIR, exist_ok=True)

def get_credentials():
    email = os.getenv("GARMIN_EMAIL") or getattr(settings, "GARMIN_EMAIL", None)
    password = os.getenv("GARMIN_PASSWORD") or getattr(settings, "GARMIN_PASSWORD", None)
    if not email:
        email = input("Garmin Email: ")
    if not password:
        password = input("Garmin Password: ")
    return email, password

def get_mfa():
    return input("MFA one-time code: ")

def init_garmin_api():
    token_dir = TOKEN_DIR
    email, password = get_credentials()
    try:
        print(f"Trying to login using tokens from '{token_dir}'...")
        api = Garmin()
        api.login(token_dir)
        print(f"Session token loaded from: {token_dir}")
    except (FileNotFoundError, GarthHTTPError, GarminConnectAuthenticationError) as e:
        print("Could not load valid session token, logging in again.")
        try:
            api = Garmin(email=email, password=password, prompt_mfa=get_mfa)
            api.login()
            api.garth.dump(token_dir)
            print(f"Logged in and saved new session token to: {token_dir}")
        except Exception as err:
            logger.error(f"Login failed: {err}")
            return None
    return api

def fetch_garmin_data(api, days=7):
    today = datetime.now().date()
    data = []
    for i in range(days):
        day = today - timedelta(days=i)
        try:
            daily_summary = api.get_stats(day.isoformat())
            data.append(daily_summary)
        except Exception as e:
            print(f"Failed to fetch Garmin data for {day}: {e}")
    return data

def fetch_mfp_data(username, cookies, days=7):
    def fetch_diary_page(username, date):
        url = f"https://www.myfitnesspal.com/food/diary/{username}?date={date}"
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
            "Referer": "https://www.myfitnesspal.com/",
        }
        resp = requests.get(url, cookies=cookies, headers=headers)
        resp.raise_for_status()
        return resp.text

    def parse_diary(html):
        soup = BeautifulSoup(html, "html.parser")
        diary = {}
        for meal in soup.select(".js-diary-table"):
            meal_name = meal.get("data-meal-name", "unknown")
            foods = []
            for row in meal.select("tbody tr.js-food-item"):
                name = row.select_one(".js-food-name")
                cals = row.select_one("td[data-column-name='calories']")
                foods.append({
                    "name": name.text.strip() if name else None,
                    "calories": cals.text.strip() if cals else None
                })
            diary[meal_name] = foods
        return diary

    today = datetime.now().date()
    all_days = {}
    for i in range(days):
        day = today - timedelta(days=i)
        date_str = day.strftime("%Y-%m-%d")
        print(f"Fetching diary for {date_str}")
        html = fetch_diary_page(username, date_str)
        diary = parse_diary(html)
        all_days[date_str] = diary
    return all_days

def save_json(data, filename):
    file_path = os.path.join(EXPORT_DIR, filename)
    # Load existing data if file exists
    if os.path.exists(file_path):
        try:
            with open(file_path, 'r') as f:
                existing = json.load(f)
        except Exception:
            existing = [] if filename.endswith('.json') else {}
    else:
        existing = [] if filename.endswith('.json') else {}

    # Merge data for list or dict
    if isinstance(existing, list) and isinstance(data, list):
        # Merge by unique calendarDate if present, else append
        existing_dates = {d.get('calendarDate') for d in existing if isinstance(d, dict) and 'calendarDate' in d}
        new_data = [d for d in data if isinstance(d, dict) and d.get('calendarDate') not in existing_dates]
        merged = existing + new_data
    elif isinstance(existing, dict) and isinstance(data, dict):
        merged = {**existing, **data}
    else:
        merged = data

    with open(file_path, 'w') as f:
        json.dump(merged, f, indent=2, default=str)

def fetch_and_save_garmin_health(api, days=7):
    today = datetime.now().date()
    # Collect all body composition data for the range
    all_body_comp = []
    start_date = today - timedelta(days=days-1)
    for i in range(days):
        day = today - timedelta(days=i)
        date_str = day.strftime("%Y-%m-%d")
        print(f"Fetching Garmin health data for {date_str}")
        # Steps
        try:
            steps = api.get_steps_data(date_str)
            save_json([steps], "garmin_steps.json")
        except Exception as e:
            print(f"Failed to fetch steps: {e}")
        # Heart rate
        try:
            hr = api.get_heart_rates(date_str)
            save_json([hr], "garmin_heartrate.json")
        except Exception as e:
            print(f"Failed to fetch heart rate: {e}")
        # Resting heart rate
        try:
            rhr = api.get_rhr_day(date_str)
            save_json([rhr], "garmin_rhr.json")
        except Exception as e:
            print(f"Failed to fetch resting heart rate: {e}")
        # Stress
        try:
            stress = api.get_stress_data(date_str)
            save_json([stress], "garmin_stress.json")
        except Exception as e:
            print(f"Failed to fetch stress: {e}")
        # Sleep
        try:
            sleep = api.get_sleep_data(date_str)
            save_json([sleep], "garmin_sleep.json")
        except Exception as e:
            print(f"Failed to fetch sleep: {e}")
        # SpO2
        try:
            spo2 = api.get_spo2_data(date_str)
            save_json([spo2], "garmin_spo2.json")
        except Exception as e:
            print(f"Failed to fetch SpO2: {e}")
        # Respiration
        try:
            resp = api.get_respiration_data(date_str)
            save_json([resp], "garmin_respiration.json")
        except Exception as e:
            print(f"Failed to fetch respiration: {e}")
        # Training readiness
        try:
            tr = api.get_training_readiness(date_str)
            save_json([tr], "garmin_training_readiness.json")
        except Exception as e:
            print(f"Failed to fetch training readiness: {e}")
        # Stats
        try:
            stats = api.get_stats(date_str)
            save_json([stats], "garmin_stats.json")
        except Exception as e:
            print(f"Failed to fetch stats: {e}")
        # Max metrics
        try:
            max_metrics = api.get_max_metrics(date_str)
            save_json([max_metrics], "garmin_max_metrics.json")
        except Exception as e:
            print(f"Failed to fetch max metrics: {e}")
        # Body composition (aggregate all dates)
        try:
            body_comp = api.get_body_composition(date_str, date_str)
            if body_comp and "dateWeightList" in body_comp:
                all_body_comp.extend(body_comp["dateWeightList"])
        except Exception as e:
            print(f"Failed to fetch body composition: {e}")
        # Endurance score
        try:
            endurance = api.get_endurance_score(date_str, date_str)
            save_json([endurance], "garmin_endurance_score.json")
        except Exception as e:
            print(f"Failed to fetch endurance score: {e}")
        # Body battery
        try:
            bb = api.get_body_battery(date_str, date_str)
            save_json(bb, "garmin_body_battery.json")
        except Exception as e:
            print(f"Failed to fetch body battery: {e}")
        # Training status
        try:
            ts = api.get_training_status(date_str)
            save_json([ts], "garmin_training_status.json")
        except Exception as e:
            print(f"Failed to fetch training status: {e}")
        # Weight-ins
        try:
            weigh_ins = api.get_weigh_ins(date_str, date_str)
            save_json(weigh_ins, "garmin_weigh_ins.json")
        except Exception as e:
            print(f"Failed to fetch weigh-ins: {e}")
        # Blood pressure
        try:
            bp = api.get_blood_pressure(date_str, date_str)
            save_json(bp, "garmin_blood_pressure.json")
        except Exception as e:
            print(f"Failed to fetch blood pressure: {e}")
        # Hydration
        try:
            hydration = api.get_hydration_data(date_str)
            save_json([hydration], "garmin_hydration.json")
        except Exception as e:
            print(f"Failed to fetch hydration: {e}")
        # Race predictions
        try:
            race = api.get_race_predictions()
            save_json([race], "garmin_race_predictions.json")
        except Exception as e:
            print(f"Failed to fetch race predictions: {e}")
        # Heart Rate Variability (if available)
        try:
            hrv = api.get_hrv_data(date_str)
            save_json([hrv], "garmin_hrv.json")
        except Exception as e:
            print(f"Failed to fetch HRV: {e}")
    # Save aggregated body composition data once at the end
    body_comp_output = {
        "startDate": start_date.strftime("%Y-%m-%d"),
        "endDate": today.strftime("%Y-%m-%d"),
        "dateWeightList": all_body_comp
    }
    save_json(body_comp_output, "garmin_body_composition.json")

FETCH_FULL_YEAR = getattr(settings, "FETCH_FULL_YEAR", False)

if __name__ == "__main__":
    api = init_garmin_api()
    if not api:
        exit(1)

    mfp_username = getattr(settings, "MYFITNESSPAL_USERNAME", None)
    mfp_cookies = getattr(settings, "MYFITNESSPAL_COOKIES", None)

    # Determine days to fetch
    days = 365 if FETCH_FULL_YEAR else 7

    print("Fetching Garmin data...")
    garmin_data = fetch_garmin_data(api, days=days)
    save_json(garmin_data, "garmin_data.json")
    print("Garmin data saved to garmin_data.json")

    print("Fetching additional Garmin health data...")
    fetch_and_save_garmin_health(api, days=days)

    print("Fetching MyFitnessPal data...")
    mfp_data = fetch_mfp_data(mfp_username, mfp_cookies, days=days)
    save_json(mfp_data, "mfp_diary.json")
    print("MyFitnessPal data saved to mfp_diary.json")
