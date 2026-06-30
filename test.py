import os
import uuid
import datetime
import logging
import asyncio

from tummydough import scrape_maps, export_places, pull_places, build_csv

# Hardcoded test query
search_query = "dentists, grassy park, cape town"

# Create test folder structure
timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
run_id = f"test_{timestamp}_{uuid.uuid4().hex[:6]}"
root_dir = os.path.join("runs", run_id)
os.makedirs(root_dir, exist_ok=True)

# ✅ Initialize logging
log_path = os.path.join(root_dir, "log.txt")
logging.basicConfig(
    filename=log_path,
    filemode="a",
    format="%(asctime)s [%(levelname)s] %(message)s",
    level=logging.INFO
)
logging.info("==== TummyDough test run started ====")

# Subfolder for this query
query_folder_name = search_query.replace(",", "").replace(" ", "_")
query_folder_path = os.path.join(root_dir, query_folder_name)
os.makedirs(query_folder_path, exist_ok=True)

print(f"\n🟢 Test run initialized: {query_folder_path}")
logging.info(f"Test folder created: {query_folder_path}")

async def run_test():
    # STEP 1
    await scrape_maps(search_query, query_folder_path, headless=False)

    # STEP 2
    maps_html_path = os.path.join(query_folder_path, "maps.html")
    export_places(maps_html_path, query_folder_path)

    # STEP 3
    place_urls_path = os.path.join(query_folder_path, "place_urls.txt")
    await pull_places(place_urls_path, query_folder_path, headless=False)

    # STEP 4
    places_folder = os.path.join(query_folder_path, "places")
    output_csv_path = os.path.join(query_folder_path, "output.csv")
    build_csv(place_urls_path, places_folder, output_csv_path)

    print(f"\n✅ Test completed. Output CSV: {output_csv_path}")
    logging.info(f"Test run completed. Output written to: {output_csv_path}")

if __name__ == "__main__":
    asyncio.run(run_test())
