# Fitness Data Aggregator

A Python tool to download and aggregate your health, activity, and nutrition data from **Garmin** (using `garminconnect`) and **MyFitnessPal** (using web scraping with cookies) for dashboarding and AI analysis.

---

## ✨ Features

- Download daily summaries and activity data from Garmin
- Download food diary data from MyFitnessPal (using your browser cookies)
- Data is merged and preserved across runs (no overwriting!)
- Output is saved as JSON for easy dashboarding or AI/ML analysis

---

## 🚀 Quick Start

### 1. Clone the Repository

```sh
git clone <your-repo-url>
cd fitness
```

### 2. Create and Activate a Virtual Environment

```sh
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```sh
pip install -r requirements.txt
```

### 4. Configure Your Credentials and Cookies

- Copy `.settings.py` from the template below (or create it yourself):

```python
# .settings.py (DO NOT COMMIT THIS FILE)
MYFITNESSPAL_USERNAME = "your_mfp_username"
GARMIN_EMAIL = "your_garmin_email@example.com"
GARMIN_PASSWORD = "your_garmin_password"
MYFITNESSPAL_COOKIES = {
    # Paste all cookies from your browser session for myfitnesspal.com
    "_mfp_session": "...",
    "remember_me": "...",
    # ...add all other cookies you see...
}
```

- **How to get MyFitnessPal cookies:**

  1. Log in to MyFitnessPal in your browser.
  2. Open DevTools → Application → Cookies → `https://www.myfitnesspal.com`.
  3. Copy all cookie names and values into the `MYFITNESSPAL_COOKIES` dict.

### 5. Run the Tool

```sh
python main.py
```

- You will be prompted for Garmin MFA if needed.
- Data will be saved to `garmin_data.json` and `mfp_diary.json`.

---

## 🛠️ Configuration & Security

- **Never commit `.settings.py` to version control!** It contains your credentials and cookies.
- Your data files (`garmin_data.json`, `mfp_diary.json`) will accumulate data over time, preserving history.
- To reset, simply delete the JSON files.

---

## 📊 Next Steps

- Use the JSON files for dashboarding (e.g., with Streamlit, Dash, or Jupyter)
- Integrate with AI/ML tools for personalized health and nutrition advice

---

## 🤝 Contributing

Pull requests and suggestions are welcome! Please do not submit your `.settings.py` or any personal data.

---

## 📄 License

MIT License

This project is free to use, including for commercial purposes, under the MIT License.  
If you find it useful and would like to support its development, consider buying me a coffee or making a donation:

☕ [Buy Me a Coffee](https://coff.ee/basjes)  
💸 [Donate via PayPal](https://paypal.me/basjes1977)

---

## 🙏 Acknowledgements

- [cyberjunky/python-garminconnect](https://github.com/cyberjunky/python-garminconnect) — Garmin Connect Python API by [cyberjunky](https://github.com/cyberjunky)
- [coddingtonbear/python-myfitnesspal](https://github.com/coddingtonbear/python-myfitnesspal) — MyFitnessPal Python API by [coddingtonbear](https://github.com/coddingtonbear)
