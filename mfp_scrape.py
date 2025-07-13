import requests
from bs4 import BeautifulSoup
import json
from datetime import datetime, timedelta

# --- User config ---
USERNAME = "Basjes1977"  # MyFitnessPal public username
COOKIES = {
    "_mfp_session": "HfayW8LRZbS7H9UWYnfx%2B%2BTpoSRoa5IXfjIDh%2F22ctFTr1PL7XQpTFZIKvNvEXTSNY30gIPopfRZoGvU1YVjM6qpuDwCX8MSuQ1mhZ1xhAPp8orTSCaj0xKR29%2FUnGfTzb9MaVZd2Z3L2e2fhQ9BwVr6ziKeVquRkNco5RamBnVpo4OzW4U6GcJH1Y%2BSczehuK3QZ0As976TUzw%2Fc9zzglDbzx8O9FdBBnvXva97FoCnM2yA7sS0HxNgMHihqysJiEnvFKATZgiBDSsVT%2BV2HvC4oNgqi608eNAemqBhl6UAyZv3CVXLW917RnVVXIQN--McF29LESarXaIg%2FS--0Pqi4%2BdezFZHWLiksZidMg%3D%3D",
    "remember_me": "26671401921837%3Ad8b662e9a0b523b2be75281d337e3bc4",
    "cf_clearance": "kH6HP0RsxrqIFXX_PO0LoZCSIQ49gN3rNXgIaJ0BFAk-1751792752-1.2.1.1-GFf8En3Low9.NyhRB8DIF.dTGJ6IYElDf1Y0lic1W1nEtDwqKJ2JYcDfJxTzOjcoUiT6PHB42inwfKH43rFKioDQbXLuVnD0kScXq.gDWPvQ7WnH32uNQj0wg05EmKEBA.yfVq76iGK29M9gNGFW_7iKQnMp_xVU_O9MLIcE3HTgWr8TFtvpQD5jhhlgS6debmpbt_uOLVNdGms6nSrzUe6gfG06TwdhWmDVrJMgSxY",
    "__Host-next-auth.csrf-token": "2cb1619269344608b5cc32fe5c1f32a83d3c1c8b3b4202eda1afe67be7493f68%7C71c9eb5eee6e356f6961c8118d57f7fcb107bf19eb8a06a8c42225b8f8d0d7f4",
    "__Secure-next-auth.callback-url": "https%3A%2F%2Fwww.myfitnesspal.com%2Fnl",
    "__Secure-next-auth.session-token": "eyJhbGciOiJkaXIiLCJlbmMiOiJBMjU2R0NNIn0..cLD_Q2CpF1uOtv-w.EswU1QKDnWd-WaHnVAB1eKaQR9jqonxbB4VFGDZS0hvnZyVozhscKt-mqmZ2ZwLFv9eVh1OwqzIB6vbgYQdrp4K_sENW8yg5plOh37dpHO7grVdQXl8mYz6aPAD0oQiVYfQmoS_RvGD4vRPp52O2C_DvBNH3jHg2ZwTBn53e3v3A2x9jLYCA5YZZdHxdtJf-7kK2nr8EHPXClp2VNB9kvPmi8i4H3gHgXpPPL983GGemgCW2HA01746cc9yBw2P6P42VwR3mxerG4UiHRl_WWeAR1UpozEuXj7h5BWcUHOdpwYazyGXVJ6O_sG3wxuelEviL782aPQ1FMyxCCfQIYN54_zQRzwSW6UK0IHZln4uQZoICop7PHFup2On_peF4sIM9kdfiUAE1FkEZgvA0Mx0tOXpIXbQMIdIrXzD9j-QI4DpOgg9s_GJ1LtuDsuTbdxpeIJYz1OmrUQUpiGvtpjGjfs-8ioMVwB5pf_G6bbP70msXdPJcGyAbfx8XcXFxKnX9kEE0-tjJNr3hYcHpBXXwzlnn_-K2nDOyS7DHve5JGLPv3toAsXKzzWuV-9rjoxlusj67Y0oUvchKm-p45Ao1pcjaghGrx4wje5isj2ZUwXajcYGQO5_H7TkwBASjikURq48O6_AF8vkPyRjXAS6ASeC6yMfmj9Y8gKReJb9cyjg1kUva5P-a5ZmOJQi-lPiPJ-AO8-x8br5fiXNtJVHqqmeJgvEFNHPg6V3lSNInfKfZxrdOU7hGmkvLQ6QR6cVetu0UT0gVzSOgupIFkyUURrGs3eno8kpQ-cSmB0LB3Wrk_7AUYApdgetkCdUTPwbxZwMuSBgX48slzQfTDzOmm6oJ2KFVOZ0Y3HKTpmGAT1ZjGhhCjY2OsFKRtOEzEhMk-1gS8hZs6uo5JCdqacUVSwcyhyyxHZZsJcu0XD0JISSCwhj1jKUhuyKxy_gByClaaya7-inU0At6nU-g5kPxyYydrT08UU1PDKk-JX90iRAC4k8sN6247G73BvqBVP149ATFuUw7tV_vblp1W-ruDf9KPwyDakizJQ8ABGJc6XMc3qzmYbL8gGPO4BosvId52uD1Y5uqbEzjYgjITc3LFP-HJSleoKs_A_2d_e45GNs3ylG9XtDtFfQXsO6AkCOLO-COaL3ydfe0HciByVQ0lSAEbITjMRRHchPRE9QXl-AYLVmCZdSM7igt_5vxzU4x-FUri5ne2xdnH8OGotC7jNVwYC2faF9-URx5Kt-0inlJb4cbHhRi6_AO5xfrnEgMQVFzOs2kd__5dfPQ4eX8ZlPKaULG75WJNmE.5yK10M8Nfh22-_39_Wl1GQ",
    "_dd_s": "aid=fe584e27-2f2b-474b-836c-73dc9f374fa0&logs=0&expire=1751793657060&rum=2&id=2b167b42-5764-41ae-b4ef-c915f2af1492&created=1751792023825",
    "4cb59064936f3386b0f99c691380e257": "true",
    "AMP_2746a27a28": "JTdCJTIyZGV2aWNlSWQlMjIlM0ElMjI0ZmEyOTE3ZS1iZTE4LTQ5MDMtYjgwNC0wNjcyMGIyOThjM2ElMjIlMkMlMjJ1c2VySWQlMjIlM0ElMjIyNjY3MTQwMTkyMTgzNyUyMiUyQyUyMnNlc3Npb25JZCUyMiUzQTE3NTE3OTIwMjQwMDQlMkMlMjJvcHRPdXQlMjIlM0FmYWxzZSUyQyUyMmxhc3RFdmVudFRpbWUlMjIlM0ExNzUxNzkyNzUzOTA5JTJDJTIybGFzdEV2ZW50SWQlMjIlM0ExMiU3RA==",
    "AMP_MKTG_2746a27a28": "JTdCJTdE"
}

# --- Diary fetch and parse ---
def fetch_diary_page(username, date):
    url = f"https://www.myfitnesspal.com/food/diary/{username}?date={date}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
        "Referer": "https://www.myfitnesspal.com/",
    }
    resp = requests.get(url, cookies=COOKIES, headers=headers)
    resp.raise_for_status()
    return resp.text

def parse_diary(html):
    soup = BeautifulSoup(html, "html.parser")
    diary = {}
    for meal in soup.select(".js-diary-table"):  # Each meal table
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

def fetch_and_save_diary(username, days=7):
    today = datetime.now().date()
    all_days = {}
    for i in range(days):
        day = today - timedelta(days=i)
        date_str = day.strftime("%Y-%m-%d")
        print(f"Fetching diary for {date_str}")
        html = fetch_diary_page(username, date_str)
        diary = parse_diary(html)
        all_days[date_str] = diary
    with open("mfp_diary.json", "w") as f:
        json.dump(all_days, f, indent=2)
    print("Saved all diary data to mfp_diary.json")

if __name__ == "__main__":
    fetch_and_save_diary(USERNAME, days=7)
