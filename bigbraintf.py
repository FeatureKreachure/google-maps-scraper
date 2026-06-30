import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import unquote, urlparse

def extract_place_data(url):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
    }

    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, 'html.parser')
    html = response.text

    data = {}

    # --- Name & Full Address ---
    meta_name = soup.find("meta", itemprop="name")
    if meta_name:
        full = meta_name.get("content")
        if " · " in full:
            data["name"], data["address_full"] = full.split(" · ", 1)
        else:
            data["name"] = full

    # --- Category ---
    meta_desc = soup.find("meta", itemprop="description")
    if meta_desc and "·" in meta_desc["content"]:
        data["category"] = meta_desc["content"].split("·")[-1].strip()

    # --- Rating and Reviews ---
    match = re.search(r',([0-5]\.\d),(\d+)]', html)
    if match:
        data["rating"] = float(match.group(1))
        data["reviews"] = int(match.group(2))

    # --- Website & Domain ---
    website_match = re.search(r'/url\?q=(https?://[^&]+)&', html)
    if website_match:
        website = unquote(website_match.group(1))
        data["website"] = website
        data["domain"] = urlparse(website).netloc

    # --- Phone Number (Intl Format) ---
    phone_match = re.search(r'\+[\d\s\-()]{8,}', html)
    if phone_match:
        data["phone"] = phone_match.group(0)

    # --- Parse address_parts from address_full ---
    if "address_full" in data:
        parts = [part.strip() for part in data["address_full"].split(",")]
        data["address_parts"] = parts
        if len(parts) >= 1:
            data["street"] = parts[0]
        if len(parts) >= 2:
            data["city"] = parts[1]
        if len(parts) >= 3:
            data["state"] = parts[2]
        if len(parts) >= 4:
            data["country"] = parts[3]

    return data

# --- Test with a hardcoded Google Maps place URL ---
if __name__ == "__main__":
    test_url = "https://www.google.com/maps/place/DM+Roofing/data=!4m7!3m6!1s0x487bb13959396c87:0x581f7074b3e7f47!8m2!3d53.4840264!4d-2.1784386!16s%2Fg%2F1vvyxmr1!19sChIJh2w5WTmxe0gRR38-Swf3gQU?authuser=0&hl=en&rclk=1"

    # test_url ="https://www.google.com/maps/place/Creative+Tile/data=!4m7!3m6!1s0x80946812a0286607:0xe082a0d55c627dc6!8m2!3d36.8386818!4d-119.8103159!16s%2Fg%2F1thlzpm0!19sChIJB2YooBJolIARxn1iXNWgguA?authuser=0&amp;hl=en&amp;rclk=1"
    data = extract_place_data(test_url)
    for key, value in data.items():
        print(f"{key}: {value}")
