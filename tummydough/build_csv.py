import os
import re
import csv
from urllib.parse import urlparse
from bs4 import BeautifulSoup

def load_html(file_path):
    """Load raw HTML from file"""
    with open(file_path, encoding="utf-8") as file:
        return file.read()

def extract_info(soup):
    """Extract business information from parsed soup"""
    data = {
        "name": "n/a",
        "rating": "n/a",
        "reviews": "n/a",
        "category": "n/a",
        "website": "n/a",
        "domain": "n/a",  # <-- new field added here
        "phone": "n/a",
        "address": "n/a",
        "city": "n/a",
        "state": "n/a",
    }

    # Name
    name_tag = soup.select_one("h1.DUwDvf")
    if name_tag:
        data["name"] = name_tag.get_text(strip=True)

    # Rating
    rating_tag = soup.select_one("span[aria-label*='stars']")
    if rating_tag:
        match = re.search(r"(\d+\.\d+)", rating_tag["aria-label"])
        if match:
            data["rating"] = match.group(1)

    # Reviews
    review_count = 'n/a'
    review_span = soup.select_one('span[aria-label$="reviews"]')
    if review_span:
        raw = review_span['aria-label']
        if raw.strip().endswith("reviews"):
            review_count = raw.strip().split()[0]
    if review_count == 'n/a':
        review_button_span = soup.select_one('button.GQjSyb span')
        if review_button_span and "reviews" in review_button_span.text:
            review_count = review_button_span.text.strip().split()[0]
    if review_count == 'n/a':
        paren_span = soup.select_one('span span span[aria-label*="reviews"]')
        if paren_span and paren_span.text.startswith('(') and paren_span.text.endswith(')'):
            review_count = paren_span.text.strip("()")
    data['reviews'] = review_count

    # Category
    category_tag = soup.select_one('button[jsaction*="category"]')
    if category_tag:
        data["category"] = category_tag.get_text(strip=True)

    # Website & Domain
    website_tag = soup.select_one('a[data-item-id="authority"]')
    if website_tag and "href" in website_tag.attrs:
        website = website_tag["href"].strip()
        data["website"] = website
        data["domain"] = extract_domain(website)

    # Phone
    phone_tag = soup.select_one('button[data-item-id^="phone"] .Io6YTe')
    if phone_tag:
        data["phone"] = phone_tag.get_text(strip=True)

    # Address, City, State
    address_tag = soup.select_one('button[data-item-id="address"] .Io6YTe')
    if address_tag:
        full_address = " ".join(address_tag.get_text().split())
        data["address"] = full_address

        parts = [p.strip() for p in full_address.split(",")]
        if len(parts) >= 3:
            data["city"] = parts[-3]
            state_zip = parts[-2].split()
            if state_zip:
                data["state"] = state_zip[0]

    return data

def extract_domain(url):
    """Helper to extract domain from full URL"""
    try:
        parsed = urlparse(url)
        return parsed.netloc
    except Exception:
        return "n/a"

def build_csv(place_urls_path, places_folder, output_csv_path):
    """Step 4: Extract business data from saved HTML files and build output CSV."""
    with open(place_urls_path, "r", encoding="utf-8") as f:
        place_urls = [line.strip().replace("&amp;", "&") for line in f if line.strip()]

    all_rows = []
    for i in range(len(place_urls)):
        html_file = os.path.join(places_folder, f"business_{i+1}.html")
        place_url = place_urls[i]

        print(f"\n[{i+1}] Processing {html_file}")
        if not os.path.exists(html_file):
            print("  [!] File missing")
            continue

        raw_html = load_html(html_file)
        soup = BeautifulSoup(raw_html, "html.parser")
        data = extract_info(soup)
        data["google_maps_url"] = place_url
        all_rows.append(data)

    # Write output CSV
    if all_rows:
        with open(output_csv_path, mode="w", newline='', encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=all_rows[0].keys())
            writer.writeheader()
            for row in all_rows:
                writer.writerow(row)

    print(f"\nSaved CSV to {output_csv_path}")
