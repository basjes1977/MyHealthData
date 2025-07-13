# .example-settings.py
# Example settings file for the Fitness Data Aggregator
# Copy this file to `.settings.py` and fill in your real credentials and cookies.
# DO NOT COMMIT your real `.settings.py` to version control!

MYFITNESSPAL_USERNAME = "your_mfp_username"
GARMIN_EMAIL = "your@email.com"
GARMIN_PASSWORD = "your_password"

MYFITNESSPAL_COOKIES = {
    "_mfp_session": "example_session_cookie_value",
    "remember_me": "example_remember_me_value",
    "cf_clearance": "example_cf_clearance_value",
    "__Host-next-auth.csrf-token": "example_csrf_token",
    "__Secure-next-auth.callback-url": "https%3A%2F%2Fwww.myfitnesspal.com%2Fnl",
    "__Secure-next-auth.session-token": "example_session_token",
    "_dd_s": "example_dd_s_value",
    "4cb59064936f3386b0f99c691380e257": "true",
    "AMP_2746a27a28": "example_amp_value",
    "AMP_MKTG_2746a27a28": "example_amp_mktg_value"
}

# Set to True to fetch all available historic data (up to 1 year)
FETCH_FULL_YEAR = False

"""
README: How to configure this file
----------------------------------
1. Copy this file to `.settings.py` in the project root.
2. Fill in your real Garmin and MyFitnessPal credentials.
3. For MyFitnessPal, log in to your account in your browser, open DevTools → Application → Cookies → https://www.myfitnesspal.com, and copy all cookie names and values into the MYFITNESSPAL_COOKIES dict.
4. Save the file. Do NOT commit `.settings.py` to version control!
"""
