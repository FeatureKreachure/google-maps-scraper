# tummydough/export_places.py

import os
import re

def export_places(maps_html_path, output_path):
    """
    Step 2: Extract place URLs from maps.html and save to place_urls.txt
    """
    with open(maps_html_path, "r", encoding="utf-8") as f:
        html = f.read()

    # Regex to match all Google Maps /place/ URLs
    matches = re.findall(r'https://www\.google\.com/maps/place/[^"]+', html)

    # Remove duplicates while preserving order
    seen = set()
    unique_urls = [x for x in matches if not (x in seen or seen.add(x))]

    os.makedirs(output_path, exist_ok=True)
    place_urls_path = os.path.join(output_path, "place_urls.txt")

    # Save to file
    with open(place_urls_path, "w", encoding="utf-8") as f:
        for url in unique_urls:
            f.write(url + "\n")

    print(f"Extracted {len(unique_urls)} place URLs to {place_urls_path}")

    return unique_urls  # return the list for chaining if needed
